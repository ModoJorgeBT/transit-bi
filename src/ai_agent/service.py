"""T-066 / OB-007 / IA-007..010: budgeted, cached and auditable explanation generation."""

from contextlib import closing
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
import hashlib
import os
import time

from ai_agent import evidence, validation
from ai_agent.providers import AzureResponses, EXPLANATION_JSON_SCHEMA, ProviderError, invoke, load_model
from api import repository as db

PROMPT_PATH = Path(__file__).parent / 'prompts' / 'v1.txt'
PROMPT_VERSION = 'v1'


@dataclass(frozen=True)
class Decision:
    alert_id: str
    package_hash: str
    action: str  # cache_hit | call | pending_budget


def plan(alerts, cached, budget):
    """alerts: ordered (alert_id, package_hash); cached: keys with a valid stored explanation.

    Cache hits are free; only new calls consume the budget, so the first `budget` uncached alerts are called."""
    decisions, spent = [], 0
    for alert_id, package_hash in alerts:
        if (alert_id, package_hash) in cached:
            decisions.append(Decision(alert_id, package_hash, 'cache_hit'))
        elif spent < budget:
            spent += 1
            decisions.append(Decision(alert_id, package_hash, 'call'))
        else:
            decisions.append(Decision(alert_id, package_hash, 'pending_budget'))
    return decisions


def prompt_text():
    return PROMPT_PATH.read_text(encoding='utf-8')


def _text_digest(text):
    return hashlib.sha256(text.encode('utf-8')).hexdigest()


def _validation_code(failure):
    code = str(failure.args[0]) if failure.args else ''
    return code if code in {'invalid_output', 'invalid_evidence_reference', 'unsupported_prose_claim'} else 'invalid_output'


def _insert(connection, alert_id, config, prompt_hash, package_hash, state, *, payload=None, error_code=None, latency_ms=0, input_tokens=None, output_tokens=None):
    cursor = connection.cursor()
    cursor.execute(
        "INSERT ops.AlertExplanation(alert_id,provider,model,prompt_version,prompt_hash,package_hash,state,explanation_json,error_code,latency_ms,input_tokens,output_tokens) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
        alert_id, config['provider'], config.get('model') or config['provider'], PROMPT_VERSION, prompt_hash, package_hash, state,
        payload, error_code, latency_ms, input_tokens, output_tokens)
    connection.commit()


def _has_pending(connection, alert_id, prompt_hash, package_hash, model):
    return db.one(connection, "SELECT TOP(1) explanation_id FROM ops.AlertExplanation WHERE alert_id=? AND prompt_hash=? AND package_hash=? AND model=? AND state='pending_budget'",
                  alert_id, prompt_hash, package_hash, model, required=False) is not None


def explain_analysis(connection, analysis_id, provider, config, *, budget=None, prompt=None):
    """Generates or reuses explanations for every alert of an analysis; returns the decisions taken."""
    alerts = [row['alert_id'] for row in db.many(connection, """SELECT a.alert_id FROM ops.Alert a
        JOIN gold.FactAnomalyEvaluation e ON e.analysis_id=a.analysis_id AND e.rule_id=a.rule_id
        AND e.bucket_start_local=a.bucket_start_local AND e.pickup_zone_key=a.pickup_zone_key
        WHERE a.analysis_id=? ORDER BY CASE a.severity WHEN 'high' THEN 0 ELSE 1 END,
        e.relative_deviation DESC,a.bucket_start_local,a.pickup_zone_key,a.rule_id,a.alert_id""", str(analysis_id))]
    budget = config['initial_explanations'] if budget is None else budget
    return _explain_alerts(connection, alerts, provider, config, budget, prompt,initial=True)


def explain_alert(connection, alert_id, provider, config, *, prompt=None):
    """On-demand explanation of one alert: budget of one call; cache and retry rules are the same as for analyses."""
    return _explain_alerts(connection, [str(alert_id)], provider, config, 1, prompt)


