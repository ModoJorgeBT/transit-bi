"""T-047: execute independent PR-015 on SQL Server, outside Bronze/Silver."""

from contextlib import closing
from datetime import date
from decimal import Decimal
import importlib
import json
from pathlib import Path
import sys
import uuid

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
load_settings=importlib.import_module('api.settings').load_settings


def main():
    database=json.loads((ROOT/'.cache/pipeline-database.json').read_text())['database']
    assert database.startswith('TransitBI_pipeline_')
    settings=load_settings(ROOT/'.env',database=database)
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        cursor.execute('CREATE TABLE #metric_input(total_amount DECIMAL(19,4) NULL,distance_miles DECIMAL(19,4) NULL,duration_seconds BIGINT NOT NULL,payment_type BIGINT,tip_amount DECIMAL(19,4),fare_amount DECIMAL(19,4),pickup_date DATE,pickup_zone_key INT,dropoff_zone_key INT,is_eligible BIT)')
        cursor.executemany("INSERT #metric_input VALUES(?,?,?,1,1,10,'20240115',?,?,1)",[(10,2,600,1,2),(20,0,1200,1,3),(-5,3,1800,2,2),(None,None,2400,2,3)])
        query=(ROOT/'tests/integration/reference/metrics.sql').read_text(encoding='utf-8')
        def get(pickup=None,dropoff=None,start=date(2024,1,1),end=date(2024,1,31)):
            return tuple(cursor.execute(query,start,end,pickup,pickup,dropoff,dropoff).fetchone())
        all_metrics=get()
        expected=(Decimal(4),Decimal(2),Decimal(30),Decimal(15),Decimal(5)/3,Decimal(25),Decimal(5),Decimal(4),Decimal('0.1'))
        assert all(abs(Decimal(actual)-target)<=Decimal('0.000001') for actual,target in zip(all_metrics,expected,strict=True))
        assert get(1)[0]==2 and get(dropoff=2)[0]==2 and get(1,2)[0]==1
        empty=get(start=date(2024,2,1),end=date(2024,2,2))
        assert empty[0]==empty[1]==0 and all(value is None for value in empty[2:])
        # Origin/payment participation denominators retain destination/date context.
        assert Decimal(get(1,2)[0])/get(dropoff=2)[0]==Decimal('0.5')
        cursor.execute('CREATE TABLE #selected_zones(zone_key INT); CREATE TABLE #selected_payments(payment_key BIGINT); INSERT #selected_zones VALUES(1),(2); INSERT #selected_payments VALUES(1),(2); UPDATE #metric_input SET payment_type=2 WHERE total_amount<0;')
        shares=(ROOT/'tests/integration/reference/participations.sql').read_text(encoding='utf-8')
        population=list(cursor.execute(shares,date(2024,1,1),date(2024,1,31),None,None))
        assert all(abs(Decimal(row[3])-Decimal('0.5'))<=Decimal('0.000001') for row in population)
        assert all(abs(Decimal(row[4])- (Decimal('0.75') if row[1]==1 else Decimal('0.25')))<=Decimal('0.000001') for row in population)
        assert get()[7]==Decimal(3)
        snapshot=cursor.execute('SELECT TOP(1) snapshot_id FROM ops.Publication WHERE is_active=1').fetchone()[0]
        analysis=str(uuid.uuid4())
        cursor.execute("INSERT ops.AnalysisRun(analysis_id,snapshot_id,rules_version,config_hash,config_json,state) VALUES(?,?,'oracle',?,'{}','succeeded')",analysis,snapshot,uuid.uuid4().hex*2)
        alerts=(ROOT/'tests/integration/reference/alerts.sql').read_text(encoding='utf-8')
        assert tuple(cursor.execute(alerts,analysis).fetchone())==(0,0)
        for hour,severity in ((8,'high'),(9,'medium')):
            bucket=f'20240115 {hour:02d}:00:00'
            cursor.execute("INSERT gold.FactAnomalyEvaluation(analysis_id,rule_id,bucket_start_local,pickup_zone_key,state,support_count,reference_count,reference_bucket_dates,reference_values,eligible_population,evidence_json,decision_reason,rules_version,metric,unit,reference_support,thresholds_json) VALUES(?,'oracle',?,-1,'anomalous',100,8,'[]','[]','{}','{}','synthetic','oracle','records','records',800,'{}')",analysis,bucket)
            alert=str(uuid.uuid4())
            cursor.execute("INSERT ops.Alert(alert_id,analysis_id,rule_id,bucket_start_local,pickup_zone_key,severity) VALUES(?,?,'oracle',?,-1,?)",alert,analysis,bucket,severity)
            for state in ('failed','succeeded'):
                cursor.execute("INSERT ops.AlertExplanation(alert_id,provider,model,prompt_version,prompt_hash,package_hash,state) VALUES(?,'synthetic','synthetic','oracle',?,?,?)",alert,'a'*64,'b'*64,state)
        assert tuple(cursor.execute(alerts,analysis).fetchone())==(2,1)
        connection.rollback()
    report={'result':'passed','database':database,'command':'python tests/integration/test_metric_oracle.py','real_sql_server':True,'oracle':list(map(str,all_metrics)),'date_pickup_dropoff_filters':'passed','empty_population':'passed','semantic_fixture_bypasses_silver':True,'dax_or_api_verified':False}
    (ROOT/'docs/evidence/pipeline/metric-oracle.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    main()
