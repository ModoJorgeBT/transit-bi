"""Exercise Silver on synthetic records in an isolated, disposable SQL database."""

from datetime import datetime, timedelta, timezone
from decimal import Decimal
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from uuid import uuid4

import pyodbc

# Disposable databases must not retain pooled sessions after close().
pyodbc.pooling = False

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "infra/docker"))
connect_database = importlib.import_module("sql_support").connect_database
execute_batches = importlib.import_module("sql_support").execute_batches
grant_silver_access = importlib.import_module("sql_support").grant_silver_access


def fixtures():
    start = datetime(2024, 1, 15, 12)
    base = dict(
        VendorID=1,
        tpep_pickup_datetime=start,
        tpep_dropoff_datetime=start + timedelta(minutes=10),
        passenger_count=1,
        trip_distance=2.0,
        RatecodeID=1,
        store_and_fwd_flag=" y ",
        PULocationID=1,
        DOLocationID=2,
        payment_type=1,
        fare_amount=10.0,
        extra=0.0,
        mta_tax=0.0,
        tip_amount=0.0,
        tolls_amount=0.0,
        improvement_surcharge=0.0,
        total_amount=10.0,
        congestion_surcharge=0.0,
        Airport_fee=0.0,
    )
    cases = []

    def add(name, updates=None, reason="", negative=False, missing=False, passengers=False, zero=False):
        cases.append(
            {
                "name": name,
                "source": dict(base, **(updates or {})),
                "reason": reason,
                "flags": (negative, missing, passengers, zero),
            }
        )

    add("normal")
    add("missing_pickup", {"tpep_pickup_datetime": None}, "MISSING_DATETIME;")
    add("missing_dropoff", {"tpep_dropoff_datetime": None}, "MISSING_DATETIME;")
    add(
        "outside_month",
        {"tpep_pickup_datetime": datetime(2024, 2, 1), "tpep_dropoff_datetime": datetime(2024, 2, 1, 0, 10)},
        "OUTSIDE_SOURCE_MONTH;",
    )
    add("zero_duration", {"tpep_dropoff_datetime": start}, "NONPOSITIVE_DURATION;")
    add("negative_duration", {"tpep_dropoff_datetime": start - timedelta(seconds=1)}, "NONPOSITIVE_DURATION;")
    add("exactly_24_hours", {"tpep_dropoff_datetime": start + timedelta(seconds=86400)})
    add("over_24_hours", {"tpep_dropoff_datetime": start + timedelta(seconds=86401)}, "DURATION_GT_24H;")
    add("null_distance", {"trip_distance": None}, "INVALID_DISTANCE;")
    add("negative_distance", {"trip_distance": -1.0}, "INVALID_DISTANCE;")
    add("tiny_negative_distance", {"trip_distance": -0.000001}, "INVALID_DISTANCE;", zero=True)
    add("distance_overflow", {"trip_distance": 1e20}, "INVALID_DISTANCE;")
    add("zero_distance", {"trip_distance": 0.0}, zero=True)
    for column in (
        "fare_amount",
        "extra",
        "mta_tax",
        "tip_amount",
        "tolls_amount",
        "improvement_surcharge",
        "total_amount",
        "congestion_surcharge",
        "Airport_fee",
    ):
        add("negative_" + column, {column: -1.0}, negative=True)
    add("tiny_negative_amount", {"fare_amount": -0.000001}, negative=True)
    for value, label in ((None, "null"), (0, "zero"), (-1, "negative"), (7, "seven")):
        add("passengers_" + label, {"passenger_count": value}, passengers=True)
    add("passengers_six", {"passenger_count": 6})
    add("null_total", {"total_amount": None}, missing=True)
    add("overflow_total", {"total_amount": 1e20}, missing=True)
    add(
        "multiple_causes",
        {
            "tpep_pickup_datetime": datetime(2023, 12, 31),
            "tpep_dropoff_datetime": datetime(2023, 12, 30),
            "trip_distance": -1.0,
        },
        "OUTSIDE_SOURCE_MONTH;NONPOSITIVE_DURATION;INVALID_DISTANCE;",
    )
    add(
        "missing_and_invalid_distance",
        {"tpep_pickup_datetime": None, "trip_distance": None},
        "MISSING_DATETIME;INVALID_DISTANCE;",
    )
    add(
        "cross_month_dropoff",
        {"tpep_pickup_datetime": datetime(2024, 1, 31, 23, 55), "tpep_dropoff_datetime": datetime(2024, 2, 1, 0, 5)},
    )
    add("decimal_rounding", {"fare_amount": 1.23456, "total_amount": 1.23456, "trip_distance": 2.34567})
    return cases


