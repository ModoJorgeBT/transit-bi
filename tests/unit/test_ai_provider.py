"""T-064 / DEC-003, IA-006, SEG-001, SEG-007: model registry is versioned, limited and secret-free."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from ai_agent.providers import load_model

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
