"""T-051/052 PR-015: isolated semantic view fixture; never admitted through Silver."""

from contextlib import closing
from datetime import date
from decimal import Decimal
import importlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT),str(ROOT/'src')]
base=importlib.import_module('tests.integration.api.test_data_contracts')


def main():
    fixture=json.loads((ROOT/'.cache/api-database.json').read_text())
    database,snapshot=fixture['database'],fixture['snapshot_id']
    assert database.startswith('TransitBI_api_')
    migrator=base.settings_module.load_settings(ROOT/'.env',identity='MIGRATOR',database=database)
    api=base.settings_module.load_settings(ROOT/'.env',identity='API',database=database)
    app=base.create_app(lambda:api)
    token=api.reader_token.get_secret_value()
    checks=[]
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    with closing(migrator.connect()) as connection:
        cursor=connection.cursor()
        cursor.execute('CREATE TABLE gold.ApiMetricOracle(snapshot_id UNIQUEIDENTIFIER,total_amount DECIMAL(19,4) NULL,distance_miles DECIMAL(19,4) NULL,duration_seconds BIGINT,payment_type BIGINT,tip_amount DECIMAL(19,4),fare_amount DECIMAL(19,4),pickup_at DATETIME2,pickup_zone_key INT,dropoff_zone_key INT)')
        cursor.executemany("INSERT gold.ApiMetricOracle VALUES(?,?,?,?,1,1,10,'20240115',?,?)",[(snapshot,10,2,600,1,2),(snapshot,20,0,1200,1,3),(snapshot,-5,3,1800,2,2),(snapshot,None,None,2400,2,3)])
        cursor.execute('CREATE OR ALTER VIEW gold.v_metric_source AS SELECT * FROM gold.ApiMetricOracle')
        cursor.execute('CREATE OR ALTER VIEW gold.v_metric_quality AS SELECT snapshot_id,CONVERT(DATE,pickup_at) AS pickup_date,pickup_zone_key,dropoff_zone_key,CONVERT(BIT,1) AS is_eligible,CONVERT(BIT,0) AS has_quality_issue FROM gold.ApiMetricOracle')
        cursor.execute("INSERT gold.dim_zone SELECT n,'Synthetic','Synthetic','Synthetic' FROM (VALUES(2),(3))v(n) WHERE NOT EXISTS(SELECT 1 FROM gold.dim_zone z WHERE z.zone_key=v.n)")
        connection.commit()
        cursor.execute('SELECT total_amount,distance_miles,duration_seconds,payment_type,tip_amount,fare_amount,CONVERT(DATE,pickup_at) AS pickup_date,pickup_zone_key,dropoff_zone_key,CONVERT(BIT,1) AS is_eligible INTO #metric_input FROM gold.ApiMetricOracle')
        reference=(ROOT/'tests/integration/reference/metrics.sql').read_text()
        names=('accepted_trips','amount_eligible_trips','total_amount_usd','average_amount_usd','average_distance_miles','average_duration_minutes','amount_per_mile_usd','card_tips_usd','card_tip_rate')
        for pickup,dropoff in ((None,None),(1,None),(None,2),(1,2)):
            query='snapshot_id='+snapshot
            if pickup is not None:
                query+='&pickup_location_id='+str(pickup)
            if dropoff is not None:
                query+='&dropoff_location_id='+str(dropoff)
            response=base.request(app,'/api/v1/metrics',token=token,query=query)
            check('http_200_'+str((pickup,dropoff)),response[0]==200)
            expected=cursor.execute(reference,date(2024,1,1),date(2024,1,31),pickup,pickup,dropoff,dropoff).fetchone()
            actual=response[1]['metrics']
            check('sql_json_agreement_'+str((pickup,dropoff)),all(abs(Decimal(str(actual[name]))-Decimal(value))<=Decimal('0.000001') for name,value in zip(names,expected,strict=True)))
        all_metrics=base.request(app,'/api/v1/metrics',token=token,query='snapshot_id='+snapshot)[1]['metrics']
        check('explicit_PR015_oracle',all_metrics['accepted_trips']==4 and all_metrics['total_amount_usd']==30 and all_metrics['average_amount_usd']==15 and abs(all_metrics['average_distance_miles']-5/3)<1e-6 and all_metrics['average_duration_minutes']==25 and all_metrics['amount_per_mile_usd']==5)
        empty=base.request(app,'/api/v1/metrics',token=token,query='snapshot_id='+snapshot+'&date_to=2024-01-15')[1]['metrics']
        check('exclusive_end_and_empty_null',empty['accepted_trips']==0 and empty['total_amount_usd'] is None and empty['card_tip_rate'] is None)
        cursor.execute('CREATE OR ALTER VIEW gold.v_metric_source AS SELECT *,payment_key AS payment_type FROM gold.FactTripSnapshot')
        cursor.execute('CREATE OR ALTER VIEW gold.v_metric_quality AS SELECT q.*,d.calendar_date AS pickup_date FROM gold.FactQualityRow q LEFT JOIN gold.dim_date d ON d.date_key=q.pickup_date_key')
        connection.commit()
    report={'result':'passed','database':database,'real_sql_server':True,'semantic_fixture_bypasses_silver':True,'dax_verified':False,'api_verified':True,'checks':checks,'check_count':len(checks),'metrics':all_metrics,'command':'python tests/integration/api/test_metric_oracle.py'}
    (ROOT/'docs/evidence/api-anomalies/metric-oracle.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','checks':len(checks)}))


if __name__=='__main__':
    main()
