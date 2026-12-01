"""Verify the original Gold builder on isolated synthetic SQL Server records."""

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from uuid import uuid4

import pyodbc

pyodbc.pooling = False
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
connect_database = importlib.import_module("sql_support").connect_database
execute_batches = importlib.import_module("sql_support").execute_batches
grant_silver_access = importlib.import_module("sql_support").grant_silver_access
DIMENSIONS = importlib.import_module("initialize_gold").DIMENSIONS
grant_gold_access = importlib.import_module("initialize_gold").grant_gold_access


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    database = "TransitBI_GoldTest_" + uuid4().hex
    master = connect_database("master", bootstrap=True)
    admin = app = None
    created = False
    result = None
    checks = []

    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    try:
        if master.cursor().execute("SELECT DB_ID(?)", database).fetchone()[0] is not None:
            raise AssertionError("Generated test database already exists.")
        master.cursor().execute(f"CREATE DATABASE [{database}]")
        created = True
        admin = connect_database(database, bootstrap=True)
        for filename in ("00_database.sql", "01_bronze.sql", "02_silver.sql", "03_gold.sql"):
            execute_batches(admin, (ROOT / "sql" / filename).read_text(encoding="utf-8").replace("TransitBI", database))
        grant_silver_access(admin)
        grant_gold_access(admin)
        app = connect_database(database)
        fixtures = load_module("gold_silver_fixtures", ROOT / "tests/data_quality/validate_silver_rules.py")
        dw = load_module("gold_fixture_dw", ROOT / "src/dw.py")
        cases = fixtures.fixtures()
        for name, changes in (
            ("unknown_pickup_zone", {"PULocationID": 999999}),
            ("null_dropoff_zone", {"DOLocationID": None}),
            ("null_codes", {"VendorID": None, "payment_type": None, "RatecodeID": None}),
            ("new_codes", {"VendorID": 77, "payment_type": 88, "RatecodeID": 123}),
        ):
            base = dict(cases[0]["source"])
            base.update(changes)
            cases.append({"name": name, "source": base, "reason": "", "flags": (False, False, False, False)})
        cursor = admin.cursor()
        file_id = cursor.execute(
            "INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows,loaded_rows) OUTPUT inserted.file_id VALUES (?,?,?,?,?)",
            "gold_synthetic.parquet",
            "e" * 64,
            datetime(2024, 1, 1).date(),
            len(cases),
            len(cases),
        ).fetchone()[0]
        columns = ",".join(f"[{column}]" for column in dw.COLUMNS)
        placeholders = ",".join("?" for _ in range(len(dw.COLUMNS) + 2))
        cursor.executemany(
            f"INSERT bronze.yellow_trip_raw(file_id,source_row,{columns}) VALUES ({placeholders})",
            [
                (file_id, index, *[case["source"][column] for column in dw.COLUMNS])
                for index, case in enumerate(cases, 1)
            ],
        )
        cursor.executemany(
            "INSERT bronze.taxi_zone_raw VALUES (?,?,?,?)",
            [(1, "Manhattan", "Alpha", "Yellow"), (2, "Queens", "Beta", "Boro")],
        )
        app.cursor().execute("EXEC silver.usp_build @file_id=?", file_id)
        bronze_before = [
            tuple(row) for row in cursor.execute("SELECT * FROM bronze.yellow_trip_raw ORDER BY source_row").fetchall()
        ]
        silver_before = [
            tuple(row) for row in cursor.execute("SELECT * FROM silver.yellow_trip ORDER BY source_row").fetchall()
        ]
        app.cursor().execute("SET LANGUAGE Spanish; SET DATEFIRST 7;")
        app.cursor().execute("EXEC gold.usp_build @file_id=?", file_id)
        facts = [tuple(row) for row in cursor.execute("SELECT * FROM gold.fact_trip ORDER BY source_row").fetchall()]
        expected_positions = [index for index, case in enumerate(cases, 1) if not case["reason"]]
        check("all_and_only_eligible_records_loaded", [row[1] for row in facts] == expected_positions)
        check(
            "exactly_six_physical_dimensions",
            len(
                cursor.execute(
                    "SELECT name FROM sys.tables WHERE schema_id=SCHEMA_ID('gold') AND name LIKE 'dim[_]%'"
                ).fetchall()
            )
            == 6,
        )
        check("twenty_four_hours", cursor.execute("SELECT COUNT(*) FROM gold.dim_time").fetchone()[0] == 24)
        check(
            "hour_labels_and_day_parts",
            all(
                tuple(cursor.execute("SELECT hour_label,day_part FROM gold.dim_time WHERE time_key=?", hour).fetchone())
                == (f"{hour:02d}:00", part)
                for hour, part in ((0, "Madrugada"), (6, "Manana"), (12, "Tarde"), (18, "Noche"), (23, "Noche"))
            ),
        )
        dates = cursor.execute("SELECT MIN(calendar_date),MAX(calendar_date),COUNT(*) FROM gold.dim_date").fetchone()
        check(
            "continuous_calendar_including_february",
            tuple(dates) == (datetime(2024, 1, 1).date(), datetime(2024, 2, 1).date(), 32),
        )
        check(
            "weekday_independent_of_language_and_datefirst",
            tuple(cursor.execute("SELECT iso_weekday,is_weekend FROM gold.dim_date WHERE date_key=20240101").fetchone())
            == (1, False)
            and tuple(
                cursor.execute("SELECT iso_weekday,is_weekend FROM gold.dim_date WHERE date_key=20240106").fetchone()
            )
            == (6, True),
        )
        index = {case["name"]: number for number, case in enumerate(cases, 1)}
        check(
            "unknown_zones_use_minus_one",
            cursor.execute(
                "SELECT pickup_zone_key FROM gold.fact_trip WHERE source_row=?", index["unknown_pickup_zone"]
            ).fetchone()[0]
            == -1
            and cursor.execute(
                "SELECT dropoff_zone_key FROM gold.fact_trip WHERE source_row=?", index["null_dropoff_zone"]
            ).fetchone()[0]
            == -1,
        )
        check(
            "null_codes_use_minus_one",
            tuple(
                cursor.execute(
                    "SELECT vendor_key,payment_key,rate_key FROM gold.fact_trip WHERE source_row=?", index["null_codes"]
                ).fetchone()
            )
            == (-1, -1, -1),
        )
        check(
            "new_codes_preserved",
            tuple(
                cursor.execute(
                    "SELECT vendor_key,payment_key,rate_key FROM gold.fact_trip WHERE source_row=?", index["new_codes"]
                ).fetchone()
            )
            == (77, 88, 123),
        )
        check(
            "new_code_labels_explicit",
            cursor.execute("SELECT vendor_name FROM gold.dim_vendor WHERE vendor_key=77").fetchone()[0] == "Codigo 77",
        )
        signed = cursor.execute(
            "SELECT (SELECT SUM(total_amount) FROM silver.yellow_trip WHERE is_eligible=1),(SELECT SUM(total_amount) FROM gold.fact_trip)"
        ).fetchone()
        check("signed_amounts_reconcile", signed[0] == signed[1])
        check(
            "negative_and_null_totals_preserved",
            cursor.execute(
                "SELECT total_amount FROM gold.fact_trip WHERE source_row=?", index["negative_total_amount"]
            ).fetchone()[0]
            < 0
            and cursor.execute(
                "SELECT total_amount FROM gold.fact_trip WHERE source_row=?", index["null_total"]
            ).fetchone()[0]
            is None,
        )
        baseline_dimensions = {
            name: [tuple(row) for row in cursor.execute(f"SELECT * FROM gold.[{name}] ORDER BY 1").fetchall()]
            for name in DIMENSIONS
        }
        app.cursor().execute("EXEC gold.usp_build @file_id=?", file_id)
        check(
            "replay_exactly_preserves_facts",
            facts
            == [tuple(row) for row in cursor.execute("SELECT * FROM gold.fact_trip ORDER BY source_row").fetchall()],
        )
        check(
            "replay_preserves_dimension_keys_and_labels",
            all(
                baseline_dimensions[name]
                == [tuple(row) for row in cursor.execute(f"SELECT * FROM gold.[{name}] ORDER BY 1").fetchall()]
                for name in DIMENSIONS
            ),
        )
        # A failed insertion happens after the real procedure's DELETE.
        cursor.execute(
            "CREATE TRIGGER gold.trg_test_insert_failure ON gold.fact_trip AFTER INSERT AS THROW 51050,'Synthetic insertion failure after replacement delete.',1;"
        )
        cursor.execute("UPDATE bronze.taxi_zone_raw SET Zone=N'Changed test label' WHERE LocationID=1")
        forced_failure = False
        try:
            app.cursor().execute("EXEC gold.usp_build @file_id=?", file_id)
        except pyodbc.Error as exc:
            forced_failure = "51050" in str(exc)
        check("forced_failure_observed", forced_failure)
        check(
            "failure_restores_all_previous_facts",
            facts
            == [tuple(row) for row in cursor.execute("SELECT * FROM gold.fact_trip ORDER BY source_row").fetchall()],
        )
        check(
            "failure_rolls_back_dimension_label_updates",
            baseline_dimensions["dim_zone"]
            == [tuple(row) for row in cursor.execute("SELECT * FROM gold.dim_zone ORDER BY zone_key").fetchall()],
        )
        check(
            "failed_build_has_no_success_audit",
            cursor.execute("SELECT COUNT(*) FROM audit.etl_run WHERE layer='gold'").fetchone()[0] == 2,
        )
        check(
            "bronze_and_silver_trips_unchanged",
            bronze_before
            == [
                tuple(row)
                for row in cursor.execute("SELECT * FROM bronze.yellow_trip_raw ORDER BY source_row").fetchall()
            ]
            and silver_before
            == [
                tuple(row) for row in cursor.execute("SELECT * FROM silver.yellow_trip ORDER BY source_row").fetchall()
            ],
        )
        rights = (
            app.cursor()
            .execute(
                "SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner'),HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','DELETE')"
            )
            .fetchone()
        )
        check("caller_not_admin_and_no_direct_delete", tuple(rights) == (0, 0, 0))
        result = {
            "verified_at_utc": datetime.now(timezone.utc).isoformat(),
            "spec_version": "4.0.0",
            "synthetic_source_records": len(cases),
            "synthetic_gold_records": len(facts),
            "checks": checks,
            "all_checks_passed": all(item["passed"] for item in checks),
            "production_data_used": False,
            "temporary_database_cleanup": False,
            "gold_sql_sha256": hashlib.sha256((ROOT / "sql/03_gold.sql").read_bytes()).hexdigest(),
        }
    finally:
        if app is not None:
            app.close()
        if admin is not None:
            admin.close()
        if created:
            prefix = "TransitBI_GoldTest_"
            if (
                not database.startswith(prefix)
                or len(database[len(prefix) :]) != 32
                or not database[len(prefix) :].isalnum()
            ):
                raise AssertionError("Temporary database cleanup refused.")
            master.cursor().execute(f"DROP DATABASE [{database}]")
            if result is not None:
                result["temporary_database_cleanup"] = True
        master.close()
    output = ROOT / "docs/evidence/gold/rule-tests.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