def _explain_alerts(connection, alerts, provider, config, budget, prompt,*,initial=False):
    prompt = prompt or prompt_text()
    prompt_hash = _text_digest(prompt)
    model = config.get('model') or config['provider']
    packages, keys = {}, []
    for alert_id in alerts:
        try:
            package = evidence.build(connection, alert_id, max_characters=config['max_context_characters'])
        except ValueError:
            error_hash=_text_digest('context_limit:'+alert_id)
            if db.one(connection,"SELECT TOP(1) explanation_id FROM ops.AlertExplanation WHERE alert_id=? AND prompt_hash=? AND package_hash=? AND model=? AND state='failed'",alert_id,prompt_hash,error_hash,model,required=False) is None:
                _insert(connection,alert_id,config,prompt_hash,error_hash,'failed',payload=evidence.serialize({'origin':'template','summary':'La evidencia excede el contexto permitido; revisar el paquete sin enviarlo al proveedor.','package_hash_origin':'context_limit_error_sentinel'}),error_code='context_limit')
            continue
        packages[alert_id] = package
        keys.append((alert_id, evidence.digest(package)))
    cached = {key for key in keys if db.one(
        connection,
        "SELECT TOP(1) explanation_id FROM ops.AlertExplanation WHERE alert_id=? AND package_hash=? AND prompt_hash=? AND model=? AND state='succeeded'",
        key[0], key[1], prompt_hash, model, required=False) is not None}
    decisions = plan(keys, cached, budget)
    if initial:
        selected={key[0] for key in keys[:budget]}
        decisions=[Decision(d.alert_id,d.package_hash,'pending_budget') if d.action=='call' and d.alert_id not in selected else d for d in decisions]
    for decision in decisions:
        package = packages[decision.alert_id]
        if decision.action == 'cache_hit':
            continue
        if decision.action == 'pending_budget':
            if not _has_pending(connection, decision.alert_id, prompt_hash, decision.package_hash, model):
                _insert(connection, decision.alert_id, config, prompt_hash, decision.package_hash, 'pending_budget')
            continue
        if initial and db.one(connection,"SELECT TOP(1) explanation_id FROM ops.AlertExplanation WHERE alert_id=? AND prompt_hash=? AND package_hash=? AND model=? AND state='failed'",decision.alert_id,prompt_hash,decision.package_hash,model,required=False):
            continue  # Invalid output/authentication needs an explicit individual retry.
        started = time.monotonic()
        result=None
        try:
            result = invoke(provider, prompt, package, EXPLANATION_JSON_SCHEMA, config)
            parsed = validation.validate(result.text, package)
            _insert(connection, decision.alert_id, config, prompt_hash, decision.package_hash, 'succeeded',
                    payload=evidence.serialize(parsed), latency_ms=int((time.monotonic() - started) * 1000),
                    input_tokens=result.input_tokens, output_tokens=result.output_tokens)
        except (ProviderError, ValueError) as failure:
            code = failure.code if isinstance(failure, ProviderError) else _validation_code(failure)
            _insert(connection, decision.alert_id, config, prompt_hash, decision.package_hash, 'failed',
                    payload=evidence.serialize(evidence.template(package)), error_code=code,
                    latency_ms=int((time.monotonic() - started) * 1000),
                    input_tokens=result.input_tokens if result else None,output_tokens=result.output_tokens if result else None)
    return decisions


AI_MODEL_CONFIG_ID = 'azure-foundry-gpt-4-1-mini-v1'
MODELS_PATH = Path(__file__).parents[2] / 'infra' / 'docker' / 'config' / 'models.json'


def provider_from_environment(environ):
    if environ.get('AI_ENABLED') != 'true':
        raise ValueError('ai_disabled')
    config = load_model(SimpleNamespace(ai_models_path=environ.get('AI_MODELS_PATH') or MODELS_PATH, ai_model_config_id=environ.get('AI_MODEL_CONFIG_ID') or AI_MODEL_CONFIG_ID))
    if config['provider'] != 'azure_openai_responses':
        raise ValueError('ai_not_configured')
    endpoint, api_key = environ.get(config['endpoint_env'], ''), environ.get(config['api_key_env'], '')
    if not endpoint or not api_key:
        raise ValueError('ai_not_configured')
    return AzureResponses(endpoint, api_key), config


def run_explanation_job(settings, parameters):
    provider, config = provider_from_environment(os.environ)
    if parameters.get('model_config_id',config['model_config_id'])!=config['model_config_id'] or parameters.get('prompt_version',PROMPT_VERSION)!=PROMPT_VERSION:
        raise ValueError('unknown_model_config')
    with closing(settings.connect()) as connection:
        explain_alert(connection, parameters['alert_id'], provider, config)

