"""T-062 / IA-001, IA-003, IA-004, IA-005, SEG-007: evidence package and strict output model."""

import json

import pytest

from ai_agent.evidence import build, serialize
from ai_agent.validation import validate

ALERT_ID = '6f1c2a3e-4b5d-4e6f-8a9b-0c1d2e3f4a5b'

EVIDENCE_COLUMNS = ['rule_id', 'ruleset_version', 'bucket_start_local', 'bucket_end_local', 'location_id',
                    'metric', 'unit', 'observed_value', 'baseline_median', 'baseline_mad', 'robust_score',
                    'absolute_deviation', 'relative_deviation', 'observed_support', 'reference_support',
                    'reference_bucket_count', 'direction', 'severity', 'attention_level', 'analysis_mode',
                    'thresholds_json', 'snapshot_id', 'raw_payload', 'api_key']
EVIDENCE_VALUES = ['demand_hourly', 'v1', '2024-01-05T08:00:00', '2024-01-05T09:00:00', 161,
                   'trips', 'count', 40, 100, 5, -4.2, -60, -0.6, 30, 30, 6, 'down', 'high', 'review',
                   'retrospective', '{"min_support":30}', 'snap-1', 'SECRET-ROW-PAYLOAD', 'SECRET-KEY']


class FakeCursor:
    def __init__(self, rows):
        self.rows = rows
        self.description = None
        self.row = None

    def execute(self, sql, *params):
        for marker, (columns, values) in self.rows.items():
            if marker in sql:
                self.description = [(column,) for column in columns]
                self.row = values
                return
        raise AssertionError(sql)

    def fetchone(self):
        return self.row

    def close(self):
        pass


class FakeConnection:
    def __init__(self):
        self.rows = {
            'ops.v_alert_evidence': (EVIDENCE_COLUMNS, EVIDENCE_VALUES),
            'gold.dim_zone': (['zone_name', 'borough'], ['Midtown', 'Manhattan']),
            'ops.v_run_manifest': (['received_rows', 'rejected_rows', 'observed_rows'], [100, 2, 98]),
        }

    def cursor(self):
        return FakeCursor(self.rows)


@pytest.fixture
def package():
    return build(FakeConnection(), ALERT_ID)


def explanation(**overrides):
    payload = {'alert_id': ALERT_ID, 'summary': 'Se observa una variación respecto al patrón de referencia.',
               'hypotheses': [], 'recommended_checks': ['Revisar la calidad del procesamiento de la zona.'],
               'limitations': ['Análisis retrospectivo heurístico; no permite confirmar causalidad.'],
               'evidence_refs': ['observed_value', 'baseline_median']}
    payload.update(overrides)
    return json.dumps(payload)


def test_package_projects_only_whitelisted_fields(package):
    text = serialize(package)
    assert 'SECRET-ROW-PAYLOAD' not in text and 'SECRET-KEY' not in text
    assert 'raw_payload' not in package['evidence'] and 'api_key' not in package['evidence']
    assert package['evidence_refs'] == list(package['evidence'])
    assert package['quality'] == {'received_rows': 100, 'rejected_rows': 2, 'observed_rows': 98}


def test_package_rejects_context_over_limit():
    with pytest.raises(ValueError, match='context_limit'):
        build(FakeConnection(), ALERT_ID, max_characters=200)


def test_valid_explanation_is_accepted(package):
    assert validate(explanation(), package)['alert_id'] == ALERT_ID


def test_invented_evidence_reference_is_rejected(package):
    with pytest.raises(ValueError, match='invalid_evidence_reference'):
        validate(explanation(evidence_refs=['gold_secret_table']), package)


def test_mismatched_alert_id_is_rejected(package):
    other = '00000000-0000-4000-8000-000000000000'
    with pytest.raises(ValueError, match='invalid_evidence_reference'):
        validate(explanation(alert_id=other), package)


def test_extra_keys_are_rejected(package):
    with pytest.raises(ValueError, match='invalid_output'):
        validate(explanation(severity='low'), package)


@pytest.mark.parametrize('overrides', [
    {'summary': 'x' * 801},
    {'hypotheses': ['x' * 301]},
    {'hypotheses': ['a', 'b', 'c', 'd']},
    {'recommended_checks': []},
    {'limitations': ['a', 'b', 'c', 'd', 'e', 'f']},
])
def test_text_limits_are_enforced(package, overrides):
    with pytest.raises(ValueError, match='invalid_output'):
        validate(explanation(**overrides), package)
