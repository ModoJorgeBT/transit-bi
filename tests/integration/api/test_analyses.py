"""T-053..061 and T-066: real SQL/worker/ASGI, deterministic full-month synthetic oracle."""

from contextlib import closing
from copy import deepcopy
from datetime import datetime,timedelta
import hashlib
import importlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'infra/docker')]
base=importlib.import_module('tests.integration.api.test_data_contracts')
request=base.request


def main():
    database='TransitBI_analysis_'+uuid4().hex[:8]
    base.migrations.render()
    base.provision.provision(database)
    code,log=base.migrations.flyway('migrate',database)
    assert code==0,log
    base.provision.attach_roles(database)
    cache=ROOT/'.cache'/database
    cache.mkdir(exist_ok=True)
    rows=[]
    for day in range(1,32):
        if day==15:
            continue
        for index in range(101):
            pickup=datetime(2024,1,day,8)+timedelta(seconds=index)
            total=-10.0 if index==100 else 30.0 if day==16 else 20.0
            rows.append(base.builders.yellow_trip(tpep_pickup_datetime=pickup,tpep_dropoff_datetime=pickup+timedelta(minutes=20 if day==17 else 10),PULocationID=1,DOLocationID=1,total_amount=total,fare_amount=total,extra=0.0,mta_tax=0.0,tip_amount=0.0,tolls_amount=0.0,improvement_surcharge=0.0,congestion_surcharge=0.0,Airport_fee=0.0))
    rows.append(base.builders.yellow_trip(tpep_pickup_datetime=datetime(2024,1,1,9),tpep_dropoff_datetime=datetime(2024,1,1,9,10),PULocationID=999,DOLocationID=1))
    base.pq.write_table(base.pa.Table.from_pylist(rows),cache/'synthetic.parquet')
    (cache/'taxi_zone_lookup.csv').write_text('LocationID,Borough,Zone,service_zone\n1,Test,Test,Test\n',encoding='utf-8')
    def configured(identity):
        return base.settings_module.load_settings(ROOT/'.env',identity=identity,database=database).model_copy(update={'raw_dir':cache,'processed_dir':cache/'processed','catalog_dir':ROOT/'infra/docker/config/catalogs','anomaly_config':ROOT/'infra/docker/config/anomaly-v1.json','batch_rows':500})
    api,worker=configured('API'),configured('WORKER')
    app=base.create_app(lambda:api)
    reader,operator=api.reader_token.get_secret_value(),api.operator_token.get_secret_value()
    checks=[]
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    ingestion=request(app,'/api/v1/ingestions',method='POST',body={'service':'yellow','period':'2024-01','source_mode':'local','local_filename':'synthetic.parquet'},token=operator,key='month')[1]
    check('worker_ingests_synthetic_month',base.worker.run_once(worker))
    check('ingestion_succeeded',request(app,'/api/v1/jobs/'+ingestion['job_id'],token=reader)[1]['state']=='succeeded')
    publication=request(app,'/api/v1/publications',token=reader)[1]
    snapshot=publication['snapshot_id']
    body={'snapshot_id':snapshot,'ruleset_version':'anomaly-v1'}
    check('missing_snapshot_409',request(app,'/api/v1/analyses',method='POST',body=body|{'snapshot_id':str(uuid4())},token=operator,key='missing')[0]==409)
    check('unsupported_ruleset_422',request(app,'/api/v1/analyses',method='POST',body=body|{'ruleset_version':'invented'},token=operator,key='version')[0]==422)
    check('reader_analysis_403',request(app,'/api/v1/analyses',method='POST',body=body,token=reader,key='reader')[0]==403)
    status,created,headers=request(app,'/api/v1/analyses',method='POST',body=body,token=operator,key='analysis')
    check('analysis_enqueues_202',status==202 and created['analysis_id'] and headers[b'location'].decode().endswith(created['job_id']))
    same=request(app,'/api/v1/analyses',method='POST',body=body,token=operator,key='other-key')[1]
    check('config_identity_reuses_queued_job',same['job_id']==created['job_id'] and same['analysis_id']==created['analysis_id'])
    check('worker_dispatches_analysis',base.worker.run_once(worker))
    analysis=request(app,'/api/v1/analyses/'+created['analysis_id'],token=reader)
    check('analysis_succeeded',analysis[0]==200 and analysis[1]['state']=='succeeded')
    summary=analysis[1]['summary']
    check('grid_and_unknown_coverage',summary['total_buckets']==2232 and summary['unknown_zone_trips']==1)
    check('all_evaluation_states_persisted',summary['normal']>0 and summary['not_evaluable']>0 and summary['anomalous']==3 and summary['alerts']==3)
    again=request(app,'/api/v1/analyses',method='POST',body=body,token=operator,key='analysis')
    check('completed_analysis_200_cached',again[0]==200 and again[1]['reused'] and again[1]['analysis_id']==created['analysis_id'])
    query='analysis_id='+created['analysis_id']
    page=request(app,'/api/v1/alerts',token=reader,query=query+'&limit=1')
    seen=[]
    while True:
        check('page_success',page[0]==200)
        seen.extend(item['alert_id'] for item in page[1]['items'])
        cursor=page[1]['next_cursor']
        if not cursor:
            break
        page=request(app,'/api/v1/alerts',token=reader,query=query+'&limit=1&cursor='+cursor)
    check('keyset_without_duplicates',len(seen)==len(set(seen))==3)
    details=[request(app,'/api/v1/alerts/'+identifier,token=reader)[1] for identifier in seen]
    by_rule={item['rule_id']:item for item in details}
    check('demand_zero_high',by_rule['demand_hourly']['observed_value']==0 and by_rule['demand_hourly']['baseline_median']==101 and by_rule['demand_hourly']['severity']=='high')
    check('amount_negative_excluded_medium',by_rule['amount_hourly']['observed_value']==30 and by_rule['amount_hourly']['baseline_median']==20 and by_rule['amount_hourly']['observed_support']==100 and by_rule['amount_hourly']['severity']=='medium')
    check('duration_minutes_high',by_rule['duration_hourly']['observed_value']==20 and by_rule['duration_hourly']['baseline_median']==10 and by_rule['duration_hourly']['severity']=='high')
    required={'alert_id','analysis_id','snapshot_id','rule_id','ruleset_version','bucket_start_local','bucket_end_local','location_id','metric','unit','observed_value','baseline_median','baseline_mad','robust_score','absolute_deviation','relative_deviation','observed_support','reference_support','thresholds','direction','severity','attention_level','analysis_mode','created_at_utc','explanation_state'}
    check('complete_immutable_evidence',all(required<=set(item) and item['attention_level']=='N1' and item['analysis_mode']=='retrospective' and item['reference_bucket_count']>=6 for item in details))
    check('template_explicit_no_llm_claim',all(item['explanation']['content']['origin']=='template' and item['explanation_state']=='skipped_disabled' for item in details))
    check('severity_filter',len(request(app,'/api/v1/alerts',token=reader,query=query+'&severity=high')[1]['items'])==2)
    check('rule_filter',len(request(app,'/api/v1/alerts',token=reader,query=query+'&rule_id=amount_hourly')[1]['items'])==1)
    check('explanation_filter',len(request(app,'/api/v1/alerts',token=reader,query=query+'&explanation_status=skipped_disabled')[1]['items'])==3)
    service=importlib.import_module('ai_agent.service')
    ai=importlib.import_module('ai_agent.providers')
    model=ai.load_model(SimpleNamespace(ai_models_path=ROOT/'infra/docker/config/models.json',ai_model_config_id='azure-foundry-gpt-4-1-mini-v1'))
    prompt=service.prompt_text()
    def latest_states(connection,text):
        rows=connection.cursor().execute("SELECT e.alert_id,e.state FROM ops.AlertExplanation e JOIN ops.Alert a ON a.alert_id=e.alert_id WHERE a.analysis_id=? AND e.prompt_hash=? ORDER BY e.created_at_utc,e.explanation_id",created['analysis_id'],hashlib.sha256(text.encode()).hexdigest()).fetchall()
        return {alert:state for alert,state in rows}
    with closing(worker.connect()) as connection:
        first=ai.Simulated()
        service.explain_analysis(connection,created['analysis_id'],first,model,budget=2)
        check('budget_caps_provider_calls',first.calls==2)
        check('budget_overflow_is_pending',sorted(latest_states(connection,prompt).values())==['pending_budget','succeeded','succeeded'])
        second=ai.Simulated()
        service.explain_analysis(connection,created['analysis_id'],second,model,budget=2)
        check('initial_replay_does_not_expand_budget',second.calls==0 and sorted(latest_states(connection,prompt).values())==['pending_budget','succeeded','succeeded'])
        third=ai.Simulated()
        service.explain_analysis(connection,created['analysis_id'],third,model,budget=20)
        check('explicit_larger_test_budget_explains_remaining',third.calls==1)
        check('analysis_explanation_counts_follow_persisted_state',request(app,'/api/v1/analyses/'+created['analysis_id'],token=reader)[1]['summary']['explanations']=={'succeeded':3})
        failing=prompt+'\n# fallo controlado'
        broken=ai.Simulated(failures=[ai.ProviderError('provider_failed')])
        service.explain_analysis(connection,created['analysis_id'],broken,model,budget=1,prompt=failing)
        evidence_kept=connection.cursor().execute("SELECT COUNT(*) FROM ops.AlertExplanation e JOIN ops.Alert a ON a.alert_id=e.alert_id WHERE a.analysis_id=? AND e.state='failed' AND e.error_code='provider_failed' AND e.explanation_json IS NOT NULL",created['analysis_id']).fetchone()[0]
        check('failure_keeps_template_evidence',evidence_kept==1 and broken.calls==1)
        recovered=ai.Simulated()
        service.explain_analysis(connection,created['analysis_id'],recovered,model,budget=20,prompt=failing)
        check('invalid_failure_requires_explicit_retry',recovered.calls==2)
        failed_id=connection.cursor().execute("SELECT TOP(1) e.alert_id FROM ops.AlertExplanation e JOIN ops.Alert a ON a.alert_id=e.alert_id WHERE a.analysis_id=? AND e.prompt_hash=? AND e.state='failed'",created['analysis_id'],hashlib.sha256(failing.encode()).hexdigest()).fetchone()[0]
        service.explain_alert(connection,failed_id,recovered,model,prompt=failing)
        check('failed_explanation_recovers_without_new_alerts',recovered.calls==3 and set(latest_states(connection,failing).values())=={'succeeded'} and len(request(app,'/api/v1/alerts',token=reader,query=query)[1]['items'])==3)
    check('invalid_limit_cursor_422',request(app,'/api/v1/alerts',token=reader,query=query+'&limit=101')[0]==422 and request(app,'/api/v1/alerts',token=reader,query=query+'&cursor=invalid')[0]==422)
    check('missing_analysis_and_alert_404',request(app,'/api/v1/analyses/'+str(uuid4()),token=reader)[0]==404 and request(app,'/api/v1/alerts/'+str(uuid4()),token=reader)[0]==404)
    pipeline=importlib.import_module('monitoring.anomalies.pipeline')
    reused=pipeline.analyse(worker,body)
    check('direct_reanalysis_cached',reused['reused'] and reused['analysis_id']==created['analysis_id'])
    config=importlib.import_module('monitoring.anomalies.config').load(worker.anomaly_config)
    changed=deepcopy(config)
    changed['rules']['amount_hourly']['absolute_threshold']=6
    variant=pipeline.analyse(worker,body,config_override=changed)
    check('config_hash_separates_analysis',variant['analysis_id']!=created['analysis_id'] and variant['config_hash']!=summary['config_hash'])
    with closing(worker.connect()) as connection:
        before=connection.cursor().execute('SELECT COUNT_BIG(*) FROM gold.FactAnomalyEvaluation WHERE analysis_id=?',created['analysis_id']).fetchone()[0]
        check('persisted_evaluation_count',before==2232)
        # A separate failed explanation attempt must not multiply deterministic alerts.
        connection.cursor().execute("INSERT ops.AlertExplanation(alert_id,provider,model,prompt_version,prompt_hash,package_hash,state,explanation_json,latency_ms) VALUES(?,'synthetic','test','test',?,?,'succeeded',?,0)",seen[0],'0'*64,'0'*64,json.dumps({'origin':'synthetic_test_only','summary':'Controlled fixture'}))
        connection.cursor().execute("INSERT ops.AlertExplanation(alert_id,provider,model,prompt_version,prompt_hash,package_hash,state,latency_ms) VALUES(?,'template','test','test',?,?,'failed',0)",seen[0],'0'*64,'0'*64)
        connection.commit()
    check('multiple_explanations_do_not_duplicate_alerts',len(request(app,'/api/v1/alerts',token=reader,query=query)[1]['items'])==3)
    preferred=request(app,'/api/v1/alerts/'+seen[0],token=reader)[1]
    check('latest_valid_explanation_preferred_over_failure',preferred['explanation_state']=='succeeded' and preferred['explanation']['content']['origin']=='synthetic_test_only')
    explain_prompt=service.prompt_text()+'\n# T-067 endpoint checks'
    explain_hash=hashlib.sha256(explain_prompt.encode()).hexdigest()
    def explanation_handler(provider):
        def handle(settings,parameters):
            with closing(settings.connect()) as connection:
                service.explain_alert(connection,parameters['alert_id'],provider,model,prompt=explain_prompt)
        return handle
    target=seen[1]
    path='/api/v1/alerts/'+target+'/explanations'
    explanation_body={'prompt_version':'v1','model_config_id':'azure-foundry-gpt-4-1-mini-v1'}
    status,first,headers=request(app,path,method='POST',body=explanation_body,token=operator,key='explain-1')
    check('explanation_enqueues_202',status==202 and headers[b'location'].decode().endswith(first['job_id']))
    check('explanation_reader_403',request(app,path,method='POST',body=explanation_body,token=reader,key='explain-reader')[0]==403)
    check('explanation_missing_alert_404',request(app,'/api/v1/alerts/'+str(uuid4())+'/explanations',method='POST',body=explanation_body,token=operator,key='explain-missing')[0]==404)
    check('explanation_job_completes_on_provider_failure',base.worker.run_once(worker,handler=explanation_handler(ai.Simulated(failures=[ai.ProviderError('provider_failed')]))))
    with closing(worker.connect()) as connection:
        check('provider_failure_recorded_as_failed_row',connection.cursor().execute("SELECT COUNT(*) FROM ops.AlertExplanation WHERE alert_id=? AND prompt_hash=? AND state='failed'",target,explain_hash).fetchone()[0]==1)
    retry_status,retry,headers=request(app,path,method='POST',body=explanation_body,token=operator,key='explain-2')
    check('retry_enqueues_new_job_202',retry_status==202 and retry['job_id']!=first['job_id'])
    check('same_key_reuses_job',request(app,path,method='POST',body=explanation_body,token=operator,key='explain-2')[1]['job_id']==retry['job_id'])
    check('retry_job_completes',base.worker.run_once(worker,handler=explanation_handler(ai.Simulated())))
    with closing(worker.connect()) as connection:
        check('retry_recovers_without_new_alert',latest_states(connection,explain_prompt).get(target.upper())=='succeeded' and len(request(app,'/api/v1/alerts',token=reader,query=query)[1]['items'])==3)
    original=pipeline.evaluate_month
    failed_config=deepcopy(config)
    failed_config['rules']['amount_hourly']['absolute_threshold']=7
    def interrupted(*args,**kwargs):
        for index,item in enumerate(original(*args,**kwargs)):
            if index==1001:
                raise RuntimeError('controlled_failure_after_first_batch')
            yield item
    pipeline.evaluate_month=interrupted
    try:
        try:
            pipeline.analyse(worker,body,config_override=failed_config)
        except RuntimeError:
            pass
        else:
            raise AssertionError('Controlled failure did not occur')
    finally:
        pipeline.evaluate_month=original
    with closing(worker.connect()) as connection:
        failed=connection.cursor().execute("SELECT analysis_id FROM ops.AnalysisRun WHERE snapshot_id=? AND state='failed'",snapshot).fetchone()
        check('failed_analysis_rolls_back_evaluations',failed is not None and connection.cursor().execute('SELECT COUNT_BIG(*) FROM gold.FactAnomalyEvaluation WHERE analysis_id=?',failed[0]).fetchone()[0]==0)
    check('analysis_failure_preserves_publication',request(app,'/api/v1/publications',token=reader)[1]['snapshot_id']==snapshot)
    report={'result':'passed','database':database,'snapshot_id':snapshot,'analysis_id':created['analysis_id'],'input_rows':len(rows),'summary':summary,'checks':checks,'check_count':len(checks),'real_sql_server':True,'llm_called':False,'command':'python tests/integration/api/test_analyses.py','fixture_sha256':hashlib.sha256((cache/'synthetic.parquet').read_bytes()).hexdigest()}
    (ROOT/'docs/evidence/api-anomalies/analyses.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','checks':len(checks),'summary':summary}))


if __name__=='__main__':
    main()
