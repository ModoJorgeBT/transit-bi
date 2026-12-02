"""T-035..T-045: bounded Silver classification and a durable publication gate."""

import json
from pathlib import Path
import uuid

import pyarrow.parquet as pq

from data_quality.pipeline import evaluate
from data_quality.reconciliation import reconcile
from ingestion.bronze_loader import rows_from_batch
from transformation.warehouse.dimensions import populate
from transformation.warehouse.publication import publish

SILVER_COLUMNS = ["file_id","source_row","vendor_id","pickup_at","dropoff_at","passenger_count","distance_miles","rate_code","store_and_fwd_flag","pickup_zone_id","dropoff_zone_id","payment_type","fare_amount","extra","mta_tax","tip_amount","tolls_amount","improvement_surcharge","total_amount","congestion_surcharge","airport_fee","duration_seconds","dq_reason","is_eligible","has_negative_amount","has_missing_total","has_passenger_issue","has_zero_distance","has_quality_issue","is_amount_eligible","is_distance_eligible","is_duration_eligible","is_amount_distance_eligible","is_tip_eligible"]


def read_catalogs(directory):
    return {field:{e["code"]:e for e in json.loads((Path(directory)/f"{field}.json").read_text(encoding="utf-8"))["entries"]} for field in ("VendorID","RatecodeID","payment_type","store_and_fwd_flag")}


