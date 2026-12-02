"""T-069..076: refresh the HTML semantic equivalent against real SQL Server."""

from contextlib import closing
from datetime import datetime,timezone
import importlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'src')]
load=importlib.import_module('api.settings').load_settings
create_app=importlib.import_module('api.app').create_app
request=importlib.import_module('tests.unit.test_api_contracts').request


def main():
    settings=load(ROOT/'.env',identity='API')
    app=create_app(lambda:settings)
    token=settings.reader_token.get_secret_value()
    publication=request(app,'/api/v1/publications',token=token)[1]
    snapshot=publication['snapshot_id']
    started=time.monotonic()
    response=request(app,'/api/v1/bi/dashboard',token=token,query='snapshot_id='+snapshot)
    assert response[0]==200,response[1]
    data=response[1]
    elapsed=time.monotonic()-started
    checks=[]
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    check('full_month_count',data['metrics']['metrics']['accepted_trips']==2963720)
    for group in ('daily','hourly','heatmap','origins','destinations','payments'):
        check(group+'_reconciles',sum(row['trips'] for row in data[group])==2963720)
    check('quality_reconciles',data['quality_file']['received_rows']==2964624 and data['quality_file']['accepted_rows']+data['quality_file']['rejected_rows']==2964624)
    check('analysis_same_snapshot',data['analysis'] and data['analysis']['snapshot_id']==snapshot and data['analysis']['summary']['total_buckets']==580320)
    check('alert_rows_unique',len(data['alerts'])==len({row['alert_id'] for row in data['alerts']}))
    filtered=request(app,'/api/v1/bi/dashboard',token=token,query='snapshot_id='+snapshot+'&date_from=2024-01-15&date_to=2024-01-16&pickup_location_id=161&dropoff_location_id=230')
    check('date_both_zone_filter',filtered[0]==200 and len(filtered[1]['daily'])<=1 and all(row['pickup_zone_key']==161 for row in filtered[1]['origins']) and all(row['dropoff_zone_key']==230 for row in filtered[1]['destinations']))
    check('quality_rule_scope_explicit',filtered[1]['quality_file']==data['quality_file'])
    check('invalid_range_422',request(app,'/api/v1/bi/dashboard',token=token,query='snapshot_id='+snapshot+'&date_from=2024-02-01')[0]==422)
    check('auth_required',request(app,'/api/v1/bi/dashboard',query='snapshot_id='+snapshot)[0]==401)
    reader=load(ROOT/'.env',identity='POWERBI')
    with closing(reader.connect()) as connection:
        cursor=connection.cursor()
        check('powerbi_readonly_snapshot_access',cursor.execute('SELECT COUNT_BIG(*) FROM gold.vw_fact_trip WHERE snapshot_id=?',snapshot).fetchone()[0]==2963720)
        permissions=tuple(cursor.execute("SELECT HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','UPDATE'),HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','INSERT'),HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','DELETE'),IS_ROLEMEMBER('db_owner')").fetchone())
        check('powerbi_no_dml',permissions==(0,0,0,0))
    destination=ROOT/'docs/evidence/bi'
    destination.mkdir(exist_ok=True)
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'command':'python tests/integration/test_bi.py','checks':checks,'check_count':len(checks),'snapshot_id':snapshot,'analysis_id':data['analysis']['analysis_id'],'full_refresh_seconds':elapsed,'metrics':data['metrics'],'data_counts':{key:len(data[key]) for key in ('daily','hourly','heatmap','zones','origins','destinations','routes','payments','alerts')},'filter_result':filtered[1]['metrics'],'real_sql_server':True}
    (destination/'refresh.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    (ROOT/'.cache/dashboard-preview.json').write_text(json.dumps(data),encoding='utf-8')
    print(json.dumps({'result':'passed','checks':len(checks),'refresh_seconds':elapsed}))


if __name__=='__main__':
    main()