def main():
    database = "TransitBI_SilverTest_" + uuid4().hex
    master = connect_database("master", bootstrap=True)
    admin = app = None
    created = False
    result = None
    try:
        if master.cursor().execute("SELECT DB_ID(?)", database).fetchone()[0] is not None:
            raise AssertionError("The generated test database already exists.")
        master.cursor().execute(f"CREATE DATABASE [{database}]")
        created = True
        admin = connect_database(database, bootstrap=True)
        for filename in ("00_database.sql", "01_bronze.sql", "02_silver.sql"):
            sql = (ROOT / "sql" / filename).read_text(encoding="utf-8").replace("TransitBI", database)
            execute_batches(admin, sql)
        grant_silver_access(admin)
        app = connect_database(database)
        module_spec = importlib.util.spec_from_file_location("silver_fixture_dw", ROOT / "src/dw.py")
        dw = importlib.util.module_from_spec(module_spec)
        module_spec.loader.exec_module(dw)
        cases = fixtures()
        cursor = admin.cursor()
        file_id = cursor.execute(
            "INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows,loaded_rows) "
            "OUTPUT inserted.file_id VALUES (?,?,?,?,?)",
            "synthetic_only.parquet",
            "f" * 64,
            datetime(2024, 1, 1).date(),
            len(cases),
            len(cases),
        ).fetchone()[0]
        columns = ",".join(f"[{name}]" for name in dw.COLUMNS)
        placeholders = ",".join("?" for _ in range(len(dw.COLUMNS) + 2))
        cursor.executemany(
            f"INSERT bronze.yellow_trip_raw(file_id,source_row,{columns}) VALUES ({placeholders})",
            [
                (file_id, index, *[case["source"][column] for column in dw.COLUMNS])
                for index, case in enumerate(cases, 1)
            ],
        )
        # Any DELETE attempt fails, including during a replay of the procedure.
        cursor.execute(
            "CREATE TRIGGER bronze.trg_test_no_delete ON bronze.yellow_trip_raw INSTEAD OF DELETE AS THROW 51020,'DELETE Bronze is forbidden in this test.',1;"
        )
        cursor.execute(
            "CREATE TRIGGER silver.trg_test_no_delete ON silver.yellow_trip INSTEAD OF DELETE AS THROW 51021,'DELETE Silver is forbidden in this test.',1;"
        )
        bronze_before = [
            tuple(row) for row in cursor.execute("SELECT * FROM bronze.yellow_trip_raw ORDER BY source_row").fetchall()
        ]
        app.cursor().execute("EXEC silver.usp_build @file_id=?", file_id)
        rows = cursor.execute(
            "SELECT source_row,dq_reason,is_eligible,has_negative_amount,has_missing_total,has_passenger_issue,has_zero_distance FROM silver.yellow_trip ORDER BY source_row"
        ).fetchall()
        assert len(rows) == len(cases), "Synthetic row count mismatch"
        for case, row in zip(cases, rows):
            assert row[1] == case["reason"], f"Wrong reasons: {case['name']}"
            assert bool(row[2]) == (case["reason"] == ""), f"Wrong eligibility: {case['name']}"
            assert tuple(bool(value) for value in row[3:]) == case["flags"], f"Wrong flags: {case['name']}"
        round_position = next(index for index, case in enumerate(cases, 1) if case["name"] == "decimal_rounding")
        rounded = cursor.execute(
            "SELECT fare_amount,total_amount,distance_miles,store_and_fwd_flag FROM silver.yellow_trip WHERE source_row=?",
            round_position,
        ).fetchone()
        assert tuple(rounded) == (Decimal("1.2346"), Decimal("1.2346"), Decimal("2.3457"), "Y"), (
            "Wrong normalization/rounding"
        )
        initial_silver = [
            tuple(row) for row in cursor.execute("SELECT * FROM silver.yellow_trip ORDER BY source_row").fetchall()
        ]
        cursor.execute("UPDATE silver.yellow_trip SET fare_amount=999 WHERE source_row=1")
        app.cursor().execute("EXEC silver.usp_build @file_id=?", file_id)
        rebuilt = [
            tuple(row) for row in cursor.execute("SELECT * FROM silver.yellow_trip ORDER BY source_row").fetchall()
        ]
        assert rebuilt == initial_silver, "Replay did not update/restore the existing rows"
        assert bronze_before == [
            tuple(row) for row in cursor.execute("SELECT * FROM bronze.yellow_trip_raw ORDER BY source_row").fetchall()
        ], "Bronze was modified"
        permissions = (
            app.cursor()
            .execute(
                "SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner'),HAS_PERMS_BY_NAME('silver.yellow_trip','OBJECT','DELETE')"
            )
            .fetchone()
        )
        assert tuple(permissions) == (0, 0, 0), "The test application has elevated rights"
        cursor.execute("CREATE TABLE gold.fact_trip(file_id BIGINT NOT NULL)")
        cursor.execute("INSERT gold.fact_trip(file_id) VALUES (?)", file_id)
        blocked = False
        try:
            app.cursor().execute("EXEC silver.usp_build @file_id=?", file_id)
        except pyodbc.Error as exc:
            blocked = "50004" in str(exc)
        assert blocked, "An existing Gold publication was not protected"
        assert cursor.execute("SELECT COUNT_BIG(*) FROM gold.fact_trip").fetchone()[0] == 1
        assert rebuilt == [
            tuple(row) for row in cursor.execute("SELECT * FROM silver.yellow_trip ORDER BY source_row").fetchall()
        ]
        result = {
            "verified_at_utc": datetime.now(timezone.utc).isoformat(),
            "ruleset": "silver-mvp-v2",
            "synthetic_cases": len(cases),
            "case_names": [case["name"] for case in cases],
            "all_cases_passed": True,
            "decimal_rounding_verified": True,
            "replay_without_delete_verified": True,
            "bronze_unchanged": True,
            "gold_guard_verified": True,
            "non_admin_execution_verified": True,
            "temporary_database_cleanup": False,
            "production_data_used": False,
            "sql_script_sha256": hashlib.sha256((ROOT / "sql/02_silver.sql").read_bytes()).hexdigest(),
            "dq10_status": "deferred to Gold; Silver preserves location codes",
        }
    finally:
        if app is not None:
            app.close()
        if admin is not None:
            admin.close()
        if created:
            if not database.startswith("TransitBI_SilverTest_") or not database[21:].isalnum():
                raise AssertionError("Unexpected temporary database name; cleanup refused")
            master.cursor().execute(f"DROP DATABASE [{database}]")
            if result is not None:
                result["temporary_database_cleanup"] = True
        master.close()
    path = ROOT / "docs/evidence/silver/rule-tests.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