def transform(connection, path, source_id, file_id, zones, catalogs, *, catalog_version, transformation_version="canonical-v1", quality_version="quality-v1", commit="local", batch_rows=10000, inject_failure=False, job_context=None):
    if not 1<=batch_rows<=50000:
        raise ValueError("Invalid batch size")
    cursor = connection.cursor()
    source_period=cursor.execute('SELECT period FROM ops.SourceFile WHERE source_file_id=?',source_id).fetchone()
    if source_period is None:
        raise ValueError('source_not_registered')
    period=source_period[0].isoformat()[:7]
    existing = cursor.execute("SELECT r.run_id,p.snapshot_id FROM ops.IngestionRun r JOIN ops.Publication p ON p.run_id=r.run_id WHERE r.source_file_id=? AND r.transformation_version=? AND r.quality_version=? AND r.state='succeeded'",source_id,transformation_version,quality_version).fetchone()
    if existing:
        connection.commit()
        return {"run_id":str(uuid.UUID(str(existing[0]))),"snapshot_id":str(uuid.UUID(str(existing[1]))),"reused":True}
    run_id = str(uuid.uuid4())
    cursor.execute("UPDATE ops.IngestionRun SET state='failed',finished_at_utc=SYSUTCDATETIME() WHERE source_file_id=? AND transformation_version=? AND quality_version=? AND state='running'",source_id,transformation_version,quality_version)
    cursor.execute("INSERT ops.IngestionRun(run_id,source_file_id,transformation_version,quality_version,code_commit,state,job_id) VALUES(?,?,?,?,?,'running',?)",run_id,source_id,transformation_version,quality_version,commit,job_context[0] if job_context else None)
    connection.commit()
    count, accepted, observed, maximum, unavailable = 0,0,0,0,0
    names = ",".join("["+x+"]" for x in SILVER_COLUMNS)
    assignments = ",".join(f"t.[{x}]=s.[{x}]" for x in SILVER_COLUMNS if x not in {"file_id","source_row"})
    try:
        populate(connection,[],zones,catalogs)
        cursor.execute("""INSERT ops.DuplicateContent(source_file_id,record_hash,occurrences)
            SELECT ?,record_hash,COUNT_BIG(*) FROM bronze.YellowTripRaw b WHERE source_file_id=?
            AND NOT EXISTS(SELECT 1 FROM ops.DuplicateContent d WHERE d.source_file_id=b.source_file_id AND d.record_hash=b.record_hash)
            GROUP BY record_hash HAVING COUNT_BIG(*)>1""",source_id,source_id)
        connection.commit()
        with pq.ParquetFile(path) as parquet:
            for batch in parquet.iter_batches(batch_size=batch_rows):
                maximum = max(maximum,batch.num_rows)
                end = count+batch.num_rows
                duplicates = {r[0] for r in cursor.execute("""SELECT b.source_row_number FROM bronze.YellowTripRaw b
                    JOIN ops.DuplicateContent d ON d.source_file_id=? AND d.record_hash=b.record_hash
                    WHERE b.source_file_id=? AND b.source_row_number>? AND b.source_row_number<=?""",source_id,source_id,count,end)}
                stage, issues, rows = [], [], []
                for number,source in enumerate(rows_from_batch(batch),count+1):
                    row,causes = evaluate(source,zones,catalogs,duplicate=number in duplicates,period=period)
                    row.update({"file_id":file_id,"source_row":number})
                    rows.append(row)
                    stage.append(tuple(row.get(c) for c in SILVER_COLUMNS)+(run_id,))
                    accepted += int(row["is_eligible"])
                    observed += int(row["has_quality_issue"])
                    unavailable += int(not row['amount_check_available'])
                    issues += [(run_id,number,c["rule_id"],quality_version,c["field_name"],c["severity"],c["reason"],c["action"]) for c in causes]
                populate(connection,rows,{},catalogs)
                writer = connection.cursor()
                writer.fast_executemany = True
                writer.executemany(f"INSERT ops.SilverStage({names},run_id) VALUES({','.join('?' for _ in range(len(SILVER_COLUMNS)+1))})",stage)
                cursor.execute(f"UPDATE t SET {assignments} FROM silver.yellow_trip t JOIN ops.SilverStage s ON s.file_id=t.file_id AND s.source_row=t.source_row WHERE s.run_id=?",run_id)
                cursor.execute(f"INSERT silver.yellow_trip({names}) SELECT {','.join('s.['+x+']' for x in SILVER_COLUMNS)} FROM ops.SilverStage s WHERE s.run_id=? AND NOT EXISTS(SELECT 1 FROM silver.yellow_trip t WHERE t.file_id=s.file_id AND t.source_row=s.source_row)",run_id)
                if issues:
                    writer.executemany("INSERT silver.QualityIssue(run_id,source_row_number,rule_id,rule_version,field_name,severity,reason,action) VALUES(?,?,?,?,?,?,?,?)",issues)
                cursor.execute("DELETE ops.SilverStage WHERE run_id=?",run_id)
                connection.commit()
                count = end
        silver = cursor.execute("SELECT COUNT_BIG(*) FROM silver.yellow_trip WHERE file_id=?",file_id).fetchone()[0]
        expected = cursor.execute("SELECT expected_rows FROM ops.SourceFile WHERE source_file_id=?",source_id).fetchone()[0]
        gate = reconcile(expected,accepted,count-accepted,silver,accepted)
        diagnostic = {"received":count,"accepted":accepted,"rejected":count-accepted,"observed":observed,"maximum_batch_rows":maximum,'amount_checks_unavailable':unavailable,**gate}
        cursor.execute("INSERT ops.QualityDiagnostic(run_id,error_code,diagnostic_json) VALUES(?,?,?)",run_id,gate["error_code"],json.dumps(diagnostic))
        cursor.execute("UPDATE ops.IngestionRun SET received_rows=?,silver_rows=?,accepted_rows=?,rejected_rows=?,observed_rows=? WHERE run_id=?",count,silver,accepted,count-accepted,observed,run_id)
        cursor.execute("INSERT audit.etl_run(file_id,layer,processed_rows,eligible_rows) VALUES(?,'SILVER',?,?)",file_id,count,accepted)
        connection.commit()
        if not gate["passed"]:
            raise ValueError(gate["error_code"])
        snapshot = publish(connection,run_id,file_id,catalog_version,inject_failure=inject_failure,job_context=job_context)
        return {"run_id":run_id,"snapshot_id":snapshot,"reused":False,**diagnostic}
    except Exception:
        connection.rollback()
        cursor.execute("UPDATE ops.IngestionRun SET state='failed',finished_at_utc=SYSUTCDATETIME() WHERE run_id=? AND state='running'",run_id)
        connection.commit()
        raise
