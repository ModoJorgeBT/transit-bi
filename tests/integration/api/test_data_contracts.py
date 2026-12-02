"""T-048..052: actual ASGI contracts against a fresh SQL Server database."""

from datetime import datetime,timedelta
import importlib
import json
from pathlib import Path
import sys
from uuid import uuid4

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'infra/docker')]
provision=importlib.import_module('prepare_phase_b')
migrations=importlib.import_module('migrate')
settings_module=importlib.import_module('api.settings')
create_app=importlib.import_module('api.app').create_app
request=importlib.import_module('tests.unit.test_api_contracts').request
worker=importlib.import_module('monitoring.worker')
builders=importlib.import_module('tests.fixtures.builders')
pa=importlib.import_module('pyarrow')
pq=importlib.import_module('pyarrow.parquet')


def main():
    database='TransitBI_api_'+uuid4().hex[:8]
    migrations.render()
    provision.provision(database)
    code,log=migrations.flyway('migrate',database)
    assert code==0,log
    provision.attach_roles(database)
    cache=ROOT/'.cache/api-fixtures'
    cache.mkdir(exist_ok=True)
    rows=[builders.yellow_trip(PULocationID=1,DOLocationID=1,tpep_pickup_datetime=datetime(2024,1,15,8)+timedelta(minutes=i),tpep_dropoff_datetime=datetime(2024,1,15,8,10)+timedelta(minutes=i)) for i in range(20)]
    pq.write_table(pa.Table.from_pylist(rows),cache/'synthetic.parquet')
    (cache/'taxi_zone_lookup.csv').write_text('LocationID,Borough,Zone,service_zone\n1,Test,Test,Test\n264,Unknown,N/A,N/A\n',encoding='utf-8')
    def configured(identity):
        return settings_module.load_settings(ROOT/'.env',identity=identity,database=database).model_copy(update={'raw_dir':cache,'processed_dir':cache/'processed','catalog_dir':ROOT/'infra/docker/config/catalogs','anomaly_config':ROOT/'infra/docker/config/anomaly-v1.json','batch_rows':7})
    api=configured('API')
    reader=api.reader_token.get_secret_value()
    operator=api.operator_token.get_secret_value()
    assert reader and operator and reader!=operator
    app=create_app(lambda:api)
    checks=[]
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    check('unauthorized_401',request(app,'/api/v1/publications')[0]==401)
    check('reader_post_403',request(app,'/api/v1/ingestions',method='POST',body={},token=reader,key='x')[0]==403)
    initial=request(app,'/api/v1/publications',token=reader)
    check('no_publication_404',initial[0]==404)
    check('invalid_uuid_422',request(app,'/api/v1/jobs/not-uuid',token=reader)[0]==422)
    body={'service':'yellow','period':'2024-01','source_mode':'local','local_filename':'synthetic.parquet'}
    code,created,headers=request(app,'/api/v1/ingestions',method='POST',body=body,token=operator,key='source-1')
    check('enqueue_returns_202_location',code==202 and headers.get(b'location',b'').decode().endswith(created['job_id']))
    check('enqueue_does_not_process_rows',request(app,'/api/v1/publications',token=reader)[0]==404)
    repeated=request(app,'/api/v1/ingestions',method='POST',body=dict(reversed(list(body.items()))),token=operator,key='source-1')
    check('equivalent_request_reuses_job',repeated[0]==202 and repeated[1]['job_id']==created['job_id'] and repeated[1]['reused'])
    check('different_body_same_key_409',request(app,'/api/v1/ingestions',method='POST',body=body|{'local_filename':'other.parquet'},token=operator,key='source-1')[0]==409)
    check('unknown_field_422',request(app,'/api/v1/ingestions',method='POST',body=body|{'extra':1},token=operator,key='extra')[0]==422)
    check('traversal_422',request(app,'/api/v1/ingestions',method='POST',body=body|{'local_filename':'../secret.parquet'},token=operator,key='unsafe')[0]==422)
    check('worker_dispatch',worker.run_once(configured('WORKER')))
    completed=request(app,'/api/v1/ingestions',method='POST',body=body,token=operator,key='source-1')
    check('completed_returns_200_reused',completed[0]==200 and completed[1]['reused'] and completed[1]['run_id'])
    job=request(app,'/api/v1/jobs/'+created['job_id'],token=reader)
    check('job_state_matches_sql',job[0]==200 and job[1]['state']=='succeeded' and job[1]['attempts']==1)
    run_id=completed[1]['run_id']
    run=request(app,'/api/v1/runs/'+run_id,token=reader)
    quality=request(app,'/api/v1/runs/'+run_id+'/quality',token=reader)
    check('run_and_quality_counts',run[0]==quality[0]==200 and run[1]['received_rows']==20 and quality[1]['reconciled'])
    publication=request(app,'/api/v1/publications',token=reader)
    check('active_publication',publication[0]==200 and publication[1]['snapshot_id']==run[1]['snapshot_id'])
    snapshot=run[1]['snapshot_id']
    metrics=request(app,'/api/v1/metrics',token=reader,query='snapshot_id='+snapshot)
    check('metrics_population',metrics[0]==200 and metrics[1]['metrics']['accepted_trips']==20 and metrics[1]['denominators']['average_amount_usd']==20)
    check('exclusive_end_filter',request(app,'/api/v1/metrics',token=reader,query='snapshot_id='+snapshot+'&date_to=2024-01-15')[1]['metrics']['accepted_trips']==0)
    empty=request(app,'/api/v1/metrics',token=reader,query='snapshot_id='+snapshot+'&pickup_location_id=264')
    check('empty_metrics_null_ratios',empty[0]==200 and empty[1]['metrics']['accepted_trips']==0 and empty[1]['metrics']['average_amount_usd'] is None)
    check('invalid_zone_422',request(app,'/api/v1/metrics',token=reader,query='snapshot_id='+snapshot+'&pickup_location_id=999999')[0]==422)
    check('sql_injection_422',request(app,'/api/v1/metrics',token=reader,query='snapshot_id='+snapshot+'&pickup_location_id=1%20OR%201=1')[0]==422)
    check('bad_date_range_422',request(app,'/api/v1/metrics',token=reader,query='snapshot_id='+snapshot+'&date_from=2024-01-20&date_to=2024-01-19')[0]==422)
    pq.write_table(pa.Table.from_pylist([builders.yellow_trip(total_amount=18)]),cache/'conflict.parquet')
    conflict=request(app,'/api/v1/ingestions',method='POST',body=body|{'local_filename':'conflict.parquet'},token=operator,key='conflict')
    check('period_conflict_is_asynchronous',conflict[0]==202 and worker.run_once(configured('WORKER')))
    conflict_job=request(app,'/api/v1/jobs/'+conflict[1]['job_id'],token=reader)[1]
    check('period_conflict_persists_sanitized_error',conflict_job['state']=='failed' and conflict_job['error_code']=='source_period_conflict')
    check('period_conflict_preserves_publication',request(app,'/api/v1/publications',token=reader)[1]['snapshot_id']==snapshot)
    check('missing_resource_404',request(app,'/api/v1/runs/'+str(uuid4()),token=reader)[0]==404)
    unavailable=api.model_copy(update={'database':'TransitBI_api_absent'})
    failed=request(create_app(lambda:unavailable),'/api/v1/publications',token=reader)
    check('database_failure_503_uniform',failed[0]==503 and set(failed[1])=={'error','request_id'})
    document=app.openapi()
    check('functional_openapi_authenticated',all(operation.get('security') for path,operations in document['paths'].items() if path.startswith('/api/v1') for operation in operations.values()))
    destination=ROOT/'docs/evidence/api-anomalies'
    destination.mkdir(parents=True,exist_ok=True)
    (ROOT/'docs/data_dictionary/contracts/openapi.json').write_text(json.dumps(document,indent=2)+'\n',encoding='utf-8')
    report={'result':'passed','database':database,'snapshot_id':snapshot,'checks':checks,'check_count':len(checks),'command':'python tests/integration/api/test_data_contracts.py','real_sql_server':True,'api_secrets_logged':False}
    (destination/'api-data.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (ROOT/'.cache/api-database.json').write_text(json.dumps({'database':database,'snapshot_id':snapshot}),encoding='utf-8')
    print(json.dumps({'result':'passed','checks':len(checks),'database':database}))


if __name__=='__main__':
    main()
