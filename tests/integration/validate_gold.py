"""Read-only verification of the real star schema and a repeated Gold build."""

import argparse
import importlib
import csv
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
connect_database = importlib.import_module("sql_support").connect_database
DIMENSIONS = importlib.import_module("initialize_gold").DIMENSIONS

MONEY = (
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "airport_fee",
)


def aggregates(cursor, table, file_id, eligible=False):
    columns = ["COUNT_BIG(*) AS [rows]"]
    for name in (*MONEY, "distance_miles", "duration_seconds"):
        columns.extend((f"SUM([{name}]) AS sum_{name}", f"COUNT_BIG([{name}]) AS count_{name}"))
    query = (
        "SELECT " + ",".join(columns) + f" FROM {table} WHERE file_id=?" + (" AND is_eligible=1" if eligible else "")
    )
    row = cursor.execute(query, file_id).fetchone()
    return {
        column[0]: (str(value) if isinstance(value, Decimal) else value)
        for column, value in zip(cursor.description, row)
    }


def snapshot(cursor, file_id):
    gold = aggregates(cursor, "gold.fact_trip", file_id)
    silver = aggregates(cursor, "silver.yellow_trip", file_id, True)
    counts = cursor.execute(
        "SELECT (SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw WHERE file_id=?),"
        "(SELECT COUNT_BIG(*) FROM silver.yellow_trip WHERE file_id=?),"
        "(SELECT COUNT_BIG(*) FROM audit.etl_run WHERE file_id=? AND layer='gold')",
        file_id,
        file_id,
        file_id,
    ).fetchone()
    date_range = cursor.execute("SELECT MIN(calendar_date),MAX(calendar_date),COUNT(*) FROM gold.dim_date").fetchone()
    return {
        "gold": gold,
        "silver_eligible": silver,
        "bronze_rows": counts[0],
        "silver_rows": counts[1],
        "gold_successful_audit_runs": counts[2],
        "dimension_counts": {
            name: cursor.execute(f"SELECT COUNT_BIG(*) FROM gold.[{name}]").fetchone()[0] for name in DIMENSIONS
        },
        "calendar_start": date_range[0].isoformat(),
        "calendar_end": date_range[1].isoformat(),
        "calendar_days": date_range[2],
    }


