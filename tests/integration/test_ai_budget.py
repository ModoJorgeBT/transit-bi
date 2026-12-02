"""T-066/T-079: 21 SQL-backed synthetic alerts, no Azure calls."""

from contextlib import closing
from datetime import datetime,timedelta
import importlib
import json
from pathlib import Path
import re
import sys
from types import SimpleNamespace
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT)]
load=importlib.import_module('api.settings').load_settings
service=importlib.import_module('ai_agent.service')
providers=importlib.import_module('ai_agent.providers')


def main():
    fixture=ROOT/'docs/evidence/final/suites/api-anomalies-analyses.json'
    if not fixture.exists():
        fixture=ROOT/'docs/evidence/api-anomalies/analyses.json'
    database=json.loads(fixture.read_text(encoding='utf-8-sig'))['database']
    assert database.startswith('TransitBI_analysis_')
    settings=load(ROOT/'.env',identity='WORKER',database=database)
    model=providers.load_model(SimpleNamespace(ai_models_path=ROOT/'infra/docker/config/models.json',ai_model_config_id='azure-foundry-gpt-4-1-mini-v1'))|{'provider':'simulated','model':'simulated-budget-21'}
    analysis=str(uuid4())
    checks=[]
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        template=cursor.execute("SELECT TOP(1) * FROM gold.FactAnomalyEvaluation WHERE state='anomalous' ORDER BY bucket_start_local").fetchone()
        columns=[c[0] for c in cursor.description]
        source=dict(zip(columns,template,strict=True))
        snapshot=cursor.execute('SELECT snapshot_id FROM ops.AnalysisRun WHERE analysis_id=?',source['analysis_id']).fetchone()[0]
        cursor.execute("INSERT ops.AnalysisRun(analysis_id,snapshot_id,rules_version,config_hash,config_json,state) VALUES(?,?,'anomaly-v1',?,'{}','succeeded')",analysis,snapshot,uuid4().hex*2)
        # Skip the computed bucket_end_local. All other identifiers come from metadata.
        fields=[r[0] for r in cursor.execute("SELECT name FROM sys.columns WHERE object_id=OBJECT_ID('gold.FactAnomalyEvaluation') AND is_computed=0 ORDER BY column_id")]
        assert all(re.fullmatch('[A-Za-z_]+',name) for name in fields)
        alerts=[]
        for index in range(21):
            values=source|{'analysis_id':analysis,'bucket_start_local':datetime(2024,1,2)+timedelta(hours=index),'severity':'high' if index<7 else 'medium','relative_deviation':21-index}
            cursor.execute('INSERT gold.FactAnomalyEvaluation('+','.join(fields)+') VALUES('+','.join('?' for _ in fields)+')',*[values[field] for field in fields])
            alert=str(uuid4())
            alerts.append(alert)
            cursor.execute('INSERT ops.Alert(alert_id,analysis_id,rule_id,bucket_start_local,pickup_zone_key,severity) VALUES(?,?,?,?,?,?)',alert,analysis,source['rule_id'],values['bucket_start_local'],source['pickup_zone_key'],values['severity'])
        connection.commit()
        first=providers.Simulated()
        service.explain_analysis(connection,analysis,first,model)
        states=dict(cursor.execute('SELECT e.state,COUNT(*) FROM ops.AlertExplanation e JOIN ops.Alert a ON a.alert_id=e.alert_id WHERE a.analysis_id=? GROUP BY e.state',analysis).fetchall())
        check('twenty_calls_only',first.calls==20)
        check('twenty_one_pending_budget',states=={'succeeded':20,'pending_budget':1})
        pending=str(cursor.execute("SELECT e.alert_id FROM ops.AlertExplanation e JOIN ops.Alert a ON a.alert_id=e.alert_id WHERE a.analysis_id=? AND e.state='pending_budget'",analysis).fetchone()[0]).lower()
        check('stable_priority_excludes_lowest_relative_last',pending==alerts[-1])
        second=providers.Simulated()
        service.explain_analysis(connection,analysis,second,model)
        check('initial_replay_no_extra_cost',second.calls==0)
        check('cache_no_duplicate_valid_rows',cursor.execute("SELECT COUNT(*) FROM ops.AlertExplanation e JOIN ops.Alert a ON a.alert_id=e.alert_id WHERE a.analysis_id=? AND e.state='succeeded'",analysis).fetchone()[0]==20)
        explicit=providers.Simulated()
        service.explain_alert(connection,alerts[-1],explicit,model)
        check('explicit_individual_request_only_one',explicit.calls==1)
        check('all_original_alerts_unchanged',cursor.execute('SELECT COUNT(*) FROM ops.Alert WHERE analysis_id=?',analysis).fetchone()[0]==21)
    report={'result':'passed','command':'python tests/integration/test_ai_budget.py','database':database,'analysis_id':analysis,'provider':'simulated','real_sql_server':True,'new_real_provider_calls':0,'checks':checks,'check_count':len(checks),'initial_calls':first.calls,'replay_calls':second.calls,'explicit_calls':explicit.calls}
    (ROOT/'docs/evidence/final/ai-budget.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','checks':len(checks),'real_provider_calls':0}))


if __name__=='__main__':
    main()
