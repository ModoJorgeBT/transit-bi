"""Fault-injection tests for views/auditing, isolated from the project database."""

from datetime import datetime, timedelta, timezone
import importlib.util
import json
from pathlib import Path
import sys
from uuid import uuid4

from dotenv import dotenv_values
import pyodbc

pyodbc.pooling = False
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
sys.path.insert(0, str(ROOT / "src"))
connect_database = importlib.import_module("sql_support").connect_database
execute_batches = importlib.import_module("sql_support").execute_batches
grant_silver_access = importlib.import_module("sql_support").grant_silver_access
grant_gold_access = importlib.import_module("initialize_gold").grant_gold_access
grant_view_access = importlib.import_module("initialize_views").grant_view_access
run_original_validation = importlib.import_module("data_quality.pipeline_audit").run_original_validation
collect_lineage_violations = importlib.import_module("data_quality.pipeline_audit").collect_lineage_violations
collect_view_checks = importlib.import_module("data_quality.view_checks").collect_view_checks


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def main():
    database = "TransitBI_ViewsTest_" + uuid4().hex
    master = connect_database("master", bootstrap=True)
    admin = app = None
    created = False
    result = None
    checks = []

    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    def sql_rejects(code):
        try:
            run_original_validation(app, database)
        except pyodbc.Error as exc:
            return str(code) in str(exc)
        return False

    try:
        if master.cursor().execute("SELECT DB_ID(?)", database).fetchone()[0] is not None:
            raise AssertionError("Generated test database already exists.")
        master.cursor().execute(f"CREATE DATABASE [{database}]")
        created = True
        admin = connect_database(database, bootstrap=True)
        for filename in ("00_database.sql", "01_bronze.sql", "02_silver.sql", "03_gold.sql", "04_views.sql"):
            execute_batches(admin, (ROOT / "sql" / filename).read_text(encoding="utf-8").replace("TransitBI", database))
        grant_silver_access(admin)
        grant_gold_access(admin)
        grant_view_access(admin)
        username = dotenv_values(ROOT / ".env")["SQL_USER"]
        for name in ("audit.ingestion_file", "audit.etl_run", "bronze.yellow_trip_raw"):
            admin.cursor().execute(f"GRANT SELECT ON OBJECT::{name} TO [{username}]")
        app = connect_database(database)
        check("empty_pipeline_rejected_by_50020", sql_rejects(50020))
        fixtures = module("views_silver_fixtures", ROOT / "tests/data_quality/validate_silver_rules.py")
        dw = module("views_fixture_dw", ROOT / "src/dw.py")
        cases = fixtures.fixtures()
        for number in range(2):
            source = dict(cases[0]["source"])
            source.update(
                tpep_pickup_datetime=datetime(2024, 1, 20, 12),
                tpep_dropoff_datetime=datetime(2024, 1, 20, 12, 10),
                total_amount=None,
            )
            cases.append({"name": f"all_null_group_{number}", "source": source, "reason": ""})
        for number in range(4):
            start = datetime(2024, 1, 21, 10 if number == 0 else 11)
            source = dict(cases[0]["source"])
            source.update(
                tpep_pickup_datetime=start, tpep_dropoff_datetime=start + timedelta(minutes=1 if number == 0 else 6)
            )
            cases.append({"name": f"weighted_{number}", "source": source, "reason": ""})
        source = dict(cases[0]["source"])
        source["PULocationID"] = 999999
        cases.append({"name": "unmatched_zone", "source": source, "reason": ""})
        cursor = admin.cursor()
        file_id = cursor.execute(
            "INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows,loaded_rows) OUTPUT inserted.file_id VALUES (?,?,?,?,?)",
            "views_synthetic.parquet",
            "b" * 64,
            datetime(2024, 1, 1).date(),
            len(cases),
            len(cases),
        ).fetchone()[0]
        columns = ",".join(f"[{column}]" for column in dw.COLUMNS)
        placeholders = ",".join("?" for _ in range(len(dw.COLUMNS) + 2))
        cursor.executemany(
            f"INSERT bronze.yellow_trip_raw(file_id,source_row,{columns}) VALUES ({placeholders})",
            [
                (file_id, number, *[case["source"][column] for column in dw.COLUMNS])
                for number, case in enumerate(cases, 1)
            ],
        )
        cursor.execute("INSERT audit.etl_run(file_id,layer,processed_rows) VALUES (?,'bronze',?)", file_id, len(cases))
        cursor.executemany(
            "INSERT bronze.taxi_zone_raw VALUES (?,?,?,?)",
            [(1, "Manhattan", "Alpha", "Yellow"), (2, "Queens", "Beta", "Boro")],
        )
        check("bronze_only_pipeline_rejected_by_50021", sql_rejects(50021))
        app.cursor().execute("EXEC silver.usp_build @file_id=?", file_id)
        check("silver_without_gold_rejected_by_50021", sql_rejects(50021))
        app.cursor().execute("EXEC gold.usp_build @file_id=?", file_id)
        check(
            "complete_pipeline_passes_original_05",
            run_original_validation(app, database)["automatic_sql_guards_passed"],
        )
        check("complete_pipeline_has_zero_lineage_violations", not any(collect_lineage_violations(app).values()))
        collect_view_checks(app)
        check("all_view_groups_match_fact_level_references", True)
        null_group = cursor.execute(
            "SELECT trip_records,records_with_amount,signed_total_amount_usd,avg_total_amount_usd FROM gold.v_daily_kpi WHERE calendar_date='20240120'"
        ).fetchone()
        check("all_null_totals_preserve_null_sum_and_average", tuple(null_group) == (2, 0, None, None))
        check(
            "weighted_duration_is_4_75_not_average_of_averages",
            cursor.execute(
                "SELECT avg_duration_minutes FROM gold.v_daily_kpi WHERE calendar_date='20240121'"
            ).fetchone()[0]
            == 4.75,
        )
        ids = [
            row[0]
            for row in cursor.execute(
                "SELECT TOP(2) source_row FROM gold.fact_trip WHERE file_id=? AND total_amount IS NOT NULL ORDER BY source_row",
                file_id,
            ).fetchall()
        ]
        original_totals = {
            key: cursor.execute(
                "SELECT total_amount FROM gold.fact_trip WHERE file_id=? AND source_row=?", file_id, key
            ).fetchone()[0]
            for key in ids
        }
        cursor.execute(
            "UPDATE gold.fact_trip SET total_amount=total_amount+1 WHERE file_id=? AND source_row=?", file_id, ids[0]
        )
        check("one_dollar_mismatch_rejected_by_50022", sql_rejects(50022))
        cursor.execute(
            "UPDATE gold.fact_trip SET total_amount=? WHERE file_id=? AND source_row=?",
            original_totals[ids[0]],
            file_id,
            ids[0],
        )
        cursor.execute(
            "UPDATE gold.fact_trip SET total_amount=total_amount+1 WHERE file_id=? AND source_row=?", file_id, ids[0]
        )
        cursor.execute(
            "UPDATE gold.fact_trip SET total_amount=total_amount-1 WHERE file_id=? AND source_row=?", file_id, ids[1]
        )
        check(
            "balanced_corruption_exposes_limit_of_aggregate_script",
            run_original_validation(app, database)["automatic_sql_guards_passed"],
        )
        check(
            "lineage_check_detects_two_balanced_corruptions",
            collect_lineage_violations(app)["gold_payload_mismatch_rows"] == 2,
        )
        for key, total in original_totals.items():
            cursor.execute(
                "UPDATE gold.fact_trip SET total_amount=? WHERE file_id=? AND source_row=?", total, file_id, key
            )
        original_distance = cursor.execute(
            "SELECT distance_miles FROM silver.yellow_trip WHERE file_id=? AND source_row=1", file_id
        ).fetchone()[0]
        cursor.execute(
            "UPDATE silver.yellow_trip SET distance_miles=distance_miles+1 WHERE file_id=? AND source_row=1", file_id
        )
        check(
            "non_monetary_corruption_exposes_limit_of_aggregate_script",
            run_original_validation(app, database)["automatic_sql_guards_passed"],
        )
        violations = collect_lineage_violations(app)
        check(
            "lineage_detects_silver_and_gold_distance_inconsistency",
            violations["silver_payload_mismatch_rows"] == 1 and violations["gold_payload_mismatch_rows"] == 1,
        )
        cursor.execute(
            "UPDATE silver.yellow_trip SET distance_miles=? WHERE file_id=? AND source_row=1",
            original_distance,
            file_id,
        )
        cursor.execute(
            "INSERT audit.etl_run(file_id,layer,processed_rows,eligible_rows) SELECT ?,'silver',COUNT_BIG(*),COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END) FROM silver.yellow_trip WHERE file_id=?",
            file_id,
            file_id,
        )
        check("stale_gold_audit_rejected_by_50021", sql_rejects(50021))
        app.cursor().execute("EXEC gold.usp_build @file_id=?", file_id)
        cursor.execute("DELETE gold.fact_trip WHERE file_id=? AND source_row=?", file_id, ids[0])
        check("missing_gold_record_rejected_by_50021", sql_rejects(50021))
        app.cursor().execute("EXEC gold.usp_build @file_id=?", file_id)

        # A completely rejected file still needs a successful zero-row Gold run.
        zero_id = cursor.execute(
            "INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows,loaded_rows) OUTPUT inserted.file_id VALUES (?,?,?,?,?)",
            "all_rejected_synthetic.parquet",
            "c" * 64,
            datetime(2024, 2, 1).date(),
            1,
            1,
        ).fetchone()[0]
        source = dict(cases[0]["source"])
        source.update(tpep_pickup_datetime=datetime(2024, 2, 1), tpep_dropoff_datetime=datetime(2024, 2, 1))
        cursor.execute(
            f"INSERT bronze.yellow_trip_raw(file_id,source_row,{columns}) VALUES ({placeholders})",
            zero_id,
            1,
            *[source[column] for column in dw.COLUMNS],
        )
        cursor.execute("INSERT audit.etl_run(file_id,layer,processed_rows) VALUES (?,'bronze',1)", zero_id)
        app.cursor().execute("EXEC silver.usp_build @file_id=?", zero_id)
        app.cursor().execute("EXEC gold.usp_build @file_id=?", zero_id)
        check(
            "completed_zero_eligible_file_reports_ok",
            cursor.execute("SELECT status FROM audit.v_reconciliation WHERE file_id=?", zero_id).fetchone()[0] == "OK",
        )
        check(
            "complete_pipeline_with_zero_file_passes_05",
            run_original_validation(app, database)["automatic_sql_guards_passed"],
        )
        cursor.execute("""CREATE OR ALTER VIEW gold.v_routes AS
            SELECT f.pickup_zone_key,p.zone_name pickup_zone,f.dropoff_zone_key,q.zone_name dropoff_zone,
            COUNT_BIG(*) trip_records,SUM(f.total_amount) signed_total_amount_usd
            FROM gold.fact_trip f JOIN gold.dim_zone p ON p.zone_key=f.pickup_zone_key
            JOIN gold.dim_zone q ON q.zone_key=f.dropoff_zone_key CROSS JOIN(VALUES(1),(2)) multiplier(n)
            GROUP BY f.pickup_zone_key,p.zone_name,f.dropoff_zone_key,q.zone_name""")
        doubled = False
        try:
            collect_view_checks(app)
        except AssertionError as exc:
            doubled = "gold.v_routes" in str(exc) and "count/sum" in str(exc)
        check("duplicating_join_detected_by_view_reference", doubled)
        execute_batches(admin, (ROOT / "sql/04_views.sql").read_text(encoding="utf-8").replace("TransitBI", database))
        cursor.execute("""CREATE OR ALTER VIEW gold.v_daily_kpi AS
            SELECT d.calendar_date,COUNT_BIG(*) trip_records,COUNT_BIG(f.total_amount) records_with_amount,
            SUM(f.total_amount) signed_total_amount_usd,AVG(f.total_amount) avg_total_amount_usd,
            (SELECT AVG(h.avg_duration_minutes) FROM gold.v_hourly_zone h WHERE h.calendar_date=d.calendar_date) avg_duration_minutes,
            AVG(f.distance_miles) avg_distance_miles,COUNT_BIG(CASE WHEN f.has_negative_amount=1 THEN 1 END) negative_records
            FROM gold.fact_trip f JOIN gold.dim_date d ON d.date_key=f.pickup_date_key GROUP BY d.calendar_date""")
        unweighted = False
        try:
            collect_view_checks(app)
        except AssertionError as exc:
            unweighted = "average differs" in str(exc)
        check("average_of_averages_error_detected", unweighted)
        execute_batches(admin, (ROOT / "sql/04_views.sql").read_text(encoding="utf-8").replace("TransitBI", database))
        collect_view_checks(app)
        check("restored_original_views_all_pass", not any(collect_lineage_violations(app).values()))
        check(
            "caller_is_not_admin",
            tuple(app.cursor().execute("SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner')").fetchone())
            == (0, 0),
        )
        result = {
            "verified_at_utc": datetime.now(timezone.utc).isoformat(),
            "synthetic_source_records": len(cases) + 1,
            "checks": checks,
            "all_checks_passed": all(item["passed"] for item in checks),
            "production_data_used_or_mutated": False,
            "temporary_database_cleanup": False,
            "aggregate_only_validation_limit_documented": True,
        }
    finally:
        if app is not None:
            app.close()
        if admin is not None:
            admin.close()
        if created:
            prefix = "TransitBI_ViewsTest_"
            if (
                not database.startswith(prefix)
                or len(database[len(prefix) :]) != 32
                or not database[len(prefix) :].isalnum()
            ):
                raise AssertionError("Unsafe temporary cleanup refused.")
            master.cursor().execute(f"DROP DATABASE [{database}]")
            if result is not None:
                result["temporary_database_cleanup"] = True
        master.close()
    path = ROOT / "docs/evidence/views/control-tests.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
