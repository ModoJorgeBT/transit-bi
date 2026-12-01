"""Execute the complete SQL audit and verify all views and pipeline lineage."""

from datetime import datetime, timezone
import hashlib
import json
import importlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
sys.path.insert(0, str(ROOT / "src"))
connect_database = importlib.import_module("sql_support").connect_database
run_original_validation = importlib.import_module("data_quality.pipeline_audit").run_original_validation
collect_lineage_violations = importlib.import_module("data_quality.pipeline_audit").collect_lineage_violations
collect_view_checks = importlib.import_module("data_quality.view_checks").collect_view_checks


def state(cursor):
    return tuple(
        cursor.execute(
            "SELECT (SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw),"
            "(SELECT COUNT_BIG(*) FROM silver.yellow_trip),"
            "(SELECT COUNT_BIG(*) FROM gold.fact_trip),"
            "(SELECT COUNT_BIG(*) FROM audit.etl_run),"
            "(SELECT COALESCE(MAX(run_id),0) FROM audit.etl_run)"
        ).fetchone()
    )


def main():
    manifest = json.loads((ROOT / "docs/imports/TRANSIT_BI_DataWarehouse/manifest.json").read_text(encoding="utf-8"))
    hashes = {}
    for name in ("sql/04_views.sql", "sql/05_validate.sql"):
        hashes[name] = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        assert hashes[name] == next(item["sha256"] for item in manifest["archive_entries"] if item["entry"] == name)
    checks = []

    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    connection = connect_database()
    try:
        cursor = connection.cursor()
        before = state(cursor)
        audit = run_original_validation(connection)
        check(
            "complete_original_05_runs_without_sql_errors",
            audit["automatic_sql_guards_passed"] and audit["batches_executed"] == 3,
        )
        check("invalid_gold_diagnostic_has_zero_records", audit["invalid_gold_rows"] == 0)
        rows = cursor.execute("SELECT * FROM audit.v_reconciliation ORDER BY file_id").fetchall()
        columns = [column[0] for column in cursor.description]
        reconciliation = [dict(zip(columns, row)) for row in rows]
        registered = cursor.execute("SELECT COUNT_BIG(*) FROM audit.ingestion_file").fetchone()[0]
        check("every_registered_file_is_in_reconciliation", len(rows) == registered and registered > 0)
        check("every_file_has_ok_reconciliation", all(row["status"] == "OK" for row in reconciliation))
        check(
            "every_file_conserves_counts_across_layers",
            all(
                row["expected_rows"] == row["bronze_rows"] == row["silver_rows"]
                and row["silver_rows"] == row["silver_eligible"] + row["silver_rejected"]
                and row["gold_rows"] == row["silver_eligible"]
                for row in reconciliation
            ),
        )
        violations = collect_lineage_violations(connection)
        for name, count in violations.items():
            check("zero_" + name, count == 0)
        views = collect_view_checks(connection)
        for name, result in views.items():
            check(name + "_all_groups_and_rollups_match", result["all_groups_and_rollups_match"])
        expected_columns = {
            "gold.v_daily_kpi": [
                "calendar_date",
                "trip_records",
                "records_with_amount",
                "signed_total_amount_usd",
                "avg_total_amount_usd",
                "avg_duration_minutes",
                "avg_distance_miles",
                "negative_records",
            ],
            "gold.v_hourly_zone": [
                "calendar_date",
                "pickup_hour",
                "zone_key",
                "borough",
                "zone_name",
                "trip_records",
                "signed_total_amount_usd",
                "avg_duration_minutes",
            ],
            "gold.v_routes": [
                "pickup_zone_key",
                "pickup_zone",
                "dropoff_zone_key",
                "dropoff_zone",
                "trip_records",
                "signed_total_amount_usd",
            ],
            "audit.v_reconciliation": [
                "file_id",
                "file_name",
                "source_month",
                "expected_rows",
                "bronze_rows",
                "silver_rows",
                "silver_eligible",
                "silver_rejected",
                "gold_rows",
                "status",
            ],
        }
        for name, expected in expected_columns.items():
            actual = [
                row[0]
                for row in cursor.execute(
                    "SELECT name FROM sys.columns WHERE object_id=OBJECT_ID(?) ORDER BY column_id", name
                ).fetchall()
            ]
            check(name + "_column_contract", actual == expected)
        role_permissions = cursor.execute(
            "SELECT permission_name,OBJECT_SCHEMA_NAME(major_id)+'.'+OBJECT_NAME(major_id),state_desc "
            "FROM sys.database_permissions WHERE grantee_principal_id=DATABASE_PRINCIPAL_ID('transit_analytics_reader')"
        ).fetchall()
        check(
            "analytics_role_only_grants_select_on_the_four_views",
            len(role_permissions) == 4
            and all(row[0] == "SELECT" and row[2] == "GRANT" for row in role_permissions)
            and sorted(row[1] for row in role_permissions) == sorted(expected_columns),
        )
        rights = cursor.execute(
            "SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner'),ORIGINAL_LOGIN()"
        ).fetchone()
        check("validation_executed_without_admin_rights", tuple(rights[:2]) == (0, 0))
        after = state(cursor)
        check("validation_does_not_change_rows_or_etl_audit_watermark", before == after)
    finally:
        connection.close()
    source_hashes = {}
    for relative in ("data/raw/yellow_tripdata_2024-01.parquet", "data/raw/taxi_zone_lookup.csv"):
        with (ROOT / relative).open("rb") as stream:
            source_hashes[relative] = hashlib.file_digest(stream, "sha256").hexdigest()
    check(
        "original_source_files_unchanged",
        source_hashes["data/raw/yellow_tripdata_2024-01.parquet"] == manifest["preserved_parquet_sha256"]
        and source_hashes["data/raw/taxi_zone_lookup.csv"] == manifest["additional_catalog"]["sha256"],
    )
    result = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "spec_version": "4.1.0",
        "original_scripts_sha256": hashes,
        "original_05_execution": audit,
        "reconciliation": reconciliation,
        "lineage_violations": violations,
        "analytical_views": views,
        "counts_before_and_after": list(after),
        "loader_login": rights[2],
        "source_files_sha256": source_hashes,
        "checks": checks,
        "all_checks_passed": all(item["passed"] for item in checks),
        "powerbi_api_or_agent_created": False,
    }
    target = ROOT / "docs/evidence/views/validation.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2, default=str) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {
                "all_checks_passed": result["all_checks_passed"],
                "checks": len(checks),
                "reconciliation": reconciliation,
                "lineage_violations": violations,
                "analytical_views": views,
                "original_05_batches": audit["batches_executed"],
                "original_05_result_sets": len(audit["result_sets"]),
            },
            default=str,
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
