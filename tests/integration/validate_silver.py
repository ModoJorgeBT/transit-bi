"""Read-only reconciliation and quality checks for the full Silver file."""

import argparse
import importlib
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
connect_database = importlib.import_module("sql_support").connect_database


def main(file_id):
    checks = []

    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    connection = connect_database()
    try:
        cursor = connection.cursor()
        registry = cursor.execute(
            "SELECT expected_rows,loaded_rows,sha256,source_month FROM audit.ingestion_file WHERE file_id=?", file_id
        ).fetchone()
        check("source_registered_and_fully_loaded", registry is not None and registry[0] == registry[1])
        expected = registry[0]
        source = ROOT / "data/raw/yellow_tripdata_2024-01.parquet"
        with source.open("rb") as stream:
            fingerprint = hashlib.file_digest(stream, "sha256").hexdigest()
        original = json.loads((ROOT / "docs/evidence/bronze/validation.json").read_text(encoding="utf-8"))
        check("original_parquet_hash_preserved", fingerprint == registry[2] == original["source_sha256"])
        bronze_count = cursor.execute(
            "SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw WHERE file_id=?", file_id
        ).fetchone()[0]
        check("bronze_row_count_unchanged", bronze_count == expected == original["bronze_rows"])
        summary = cursor.execute(
            "SELECT COUNT_BIG(*) AS total_silver, "
            "COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END) AS eligible_records, "
            "COUNT_BIG(CASE WHEN is_eligible=0 THEN 1 END) AS rejected_records, "
            "MIN(source_row) AS first_source_row,MAX(source_row) AS last_source_row, "
            "COUNT_BIG(CASE WHEN has_negative_amount=1 THEN 1 END) AS negative_amount_rows, "
            "COUNT_BIG(CASE WHEN has_missing_total=1 THEN 1 END) AS missing_total_rows, "
            "COUNT_BIG(CASE WHEN has_passenger_issue=1 THEN 1 END) AS irregular_passenger_rows, "
            "COUNT_BIG(CASE WHEN has_zero_distance=1 THEN 1 END) AS zero_distance_rows, "
            "COUNT_BIG(CASE WHEN has_negative_amount=1 OR has_missing_total=1 OR has_passenger_issue=1 OR has_zero_distance=1 THEN 1 END) AS distinct_warning_rows, "
            "COUNT_BIG(CASE WHEN LEN(dq_reason)-LEN(REPLACE(dq_reason,';',''))>1 THEN 1 END) AS multiple_rejection_reason_rows "
            "FROM silver.yellow_trip WHERE file_id=?",
            file_id,
        ).fetchone()
        stats = dict(zip([column[0] for column in cursor.description], summary))
        check("silver_preserves_every_bronze_row", stats["total_silver"] == bronze_count)
        check(
            "eligible_plus_rejected_equals_total",
            stats["eligible_records"] + stats["rejected_records"] == stats["total_silver"],
        )
        check(
            "source_positions_span_the_complete_file",
            stats["first_source_row"] == 1 and stats["last_source_row"] == expected,
        )
        keys = [
            row[0]
            for row in cursor.execute(
                "SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id "
                "JOIN sys.columns c ON ic.object_id=c.object_id AND ic.column_id=c.column_id "
                "WHERE i.object_id=OBJECT_ID(N'silver.yellow_trip') AND i.is_primary_key=1 AND i.is_unique=1 AND i.is_disabled=0 "
                "AND ic.key_ordinal>0 ORDER BY ic.key_ordinal"
            ).fetchall()
        ]
        check("composite_primary_key_enabled_and_unique", keys == ["file_id", "source_row"])
        foreign_keys = cursor.execute(
            "SELECT is_disabled,is_not_trusted FROM sys.foreign_keys WHERE parent_object_id=OBJECT_ID(N'silver.yellow_trip') "
            "AND referenced_object_id=OBJECT_ID(N'bronze.yellow_trip_raw')"
        ).fetchall()
        check("trusted_foreign_key_to_bronze", len(foreign_keys) == 1 and tuple(foreign_keys[0]) == (False, False))
        missing = cursor.execute(
            "SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw b LEFT JOIN silver.yellow_trip s "
            "ON b.file_id=s.file_id AND b.source_row=s.source_row WHERE b.file_id=? AND s.source_row IS NULL",
            file_id,
        ).fetchone()[0]
        check("no_bronze_positions_missing_from_silver", missing == 0)

        mapping = [
            ("vendor_id", "b.VendorID"),
            ("pickup_at", "b.tpep_pickup_datetime"),
            ("dropoff_at", "b.tpep_dropoff_datetime"),
            ("passenger_count", "b.passenger_count"),
            ("distance_miles", "TRY_CONVERT(DECIMAL(19,4),b.trip_distance)"),
            ("rate_code", "b.RatecodeID"),
            ("store_and_fwd_flag", "UPPER(LTRIM(RTRIM(b.store_and_fwd_flag)))"),
            ("pickup_zone_id", "b.PULocationID"),
            ("dropoff_zone_id", "b.DOLocationID"),
            ("payment_type", "b.payment_type"),
        ]
        monetary = [
            "fare_amount",
            "extra",
            "mta_tax",
            "tip_amount",
            "tolls_amount",
            "improvement_surcharge",
            "total_amount",
            "congestion_surcharge",
            "airport_fee",
        ]
        mapping.extend(
            (name, f"TRY_CONVERT(DECIMAL(19,4),b.[{'Airport_fee' if name == 'airport_fee' else name}])")
            for name in monetary
        )
        mapping.append(("duration_seconds", "DATEDIFF_BIG(SECOND,b.tpep_pickup_datetime,b.tpep_dropoff_datetime)"))
        actual_columns = ",".join("s.[" + name + "]" for name, _ in mapping)
        expected_columns = ",".join(expression for _, expression in mapping)
        mismatch_rows = cursor.execute(
            f"SELECT COUNT_BIG(*) FROM silver.yellow_trip s JOIN bronze.yellow_trip_raw b ON s.file_id=b.file_id AND s.source_row=b.source_row "
            f"WHERE s.file_id=? AND EXISTS(SELECT {actual_columns} EXCEPT SELECT {expected_columns})",
            file_id,
        ).fetchone()[0]
        check("all_rows_match_the_19_field_mapping_and_duration", mismatch_rows == 0)
        check(
            "decimal_types_have_precision_19_scale_4",
            cursor.execute(
                "SELECT COUNT(*) FROM sys.columns WHERE object_id=OBJECT_ID(N'silver.yellow_trip') "
                "AND TYPE_NAME(user_type_id)='decimal' AND precision=19 AND scale=4"
            ).fetchone()[0]
            == 10,
        )

        bad = cursor.execute(
            "SELECT COUNT_BIG(*) FROM silver.yellow_trip s JOIN bronze.yellow_trip_raw b ON s.file_id=b.file_id AND s.source_row=b.source_row "
            "JOIN audit.ingestion_file a ON s.file_id=a.file_id WHERE s.file_id=? AND (s.is_eligible <> "
            "CASE WHEN s.pickup_at IS NULL OR s.dropoff_at IS NULL OR s.pickup_at<a.source_month OR s.pickup_at>=DATEADD(MONTH,1,a.source_month) "
            "OR s.duration_seconds<=0 OR s.duration_seconds>86400 OR s.distance_miles IS NULL OR s.distance_miles<0 OR b.trip_distance<0 THEN 0 ELSE 1 END "
            "OR (s.is_eligible=1 AND s.dq_reason<>'') OR (s.is_eligible=0 AND s.dq_reason=''))",
            file_id,
        ).fetchone()[0]
        check("every_eligibility_decision_matches_the_critical_rules", bad == 0)
        negative_predicate = " OR ".join(
            "b.[" + ("Airport_fee" if name == "airport_fee" else name) + "]<0" for name in monetary
        )
        bad_flags = cursor.execute(
            "SELECT COUNT_BIG(*) FROM silver.yellow_trip s JOIN bronze.yellow_trip_raw b ON s.file_id=b.file_id AND s.source_row=b.source_row "
            f"WHERE s.file_id=? AND (s.has_negative_amount<>CASE WHEN {negative_predicate} THEN 1 ELSE 0 END "
            "OR s.has_missing_total<>CASE WHEN s.total_amount IS NULL THEN 1 ELSE 0 END "
            "OR s.has_passenger_issue<>CASE WHEN s.passenger_count IS NULL OR s.passenger_count<=0 OR s.passenger_count>6 THEN 1 ELSE 0 END "
            "OR s.has_zero_distance<>CASE WHEN s.distance_miles=0 THEN 1 ELSE 0 END)",
            file_id,
        ).fetchone()[0]
        check("all_warning_flags_match_their_rules", bad_flags == 0)
        rejected_view = cursor.execute(
            "SELECT COUNT_BIG(*) FROM silver.v_trip_rejected WHERE file_id=?", file_id
        ).fetchone()[0]
        check("rejected_view_matches_rejected_count", rejected_view == stats["rejected_records"])
        combinations = [
            {"dq_reason": row[0], "records": row[1]}
            for row in cursor.execute(
                "SELECT dq_reason,records FROM silver.v_quality_summary WHERE file_id=? ORDER BY records DESC,dq_reason",
                file_id,
            ).fetchall()
        ]
        check("quality_summary_accounts_for_every_row", sum(row["records"] for row in combinations) == expected)
        rule_counts = {
            row[0]: row[1]
            for row in cursor.execute(
                "SELECT rule_id,records FROM silver.v_quality_rule_counts WHERE file_id=? ORDER BY rule_id", file_id
            ).fetchall()
        }
        check("nine_silver_policies_exposed", list(rule_counts) == [f"DQ-{number:02d}" for number in range(1, 10)])
        check(
            "warning_view_counts_match_flags",
            [rule_counts[key] for key in ("DQ-06", "DQ-07", "DQ-08", "DQ-09")]
            == [
                stats["negative_amount_rows"],
                stats["irregular_passenger_rows"],
                stats["missing_total_rows"],
                stats["zero_distance_rows"],
            ],
        )
        audit = cursor.execute(
            "SELECT TOP(1) run_id,processed_rows,eligible_rows FROM audit.etl_run WHERE file_id=? AND layer='silver' ORDER BY run_id DESC",
            file_id,
        ).fetchone()
        check(
            "successful_silver_run_audited",
            audit is not None and audit[1] == expected and audit[2] == stats["eligible_records"],
        )
        rights = cursor.execute(
            "SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner'),HAS_PERMS_BY_NAME('silver.yellow_trip','OBJECT','DELETE'),ORIGINAL_LOGIN()"
        ).fetchone()
        check("application_has_no_admin_or_direct_delete_rights", tuple(rights[:3]) == (0, 0, 0))
    finally:
        connection.close()

    result = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "file_id": file_id,
        "ruleset": "silver-mvp-v2",
        "spec_version": "3.0.0",
        "source_sha256": fingerprint,
        "source_month": registry[3].isoformat(),
        "bronze_rows": bronze_count,
        **stats,
        "rejected_percent": round(100 * stats["rejected_records"] / expected, 6),
        "quality_gate_for_future_gold_passed": stats["rejected_records"] / expected <= 0.05,
        "mapping_mismatch_rows": mismatch_rows,
        "eligibility_mismatch_rows": bad,
        "warning_flag_mismatch_rows": bad_flags,
        "rule_counts_non_exclusive": rule_counts,
        "rejection_combinations": combinations,
        "audit_run_id": audit[0],
        "loader_login": rights[3],
        "dq10_status": "deferred to Gold; original zone IDs preserved in every Silver row",
        "gold_executed": False,
        "checks": checks,
        "all_checks_passed": all(item["passed"] for item in checks),
    }
    path = ROOT / "docs/evidence/silver/validation.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file-id", type=int, default=1)
    main(parser.parse_args().file_id)
