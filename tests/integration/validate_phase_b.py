"""T-011..T-022 SQL Server checks. Synthetic DML only in fixed isolated DB, rollback.

Run explicitly with .venv Python; no real rows or credentials in output.
"""

from datetime import datetime, timezone
import hashlib
import importlib
import json
from pathlib import Path
import subprocess
import sys
import uuid

import pyodbc

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
migrate = importlib.import_module("migrate")
attach_roles = importlib.import_module("prepare_phase_b").attach_roles
connect_database = importlib.import_module("sql_support").connect_database

DATABASE = "TransitBI_phase_b_test"


def main():
    output = ROOT / "docs/evidence/phase-b"
    output.mkdir(parents=True, exist_ok=True)
    checks = []
    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        assert condition, name
    rendered = migrate.render()
    for command in ("migrate", "validate", "info"):
        code, log = migrate.flyway(command, DATABASE)
        check(f"flyway_{command}", code == 0)
        (output / f"isolated-{command}.txt").write_text(log, encoding="utf-8")
    altered = ROOT / ".cache/flyway/checksum-control"
    migrate.render(output=altered)
    path = altered / "V001__schemas.sql"
    path.write_text(path.read_text(encoding="utf-8") + "\n-- intentional checksum control\n", encoding="utf-8")
    code, log = migrate.flyway("validate", DATABASE, location=altered)
    check("altered_checksum_rejected", code != 0 and "checksum mismatch" in log.lower())
    # Restore generated copy; never repair the SQL history.
    migrate.render(output=altered)
    code, _ = migrate.flyway("validate", DATABASE)
    check("original_checksum_valid_after_control", code == 0)
    attach_roles(DATABASE)
    with connect_database(DATABASE, bootstrap=True) as connection:
        cursor = connection.cursor()
        check("all_versioned_migrations", cursor.execute("SELECT COUNT(*) FROM flyway_history.flyway_schema_history WHERE type='SQL' AND success=1 AND checksum IS NOT NULL").fetchone()[0] == len(rendered))
        connection.autocommit = False
        cursor.execute("SET XACT_ABORT OFF")
        decimal_columns = list(cursor.execute("SELECT name,precision,scale,is_nullable FROM sys.columns WHERE object_id=OBJECT_ID('silver.yellow_trip') AND system_type_id=TYPE_ID('decimal')"))
        check("silver_decimal_contract", len(decimal_columns) == 10 and all(tuple(row)[1:] == (19, 4, True) for row in decimal_columns))
        check("silver_local_timestamps_nullable", cursor.execute("SELECT COUNT(*) FROM sys.columns WHERE object_id=OBJECT_ID('silver.yellow_trip') AND name IN ('pickup_at','dropoff_at') AND system_type_id=TYPE_ID('datetime2') AND scale=6 AND is_nullable=1").fetchone()[0] == 2)
        def reject(name, sql, *params):
            try:
                cursor.execute(sql, *params)
            except pyodbc.IntegrityError:
                check(name, True)
            else:
                check(name, False)
        file_uuid = str(uuid.uuid4())
        digest = uuid.uuid4().hex + uuid.uuid4().hex
        source_sql = """INSERT ops.SourceFile(source_file_id,source_type,service,period,file_name,source_mode,provenance,bytes,sha256,acquired_at_utc,physical_schema,expected_rows,contract_version)
            VALUES(?,'yellow_trips','yellow','20240101','synthetic.parquet','local','local_unverified',100,?,SYSUTCDATETIME(),'[]',2,'yellow-2024-v1')"""
        cursor.execute(source_sql, file_uuid, digest)
        reject("source_hash_unique", source_sql, str(uuid.uuid4()), digest)
        reject("different_hash_requires_source_version", source_sql, str(uuid.uuid4()), uuid.uuid4().hex * 2)
        job = str(uuid.uuid4())
        cursor.execute("INSERT ops.Job(job_id,job_type,parameters,parameters_hash,idempotency_key) VALUES(?,'ingestion','{}',?,'synthetic-key')", job, "0" * 64)
        reject("idempotency_key_unique", "INSERT ops.Job(job_type,parameters,parameters_hash,idempotency_key) VALUES('ingestion','{}',?,'synthetic-key')", "1" * 64)
        reject("running_requires_lease", "UPDATE ops.Job SET state='running' WHERE job_id=?", job)
        run1, run2 = str(uuid.uuid4()), str(uuid.uuid4())
        run_sql = "INSERT ops.IngestionRun(run_id,source_file_id,transformation_version,quality_version,code_commit,state,finished_at_utc) VALUES(?,? ,?,'quality-v1','synthetic','succeeded',SYSUTCDATETIME())"
        cursor.execute(run_sql, run1, file_uuid, "v1")
        reject("completed_file_versions_unique", run_sql, str(uuid.uuid4()), file_uuid, "v1")
        cursor.execute(run_sql, run2, file_uuid, "v2")
        snapshot1, snapshot2 = str(uuid.uuid4()), str(uuid.uuid4())
        pub_sql = "INSERT ops.Publication(snapshot_id,run_id,service,period,catalog_version,is_active) VALUES(?,?,'yellow','20240101','synthetic',1)"
        cursor.execute(pub_sql, snapshot1, run1)
        reject("one_active_publication", pub_sql, snapshot2, run2)
        cursor.execute("INSERT bronze.YellowTripRaw(source_file_id,source_row_number,record_hash) VALUES(?,1,HASHBYTES('SHA2_256','synthetic'))", file_uuid)
        reject("bronze_uuid_row_unique", "INSERT bronze.YellowTripRaw(source_file_id,source_row_number,record_hash) VALUES(?,1,HASHBYTES('SHA2_256','synthetic'))", file_uuid)
        reject("bronze_row_requires_source", "INSERT bronze.YellowTripRaw(source_file_id,source_row_number,record_hash) VALUES(?,1,HASHBYTES('SHA2_256','synthetic'))", str(uuid.uuid4()))
        cursor.execute("INSERT bronze.ZoneRaw(catalog_version,source_file_id,LocationID,Borough,Zone,service_zone) VALUES('synthetic',?,1,N'Test',N'Test',N'Test')", file_uuid)
        reject("catalog_version_zone_unique", "INSERT bronze.ZoneRaw(catalog_version,source_file_id,LocationID,Borough,Zone,service_zone) VALUES('synthetic',?,1,N'Test',N'Test',N'Test')", file_uuid)
        issue_sql = "INSERT silver.QualityIssue(run_id,source_row_number,rule_id,rule_version,severity,reason,action) VALUES(?,1,?,'v1','REJECT',N'synthetic','exclude_gold')"
        cursor.execute(issue_sql, run1, "DQ-001")
        cursor.execute(issue_sql, run1, "DQ-002")
        reject("same_issue_not_duplicated", issue_sql, run1, "DQ-001")
        check("multiple_causes_preserved", cursor.execute("SELECT COUNT(*) FROM silver.QualityIssue WHERE run_id=?", run1).fetchone()[0] == 2)
        # Real legacy pipeline on two synthetic rows, including Jan->Feb and a rejection.
        cursor.execute("INSERT bronze.taxi_zone_raw(LocationID,Borough,Zone,service_zone) VALUES(1,N'Test',N'Test',N'Test')")
        cursor.execute("INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows,loaded_rows) VALUES('synthetic',?,'20240101',2,2)", uuid.uuid4().hex * 2)
        fid = cursor.execute("SELECT CONVERT(BIGINT,@@IDENTITY)").fetchone()[0]
        cursor.execute("INSERT bronze.yellow_trip_raw(file_id,source_row,tpep_pickup_datetime,tpep_dropoff_datetime,trip_distance,passenger_count,VendorID,payment_type,RatecodeID) VALUES(?,1,'20240131 23:59:00','20240201 00:01:00',1,1,6,0,99),(?,2,NULL,NULL,NULL,NULL,NULL,NULL,NULL)", fid, fid)
        cursor.execute("EXEC silver.usp_build @file_id=?", fid)
        while cursor.nextset():
            pass
        cursor.execute("SET DATEFIRST 7; EXEC gold.usp_build @file_id=?", fid)
        while cursor.nextset():
            pass
        check("time_dimension_24_hours", cursor.execute("SELECT COUNT(*) FROM gold.dim_time WHERE time_key BETWEEN 0 AND 23").fetchone()[0] == 24)
        check("calendar_continuous_includes_february", tuple(cursor.execute("SELECT COUNT(*),MIN(date_key),MAX(date_key) FROM gold.dim_date").fetchone()) == (32, 20240101, 20240201))
        check("iso_weekday_independent_datefirst", cursor.execute("SELECT iso_weekday FROM gold.dim_date WHERE date_key=20240101").fetchone()[0] == 1)
        cursor.execute("SET LANGUAGE Spanish; SET DATEFIRST 1; EXEC gold.usp_build @file_id=?", fid)
        while cursor.nextset():
            pass
        check("calendar_language_and_replay_stable", cursor.execute("SELECT COUNT(*) FROM gold.fact_trip WHERE file_id=?", fid).fetchone()[0] == 1 and cursor.execute("SELECT iso_weekday FROM gold.dim_date WHERE date_key=20240101").fetchone()[0] == 1)
        check("unknown_zone_and_code_keys_preserved", tuple(cursor.execute("SELECT pickup_zone_key,dropoff_zone_key,vendor_key,payment_key,rate_key FROM gold.fact_trip WHERE file_id=?", fid).fetchone()) == (-1, -1, 6, 0, 99))
        cursor.execute("INSERT gold.FactQualityRow(snapshot_id,file_id,source_row,pickup_zone_key,is_eligible,has_quality_issue) VALUES(?,?,2,-1,0,1)", snapshot1, fid)
        check("quality_rejection_without_fake_date", tuple(cursor.execute("SELECT pickup_date_key,pickup_time_key,pickup_zone_key FROM gold.FactQualityRow WHERE snapshot_id=?", snapshot1).fetchone()) == (None, None, -1))
        columns = [r[0] for r in cursor.execute("SELECT name FROM sys.columns WHERE object_id=OBJECT_ID('gold.fact_trip') ORDER BY column_id")]
        names = ",".join(f"[{x}]" for x in columns)
        cursor.execute(f"INSERT gold.FactTripSnapshot(snapshot_id,{names}) SELECT ?,{names} FROM gold.fact_trip WHERE file_id=?", snapshot1, fid)
        reject("snapshot_trip_grain_unique", f"INSERT gold.FactTripSnapshot(snapshot_id,{names}) SELECT ?,{names} FROM gold.fact_trip WHERE file_id=?", snapshot1, fid)
        reject("snapshot_dimension_fk_enforced", "UPDATE gold.FactTripSnapshot SET pickup_zone_key=999999 WHERE snapshot_id=?", snapshot1)
        analysis = str(uuid.uuid4())
        analysis_sql = "INSERT ops.AnalysisRun(analysis_id,snapshot_id,rules_version,config_hash,config_json,state) VALUES(?,?,'v1',?,'{}','running')"
        cursor.execute(analysis_sql, analysis, snapshot1, "a" * 64)
        reject("analysis_identity_unique", analysis_sql, str(uuid.uuid4()), snapshot1, "a" * 64)
        cursor.execute("INSERT gold.FactAnomalyEvaluation(analysis_id,rule_id,bucket_start_local,pickup_zone_key,state,support_count,reference_count,reference_bucket_dates,reference_values,eligible_population,evidence_json,decision_reason,rules_version,metric,unit,reference_support,thresholds_json) VALUES(?,'AN-demand','20240101 08:00:00',-1,'anomalous',100,8,'[]','[]','{}','{}',N'synthetic','v1','trip_records','records',800,'{}')", analysis)
        alert = str(uuid.uuid4())
        alert_sql = "INSERT ops.Alert(alert_id,analysis_id,rule_id,bucket_start_local,pickup_zone_key,severity) VALUES(?,?,'AN-demand','20240101 08:00:00',-1,'high')"
        cursor.execute(alert_sql, alert, analysis)
        evidence = cursor.execute("SELECT attention_level,analysis_mode,metric,unit,reference_support,DATEDIFF(SECOND,bucket_start_local,bucket_end_local) FROM ops.v_alert_evidence WHERE alert_id=?", alert).fetchone()
        check("alert_contract_deterministic_fields", tuple(evidence) == ('N1','retrospective','trip_records','records',800,3600))
        reject("equivalent_alert_unique", alert_sql, str(uuid.uuid4()), analysis)
        explanation_sql = "INSERT ops.AlertExplanation(alert_id,provider,model,prompt_version,prompt_hash,package_hash,state,explanation_json) VALUES(?,'synthetic','synthetic','v1',?,?,'succeeded','{}')"
        cursor.execute(explanation_sql, alert, "b" * 64, "c" * 64)
        check("explanation_status_separate_from_evidence", cursor.execute("SELECT explanation_state FROM ops.v_alert_evidence WHERE alert_id=?", alert).fetchone()[0] == 'succeeded')
        reject("successful_explanation_reused", explanation_sql, alert, "b" * 64, "c" * 64)
        check("explanation_does_not_change_evidence", cursor.execute("SELECT COUNT(*) FROM gold.FactAnomalyEvaluation WHERE analysis_id=?", analysis).fetchone()[0] == 1)
        connection.rollback()
    # Impersonation tests use actual SQL permissions, no DML needed on live objects.
    with connect_database(DATABASE, bootstrap=True) as connection:
        cursor = connection.cursor()
        for user in ("transit_worker", "transit_api", "transit_powerbi"):
            cursor.execute(f"EXECUTE AS USER='{user}'")
            try:
                check(f"{user}_not_db_owner", cursor.execute("SELECT IS_ROLEMEMBER('db_owner')").fetchone()[0] == 0)
                check(f"{user}_cannot_create_tables", cursor.execute("SELECT HAS_PERMS_BY_NAME(DB_NAME(),'DATABASE','CREATE TABLE')").fetchone()[0] == 0)
                if user == "transit_worker":
                    check("worker_cannot_delete_bronze", cursor.execute("SELECT HAS_PERMS_BY_NAME('bronze.yellow_trip_raw','OBJECT','DELETE')").fetchone()[0] == 0)
                    check("worker_cannot_modify_evidence", cursor.execute("SELECT HAS_PERMS_BY_NAME('gold.FactAnomalyEvaluation','OBJECT','UPDATE')").fetchone()[0] == 0)
                else:
                    check(f"{user}_cannot_write_gold", cursor.execute("SELECT HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','INSERT')").fetchone()[0] == 0)
                    check(f"{user}_cannot_read_raw", cursor.execute("SELECT HAS_PERMS_BY_NAME('bronze.yellow_trip_raw','OBJECT','SELECT')").fetchone()[0] == 0)
                    check(f"{user}_can_read_view", cursor.execute("SELECT HAS_PERMS_BY_NAME('gold.v_daily_kpi','OBJECT','SELECT')").fetchone()[0] == 1)
                    cursor.execute("SELECT TOP(1) * FROM gold.v_daily_kpi").fetchall()
                    for statement, suffix in (("SELECT TOP(1) * FROM bronze.yellow_trip_raw", "raw_read_denied"), ("INSERT gold.fact_trip DEFAULT VALUES", "write_denied")):
                        try:
                            cursor.execute(statement)
                        except pyodbc.Error as error:
                            check(f"{user}_{suffix}", "(229)" in str(error))
                        else:
                            check(f"{user}_{suffix}", False)
            finally:
                cursor.execute("REVERT")
    report = {"result": "passed", "tasks": [f"T-{i:03d}" for i in range(11,23)],
              "verified_at_utc": datetime.now(timezone.utc).isoformat(), "database": DATABASE,
              "engine": "SQL Server 2022 real; Docker", "python": sys.version,
              "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
              "command": ".venv/Scripts/python.exe tests/integration/validate_phase_b.py",
              "checks": checks, "check_count": len(checks), "rendered_migrations": rendered,
              "artifact_sha256": [{"path": p.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in [Path(__file__).resolve(), *sorted((ROOT / 'sql/migrations').glob('*.sql'))]],
              "synthetic_rows_rolled_back": True, "real_warehouse_modified_by_test": False,
              "limits": ["API/worker startup belongs to T-025/T-029", "No historical snapshot publication performed; T-044", "Loader UUID/record_hash adoption belongs to T-032/T-033"]}
    (output / "integration.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "passed", "checks": len(checks), "database": DATABASE}))


if __name__ == "__main__":
    main()
