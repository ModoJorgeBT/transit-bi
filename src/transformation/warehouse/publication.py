"""T-041/T-043..045: SQL performs the final gate and publication atomically."""

import json
import uuid


def publish(connection, run_id, file_id, catalog_version, *, inject_failure=False, job_context=None):
    cursor = connection.cursor()
    try:
        job_id,owner = job_context or (None,None)
        cursor.execute("EXEC ops.usp_publish @run_id=?,@file_id=?,@catalog_version=?,@inject_failure=?,@job_id=?,@lease_owner=?",run_id,file_id,catalog_version,inject_failure,job_id,owner)
        while cursor.nextset():
            pass
        connection.commit()
    except Exception as error:
        connection.rollback()
        code = "quality_gate_failed" if "quality_gate_failed" in str(error) else "publication_failed"
        counts=cursor.execute("SELECT COUNT_BIG(*),COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END),COUNT_BIG(CASE WHEN has_quality_issue=1 THEN 1 END) FROM silver.yellow_trip WHERE file_id=?",file_id).fetchone()
        previous=cursor.execute("SELECT diagnostic_json FROM ops.QualityDiagnostic WHERE run_id=?",run_id).fetchone()
        diagnostic=json.loads(previous[0]) if previous else {}
        diagnostic.update({'error_code':code,'received':counts[0],'accepted':counts[1],'rejected':counts[0]-counts[1],'observed':counts[2]})
        cursor.execute("UPDATE ops.IngestionRun SET state='failed',finished_at_utc=SYSUTCDATETIME() WHERE run_id=? AND state='running'",run_id)
        cursor.execute("UPDATE ops.QualityDiagnostic SET error_code=?,diagnostic_json=? WHERE run_id=?",code,json.dumps(diagnostic),run_id)
        connection.commit()
        raise
    return str(uuid.UUID(str(cursor.execute("SELECT snapshot_id FROM ops.Publication WHERE run_id=?",run_id).fetchone()[0])))
