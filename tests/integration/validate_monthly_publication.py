"""Run the real registered worker pipeline and verify the monthly publication."""

from contextlib import closing
from datetime import datetime,timezone
import importlib
import json
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'src'))
load_settings=importlib.import_module('api.settings').load_settings
jobs=importlib.import_module('monitoring.jobs')


def main():
    settings=load_settings(ROOT/'.env')
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        before=tuple(cursor.execute('SELECT COUNT_BIG(*),SUM(total_amount) FROM gold.fact_trip').fetchone())
        job_id=jobs.enqueue(connection,'ingestion',{'source_mode':'official'},'monthly-yellow-2024-01-canonical-v1-quality-v1')
    previous=None
    for _ in range(2400):
        with closing(settings.connect()) as connection:
            row=connection.cursor().execute('SELECT state,error_code,attempts FROM ops.Job WHERE job_id=?',job_id).fetchone()
        if row[0]!=previous:
            print(json.dumps({'job_id':job_id,'state':row[0],'attempts':row[2],'error_code':row[1]}),flush=True)
            previous=row[0]
        if row[0]=='failed':
            raise RuntimeError('Monthly worker failed: '+str(row[1]))
        if row[0]=='succeeded':
            break
        time.sleep(1)
    else:
        raise RuntimeError('Monthly job did not finish within observation window')
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        result=cursor.execute("SELECT p.snapshot_id,r.run_id,r.received_rows,r.accepted_rows,r.rejected_rows,r.observed_rows,r.code_commit FROM ops.Publication p JOIN ops.IngestionRun r ON r.run_id=p.run_id WHERE r.job_id=? AND p.is_active=1",job_id).fetchone()
        assert result and result[2]==2964624 and result[3]==2963720 and result[4]==904
        quality=cursor.execute('SELECT COUNT_BIG(*),COUNT_BIG(CASE WHEN has_quality_issue=1 THEN 1 END) FROM gold.FactQualityRow WHERE snapshot_id=?',result[0]).fetchone()
        assert quality[0]==result[2] and quality[1]==result[5]
        trips=cursor.execute('SELECT COUNT_BIG(*) FROM gold.FactTripSnapshot WHERE snapshot_id=?',result[0]).fetchone()[0]
        assert trips==result[3]
        after=tuple(cursor.execute('SELECT COUNT_BIG(*),SUM(total_amount) FROM gold.fact_trip').fetchone())
        assert before==after
        assert cursor.execute("SELECT COUNT(*) FROM ops.Publication WHERE service='yellow' AND period='20240101' AND is_active=1").fetchone()[0]==1
        assert cursor.execute('SELECT COUNT_BIG(*) FROM silver.QualityIssue WHERE run_id=?',result[1]).fetchone()[0]>=result[5]
        attempts=cursor.execute('SELECT attempts FROM ops.Job WHERE job_id=?',job_id).fetchone()[0]
        report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'command':'python tests/integration/validate_monthly_publication.py','job_id':job_id,'snapshot_id':str(result[0]),'run_id':str(result[1]),'received':result[2],'accepted':result[3],'rejected':result[4],'observed':result[5],'code_commit':result[6],'quality_rows':quality[0],'trip_snapshot_rows':trips,'before_gold':list(map(str,before)),'after_gold':list(map(str,after)),'active_snapshots':1,'worker_dispatch_real':True,'job_attempts':attempts,'lease_recovery_exercised':attempts>1}
    (ROOT/'docs/evidence/pipeline/monthly-publication.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
