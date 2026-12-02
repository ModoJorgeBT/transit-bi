"""T-066/T-079: context failures and invalid-output usage remain auditable."""

from types import SimpleNamespace

from ai_agent import service
from ai_agent.providers import Simulated


def test_context_limit_records_failure_without_call(monkeypatch):
    provider=Simulated()
    captured=[]
    def fail(*args,**kwargs):
        raise ValueError('context_limit')
    monkeypatch.setattr(service.evidence,'build',fail)
    monkeypatch.setattr(service.db,'one',lambda *a,**k:None)
    monkeypatch.setattr(service,'_insert',lambda *a,**k:captured.append(k))
    config={'provider':'simulated','model':'test','max_context_characters':6000}
    assert service._explain_alerts(None,['synthetic-id'],provider,config,20,'synthetic prompt')==[]
    assert provider.calls==0 and captured[0]['error_code']=='context_limit'


def test_invalid_output_preserves_reported_usage(monkeypatch):
    package={'alert_id':'synthetic-id','evidence':{'rule_id':'demand_hourly','observed_value':0,'baseline_median':100,'severity':'high'}}
    captured=[]
    monkeypatch.setattr(service.evidence,'build',lambda *a,**k:package)
    monkeypatch.setattr(service.db,'one',lambda *a,**k:None)
    monkeypatch.setattr(service,'_insert',lambda *a,**k:captured.append(k))
    monkeypatch.setattr(service,'invoke',lambda *a:SimpleNamespace(text='invalid',input_tokens=150,output_tokens=100))
    def reject(*a):
        raise ValueError('invalid_output')
    monkeypatch.setattr(service.validation,'validate',reject)
    config={'provider':'simulated','model':'test','max_context_characters':6000}
    service._explain_alerts(None,['synthetic-id'],Simulated(),config,20,'prompt')
    assert captured[0]['error_code']=='invalid_output' and captured[0]['input_tokens']==150 and captured[0]['output_tokens']==100