def main(file_id, baseline=False):
    connection = connect_database()
    checks = []

    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    try:
        cursor = connection.cursor()
        state = snapshot(cursor, file_id)
        check("gold_counts_and_all_signed_aggregates_equal_silver_eligible", state["gold"] == state["silver_eligible"])
        if baseline:
            output = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "file_id": file_id, "state": state}
            path = ROOT / "docs/evidence/gold/before-replay.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
            print(
                json.dumps(
                    {
                        "baseline_recorded": True,
                        "file_id": file_id,
                        "gold_rows": state["gold"]["rows"],
                        "dimensions": state["dimension_counts"],
                    }
                ),
                flush=True,
            )
            return
        previous = json.loads((ROOT / "docs/evidence/gold/before-replay.json").read_text(encoding="utf-8"))["state"]
        check("replay_preserves_fact_count_and_all_signed_totals", state["gold"] == previous["gold"])
        check(
            "replay_preserves_dimension_counts_and_calendar",
            all(
                state[key] == previous[key]
                for key in ("dimension_counts", "calendar_start", "calendar_end", "calendar_days")
            ),
        )
        check(
            "replay_has_exactly_one_additional_success_audit",
            state["gold_successful_audit_runs"] == previous["gold_successful_audit_runs"] + 1,
        )
        source = json.loads((ROOT / "docs/evidence/silver/validation.json").read_text(encoding="utf-8"))
        check(
            "all_bronze_and_silver_rows_preserved",
            state["bronze_rows"] == state["silver_rows"] == source["total_silver"],
        )
        check("gold_equals_the_verified_silver_eligible_count", state["gold"]["rows"] == source["eligible_records"])
        missing = cursor.execute(
            "SELECT COUNT_BIG(*) FROM silver.yellow_trip s LEFT JOIN gold.fact_trip f ON s.file_id=f.file_id AND s.source_row=f.source_row "
            "WHERE s.file_id=? AND s.is_eligible=1 AND f.source_row IS NULL",
            file_id,
        ).fetchone()[0]
        invalid = cursor.execute(
            "SELECT COUNT_BIG(*) FROM gold.fact_trip f LEFT JOIN silver.yellow_trip s ON f.file_id=s.file_id AND f.source_row=s.source_row "
            "WHERE f.file_id=? AND (s.source_row IS NULL OR s.is_eligible<>1)",
            file_id,
        ).fetchone()[0]
        check("every_eligible_source_position_is_in_gold", missing == 0)
        check("no_rejected_or_unmatched_source_position_in_gold", invalid == 0)
        keys = [
            row[0]
            for row in cursor.execute(
                "SELECT c.name FROM sys.indexes i JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id "
                "JOIN sys.columns c ON ic.object_id=c.object_id AND ic.column_id=c.column_id "
                "WHERE i.object_id=OBJECT_ID('gold.fact_trip') AND i.is_primary_key=1 AND i.is_unique=1 AND i.is_disabled=0 "
                "AND ic.key_ordinal>0 ORDER BY ic.key_ordinal"
            ).fetchall()
        ]
        check("unique_primary_key_is_file_id_and_source_row", keys == ["file_id", "source_row"])
        foreign_keys = cursor.execute(
            "SELECT OBJECT_SCHEMA_NAME(referenced_object_id),OBJECT_NAME(referenced_object_id),is_disabled,is_not_trusted FROM sys.foreign_keys WHERE parent_object_id=OBJECT_ID('gold.fact_trip')"
        ).fetchall()
        check(
            "nine_dimensional_and_one_bronze_foreign_keys",
            len(foreign_keys) == 10
            and sum(row[0] == "gold" for row in foreign_keys) == 9
            and sum(row[0] == "bronze" for row in foreign_keys) == 1,
        )
        check("all_fact_foreign_keys_enabled_and_trusted", all(not row[2] and not row[3] for row in foreign_keys))
        dimensions = [
            row[0]
            for row in cursor.execute(
                "SELECT name FROM sys.tables WHERE schema_id=SCHEMA_ID('gold') AND name LIKE 'dim[_]%' ORDER BY name"
            ).fetchall()
        ]
        check("exactly_the_six_requested_physical_dimensions", dimensions == sorted(DIMENSIONS))
        check("twenty_four_hour_rows", state["dimension_counts"]["dim_time"] == 24)
        calendar = cursor.execute(
            "SELECT COUNT_BIG(*) FROM gold.dim_date WHERE iso_weekday<>((DATEDIFF(DAY,CONVERT(DATE,'19000101'),calendar_date)%7+7)%7)+1 OR is_weekend<>CASE WHEN iso_weekday>=6 THEN 1 ELSE 0 END"
        ).fetchone()[0]
        check("weekday_and_weekend_attributes_correct", calendar == 0)
        bounds = cursor.execute(
            "SELECT DATEDIFF(DAY,MIN(calendar_date),MAX(calendar_date))+1 FROM gold.dim_date"
        ).fetchone()[0]
        check("calendar_continuous", bounds == state["calendar_days"])
        uncovered = cursor.execute(
            "SELECT COUNT_BIG(*) FROM gold.fact_trip f LEFT JOIN gold.dim_date p ON p.date_key=f.pickup_date_key LEFT JOIN gold.dim_date d ON d.date_key=f.dropoff_date_key WHERE f.file_id=? AND (p.date_key IS NULL OR d.date_key IS NULL)",
            file_id,
        ).fetchone()[0]
        check("origin_and_destination_dates_covered", uncovered == 0)
        cursor.execute("SELECT LocationID,Borough,Zone,service_zone FROM bronze.taxi_zone_raw ORDER BY LocationID")
        raw_zones = [tuple(row) for row in cursor.fetchall()]
        with (ROOT / "data/raw/taxi_zone_lookup.csv").open(encoding="utf-8-sig", newline="") as stream:
            official = sorted(
                (int(row["LocationID"]), row["Borough"] or None, row["Zone"] or None, row["service_zone"] or None)
                for row in csv.DictReader(stream)
            )
        check("bronze_zone_catalog_matches_the_original_csv", raw_zones == official)
        zone_rows = [
            tuple(row)
            for row in cursor.execute(
                "SELECT zone_key,borough,zone_name,service_zone FROM gold.dim_zone ORDER BY zone_key"
            ).fetchall()
        ]
        expected_zones = sorted(
            [(-1, "Desconocido", "Desconocido", "Desconocido")]
            + [tuple(value if value is not None else "Desconocido" for value in row) for row in raw_zones]
        )
        check("all_catalog_zones_and_unknown_member_present", zone_rows == expected_zones)

        direct = (
            "pickup_at",
            "dropoff_at",
            "passenger_count",
            "distance_miles",
            "duration_seconds",
            "store_and_fwd_flag",
            *MONEY,
            "has_negative_amount",
            "has_missing_total",
            "has_passenger_issue",
            "has_zero_distance",
        )
        mapping = [(name, "s.[" + name + "]") for name in direct]
        mapping.extend(
            (
                ("pickup_date_key", "CONVERT(INT,CONVERT(CHAR(8),s.pickup_at,112))"),
                ("pickup_time_key", "DATEPART(HOUR,s.pickup_at)"),
                ("dropoff_date_key", "CONVERT(INT,CONVERT(CHAR(8),s.dropoff_at,112))"),
                ("dropoff_time_key", "DATEPART(HOUR,s.dropoff_at)"),
                ("pickup_zone_key", "COALESCE(p.zone_key,-1)"),
                ("dropoff_zone_key", "COALESCE(q.zone_key,-1)"),
                ("vendor_key", "COALESCE(s.vendor_id,-1)"),
                ("payment_key", "COALESCE(s.payment_type,-1)"),
                ("rate_key", "COALESCE(s.rate_code,-1)"),
            )
        )
        actual = ",".join("f.[" + name + "]" for name, _ in mapping)
        expected = ",".join(expr for _, expr in mapping)
        mismatches = cursor.execute(
            "SELECT COUNT_BIG(*) FROM gold.fact_trip f JOIN silver.yellow_trip s ON f.file_id=s.file_id AND f.source_row=s.source_row "
            "LEFT JOIN gold.dim_zone p ON p.zone_key=s.pickup_zone_id LEFT JOIN gold.dim_zone q ON q.zone_key=s.dropoff_zone_id "
            f"WHERE f.file_id=? AND EXISTS(SELECT {actual} EXCEPT SELECT {expected})",
            file_id,
        ).fetchone()[0]
        check("every_fact_measure_flag_and_dimension_assignment_matches_silver", mismatches == 0)
        unknown = cursor.execute(
            "SELECT COUNT_BIG(CASE WHEN pickup_zone_key=-1 THEN 1 END),COUNT_BIG(CASE WHEN dropoff_zone_key=-1 THEN 1 END) FROM gold.fact_trip WHERE file_id=?",
            file_id,
        ).fetchone()
        audit = cursor.execute(
            "SELECT TOP(1) run_id,processed_rows,eligible_rows FROM audit.etl_run WHERE file_id=? AND layer='gold' ORDER BY run_id DESC",
            file_id,
        ).fetchone()
        check("latest_successful_gold_audit_matches_fact_count", audit[1] == audit[2] == state["gold"]["rows"])
        index_count = cursor.execute(
            "SELECT COUNT(*) FROM sys.indexes WHERE object_id=OBJECT_ID('gold.fact_trip') AND name='IX_fact_demand' AND is_disabled=0"
        ).fetchone()[0]
        check("demand_index_present_and_enabled", index_count == 1)
        rights = cursor.execute(
            "SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner'),HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','DELETE'),HAS_PERMS_BY_NAME('bronze.taxi_zone_raw','OBJECT','DELETE'),ORIGINAL_LOGIN()"
        ).fetchone()
        check("caller_has_no_admin_or_direct_delete_rights", tuple(rights[:4]) == (0, 0, 0, 0))
    finally:
        connection.close()
    with (ROOT / "data/raw/yellow_tripdata_2024-01.parquet").open("rb") as stream:
        source_hash = hashlib.file_digest(stream, "sha256").hexdigest()
    check("original_parquet_hash_unchanged", source_hash == source["source_sha256"])
    result = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "spec_version": "4.0.0",
        "file_id": file_id,
        "state": state,
        "mapping_mismatch_rows": mismatches,
        "unknown_pickup_rows": unknown[0],
        "unknown_dropoff_rows": unknown[1],
        "latest_gold_audit_run_id": audit[0],
        "loader_login": rights[4],
        "checks": checks,
        "all_checks_passed": all(item["passed"] for item in checks),
        "views_04_or_validation_05_executed": False,
    }
    path = ROOT / "docs/evidence/gold/validation.json"
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file-id", type=int, default=1)
    parser.add_argument("--baseline", action="store_true")
    args = parser.parse_args()
    main(args.file_id, args.baseline)
