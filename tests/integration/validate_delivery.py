"""T-077..083: current-month reconciliation and read-only benchmark; no provider calls."""

from contextlib import closing
from datetime import datetime,timezone
import importlib
import json
import os
from pathlib import Path
import platform
import shutil
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'infra/docker')]
load=importlib.import_module('api.settings').load_settings
Stage=importlib.import_module('monitoring.observability').Stage


def main():
    settings=load(ROOT/'.env',identity='WORKER')
    checks=[]
    def check(name,value):
        checks.append({'name':name,'passed':bool(value)})
        assert value,name
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        publication=cursor.execute("SELECT p.snapshot_id,p.run_id,p.period,r.received_rows,r.accepted_rows,r.rejected_rows,r.observed_rows FROM ops.Publication p JOIN ops.IngestionRun r ON r.run_id=p.run_id WHERE p.is_active=1 AND p.service='yellow' AND p.period='20240101'").fetchone()
        snapshot=str(publication[0])
        counts={table:cursor.execute('SELECT COUNT_BIG(*) FROM '+table).fetchone()[0] for table in ('bronze.yellow_trip_raw','silver.yellow_trip','gold.fact_trip')}
        check('bronze_silver_conserved',counts['bronze.yellow_trip_raw']==counts['silver.yellow_trip']==2964624)
        check('gold_matches_accepted',counts['gold.fact_trip']==publication[4]==2963720)
        check('reconciliation_current_worker_identity',publication[3]==publication[4]+publication[5] and publication[5]==904)
        check('snapshot_trip_count',cursor.execute('SELECT COUNT_BIG(*) FROM gold.FactTripSnapshot WHERE snapshot_id=?',snapshot).fetchone()[0]==2963720)
        check('snapshot_quality_count',cursor.execute('SELECT COUNT_BIG(*) FROM gold.FactQualityRow WHERE snapshot_id=?',snapshot).fetchone()[0]==2964624)
        signed=str(cursor.execute('SELECT SUM(total_amount) FROM gold.fact_trip').fetchone()[0])
        check('signed_total_preserved',signed=='79411248.8500')
        check('all_fks_enabled_trusted',cursor.execute('SELECT COUNT(*) FROM sys.foreign_keys WHERE is_disabled=1 OR is_not_trusted=1').fetchone()[0]==0)
        check('one_active_publication',cursor.execute("SELECT COUNT(*) FROM ops.Publication WHERE is_active=1 AND service='yellow' AND period='20240101'").fetchone()[0]==1)
        analysis=cursor.execute("SELECT TOP(1) analysis_id,summary_json,started_at_utc,finished_at_utc FROM ops.AnalysisRun WHERE snapshot_id=? AND state='succeeded' ORDER BY finished_at_utc DESC",snapshot).fetchone()
        summary=json.loads(analysis[1])
        check('all_evaluations_reconcile',summary['total_buckets']==summary['normal']+summary['anomalous']+summary['not_evaluable'])
        check('alerts_equal_anomalies',cursor.execute('SELECT COUNT_BIG(*) FROM ops.Alert WHERE analysis_id=?',analysis[0]).fetchone()[0]==summary['anomalous'])
        successes=cursor.execute("SELECT COUNT(*) FROM ops.AlertExplanation WHERE provider='azure_openai_responses' AND state='succeeded'").fetchone()[0]
        check('existing_real_explanations_retained',successes>=5)
        queued=cursor.execute("SELECT COUNT(*) FROM ops.Job WHERE job_type='explanation' AND state IN ('queued','running','retry_wait')").fetchone()[0]
        check('no_pending_paid_jobs_before_runtime_update',queued==0)
        started=time.monotonic()
        cpu=time.process_time()
        with Stage('benchmark_month_reference') as stage:
            grouped=cursor.execute("""SELECT CONVERT(DATE,pickup_at),DATEPART(HOUR,pickup_at),pickup_zone_key,COUNT_BIG(*),
             SUM(CASE WHEN total_amount>=0 THEN total_amount ELSE 0 END),COUNT_BIG(CASE WHEN total_amount>=0 THEN 1 END),
             SUM(CONVERT(DECIMAL(38,0),duration_seconds)),COUNT_BIG(*)
             FROM gold.FactTripSnapshot WHERE snapshot_id=? GROUP BY CONVERT(DATE,pickup_at),DATEPART(HOUR,pickup_at),pickup_zone_key""",snapshot).fetchall()
            aggregates={(r[0],r[1],r[2]):{'trips':r[3],'amount_sum':r[4],'amount_count':r[5],'duration_sum_seconds':r[6],'duration_count':r[7]} for r in grouped}
            config=importlib.import_module('monitoring.anomalies.config').load(ROOT/'infra/docker/config/anomaly-v1.json')
            reference=importlib.import_module('monitoring.anomalies.reference')
            states={'normal':0,'anomalous':0,'not_evaluable':0}
            for item in reference.evaluate_month(aggregates,2024,1,config,published=True):
                states[item['state']]+=1
            stage.rows=sum(states.values())
        check('full_month_reference_reproduces_persisted_flags',all(states[key]==summary[key] for key in states))
        benchmark={'rows':2963720,'buckets':sum(states.values()),'elapsed_seconds':time.monotonic()-started,'cpu_seconds':time.process_time()-cpu,'rss_peak_sampled_bytes':stage.peak,'scope':'complete month aggregate extraction and deterministic reference evaluation; read-only; original persisted analysis timed separately','persisted_analysis_seconds':(analysis[3]-analysis[2]).total_seconds()}
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'command':'python tests/integration/validate_delivery.py','identity':'transit_worker','snapshot_id':snapshot,'analysis_id':str(analysis[0]),'counts':counts,'signed_total_usd':signed,'summary':summary,'real_explanations':successes,'new_provider_calls':0,'checks':checks,'check_count':len(checks),'benchmark':benchmark,'machine':{'os':platform.platform(),'python':platform.python_version(),'logical_cpu_count':os.cpu_count(),'disk_free_bytes':shutil.disk_usage(ROOT).free},'originals_modified':False}
    out=ROOT/'docs/evidence/final'
    out.mkdir(exist_ok=True)
    (out/'delivery.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','checks':len(checks),'new_provider_calls':0,'benchmark_seconds':benchmark['elapsed_seconds']}))


if __name__=='__main__':
    main()
