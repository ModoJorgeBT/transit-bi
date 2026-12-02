"""T-066 / IA-007: budget and cache planning are pure and deterministic."""

from ai_agent.service import _validation_code, plan


def test_budget_limits_new_calls_and_cache_hits_are_free():
    alerts=[('a1','h1'),('a2','h2'),('a3','h3'),('a4','h4')]
    decisions={d.alert_id:d.action for d in plan(alerts,{('a2','h2')},budget=2)}
    assert decisions=={'a1':'call','a2':'cache_hit','a3':'call','a4':'pending_budget'}


def test_changed_package_hash_is_not_a_cache_hit():
    decisions=plan([('a1','new-hash')],{('a1','old-hash')},budget=20)
    assert decisions[0].action=='call'


def test_validation_failures_keep_their_specific_code():
    assert _validation_code(ValueError('unsupported_prose_claim')) == 'unsupported_prose_claim'
    assert _validation_code(ValueError('invalid_evidence_reference')) == 'invalid_evidence_reference'
    assert _validation_code(ValueError('algo inesperado')) == 'invalid_output'


def test_budget_zero_never_calls_the_provider():
    decisions=plan([('a1','h1')],set(),budget=0)
    assert [d.action for d in decisions]==['pending_budget']
