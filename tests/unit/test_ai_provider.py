"""T-064 / DEC-003, IA-006, SEG-001, SEG-007: model registry is versioned, limited and secret-free."""

import io
import json
from pathlib import Path
from types import SimpleNamespace
import urllib.error

import pytest

from ai_agent import providers
from ai_agent.providers import AzureResponses, EXPLANATION_JSON_SCHEMA, ProviderError, load_model
from ai_agent.schemas import Explanation

REGISTRY = Path('infra/docker/config/models.json')


def settings_for(path, config_id):
    return SimpleNamespace(ai_models_path=str(path), ai_model_config_id=config_id)


def test_registered_azure_model_loads_with_contractual_limits():
    config = load_model(settings_for(REGISTRY, 'azure-foundry-gpt-4-1-mini-v1'))
    assert config['model'] == 'gpt-4.1-mini'
    assert config['provider'] == 'azure_openai_responses'
    assert config['max_output_tokens'] == 800 and config['max_context_characters'] == 6000


def test_registry_stores_only_variable_names_not_secret_values():
    text = REGISTRY.read_text(encoding='utf-8')
    assert 'AI_API_KEY' in text and 'DlWv' not in text
    for entry in json.loads(text)['models'].values():
        assert not {'api_key', 'key', 'secret'} & {name.lower() for name in entry}


def test_unknown_provider_is_rejected(tmp_path):
    registry = json.loads(REGISTRY.read_text(encoding='utf-8'))
    registry['models']['bad'] = {**registry['models']['azure-foundry-gpt-4-1-mini-v1'], 'provider': 'otro'}
    path = tmp_path / 'models.json'
    path.write_text(json.dumps(registry), encoding='utf-8')
    with pytest.raises(ValueError, match='invalid_model_configuration'):
        load_model(settings_for(path, 'bad'))


KEY = 'fixture-sentinel-value'
CONFIG = load_model(settings_for(REGISTRY, 'azure-foundry-gpt-4-1-mini-v1'))
PACKAGE = {'alert_id': '6f1c2a3e-4b5d-4e6f-8a9b-0c1d2e3f4a5b', 'evidence_refs': ['observed_value']}


def fake_transport(status_body):
    seen = {}

    def transport(url, body, api_key, timeout):
        seen.update(url=url, body=body, api_key=api_key, timeout=timeout)
        return status_body
    transport.seen = seen
    return transport


def test_azure_request_uses_strict_json_schema_and_keeps_key_out_of_body():
    transport = fake_transport({'status': 'completed', 'output_text': '{}', 'usage': {'input_tokens': 10, 'output_tokens': 5}})
    AzureResponses('https://example.invalid/responses', KEY, transport).complete('prompt', PACKAGE, None, CONFIG)
    body = transport.seen['body']
    assert body['text']['format']['type'] == 'json_schema' and body['text']['format']['strict'] is True
    assert 'json' in body['input'].lower()
    assert transport.seen['api_key'] == KEY and KEY not in json.dumps(body)


def test_schema_required_fields_match_explanation_contract():
    assert set(EXPLANATION_JSON_SCHEMA['required']) == set(Explanation.model_fields)
    assert EXPLANATION_JSON_SCHEMA['additionalProperties'] is False


@pytest.mark.parametrize('code,expected,transient', [(401, 'authentication', False), (429, 'quota', True), (503, 'unavailable', True)])
def test_azure_http_errors_map_without_leaking_key(monkeypatch, code, expected, transient):
    def refuse(request, timeout):
        raise urllib.error.HTTPError('https://example.invalid', code, 'x', {}, io.BytesIO(b'{"error":"' + KEY.encode() + b'"}'))
    monkeypatch.setattr(providers.urllib.request, 'urlopen', refuse)
    with pytest.raises(ProviderError) as failure:
        AzureResponses('https://example.invalid', KEY).complete('p', PACKAGE, None, CONFIG)
    assert failure.value.code == expected and failure.value.transient is transient
    assert KEY not in str(failure.value)


def test_incomplete_azure_response_is_reported_as_output_limit():
    transport = fake_transport({'status': 'incomplete', 'incomplete_details': {'reason': 'max_output_tokens'}})
    with pytest.raises(ProviderError) as failure:
        AzureResponses('https://example.invalid', KEY, transport).complete('p', PACKAGE, None, CONFIG)
    assert failure.value.code == 'output_limit'


class Flaky:
    def __init__(self, codes):
        self.codes, self.calls = list(codes), 0

    def complete(self, prompt, package, schema, config):
        self.calls += 1
        if self.codes:
            raise self.codes.pop(0)
        return providers.Result('{}', 1, 1)


def test_transient_errors_retry_at_most_three_attempts():
    sleeps = []
    flaky = Flaky([ProviderError('quota', transient=True)] * 3)
    with pytest.raises(ProviderError) as failure:
        providers.invoke(flaky, 'p', PACKAGE, None, CONFIG, sleep=sleeps.append)
    assert flaky.calls == 3 and failure.value.attempts == 3 and sleeps == [1, 2]


def test_authentication_failure_is_not_retried():
    flaky = Flaky([ProviderError('authentication')])
    with pytest.raises(ProviderError):
        providers.invoke(flaky, 'p', PACKAGE, None, CONFIG, sleep=lambda seconds: None)
    assert flaky.calls == 1
