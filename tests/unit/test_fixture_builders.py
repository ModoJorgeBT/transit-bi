"""T-005: verificar entradas/expectativas; no acredita suites SQL/DAX/IA futuras."""

import csv
from datetime import datetime
from decimal import Decimal
import hashlib
from pathlib import Path

import pyarrow.parquet as pq
import pytest

from tests.fixtures.builders import (
    ai_failure_cases,
    anomaly_cases,
    duplicate_rows,
    quality_cases,
    quality_gate_rows,
    schema_cases,
    semantic_oracle,
    write_synthetic_parquet,
    write_zone_csv,
    yellow_schema,
    yellow_table,
    yellow_trip,
)


def test_source_fixture_has_exact_physical_schema():
    schema = yellow_schema()
    assert len(schema) == 19
    assert schema.names == list(yellow_trip())
    assert str(schema.field("VendorID").type) == "int32"
    assert str(schema.field("tpep_pickup_datetime").type) == "timestamp[us]"
    assert str(schema.field("store_and_fwd_flag").type) == "large_string"
    assert yellow_table().num_rows == 1


@pytest.mark.parametrize("case", schema_cases(), ids=lambda case: case.name)
def test_each_schema_case_round_trips_as_small_parquet(case, tmp_path):
    path = write_synthetic_parquet(tmp_path, case.name + ".parquet", case=case.name)
    actual = pq.read_table(path)
    assert actual.schema == case.table.schema
    assert actual.num_rows == case.table.num_rows
    assert path.stat().st_size < 30_000


def test_schema_cases_distinguish_contract_and_row_quality():
    cases = {case.name: case for case in schema_cases()}
    assert "VendorID" not in cases["missing_required"].table.column_names
    assert "Airport_fee" not in cases["missing_optional"].table.column_names
    assert cases["missing_optional"].expected_general_contract == "accept_optional_absent"
    assert cases["fractional_code"].table["VendorID"][0].as_py() == 1.5
    assert cases["infinite_code"].expected_general_contract == "observe_null_code"


def test_quality_cases_preserve_critical_boundaries_and_multiple_causes():
    cases = {case.name: case for case in quality_cases()}
    assert len(cases) == len(quality_cases())
    assert cases["exact_24h"].expected_trip_eligible
    assert not cases["over_24h"].expected_trip_eligible
    assert cases["cross_month"].expected_trip_eligible
    assert not cases["after_month"].expected_trip_eligible
    assert cases["zero_distance"].expected_trip_eligible
    assert not cases["null_distance"].expected_trip_eligible
    assert not cases["tiny_negative_distance"].expected_trip_eligible
    assert cases["negative_total"].expected_trip_eligible
    assert cases["passengers_six"].expected_trip_eligible
    assert "DQ-011" in cases["passengers_seven"].expected_rules_at_least
    assert set(cases["multiple_critical"].expected_rules_at_least) == {"DQ-002", "DQ-005", "DQ-015"}
    duration = cases["exact_24h"].row["tpep_dropoff_datetime"] - cases["exact_24h"].row["tpep_pickup_datetime"]
    assert duration.total_seconds() == 86400
    assert cases["over_24h"].row["tpep_dropoff_datetime"] == datetime(2024, 1, 16, 8, 0, 1)


@pytest.mark.parametrize("case", quality_cases(), ids=lambda case: case.name)
def test_quality_rows_can_be_encoded_without_changing_original_input(case):
    table = yellow_table([case.row])
    assert table.num_rows == 1 and table.column_names == yellow_schema().names
    assert table["tpep_pickup_datetime"][0].as_py() == case.row["tpep_pickup_datetime"]


def test_factories_do_not_share_mutable_rows():
    row = yellow_trip()
    row["fare_amount"] = 999
    assert yellow_trip()["fare_amount"] == 10
    rows = duplicate_rows()
    assert rows[0] == rows[1] and rows[0] is not rows[1]
    rows[0]["total_amount"] = 999
    assert rows[1]["total_amount"] == 17
    oracle = semantic_oracle()
    oracle[0]["total_amount"] = 999
    assert semantic_oracle()[0]["total_amount"] == 10


def test_quality_gate_has_exact_and_above_five_percent_inputs():
    exact, above = quality_gate_rows(1), quality_gate_rows(2)
    assert len(exact) == len(above) == 20
    assert sum(row["trip_distance"] < 0 for row in exact) == 1
    assert sum(row["trip_distance"] < 0 for row in above) == 2
    assert Decimal(1) / len(exact) == Decimal("0.05")
    assert Decimal(2) / len(above) > Decimal("0.05")
    with pytest.raises(ValueError):
        quality_gate_rows(21)


def test_semantic_oracle_exact_tuples_and_independent_denominators():
    rows = semantic_oracle()
    assert [tuple(row.values()) for row in rows] == [
        (Decimal(10), Decimal(2), Decimal(10)),
        (Decimal(20), Decimal(0), Decimal(20)),
        (Decimal(-5), Decimal(3), Decimal(30)),
        (None, None, Decimal(40)),
    ]
    amount_rows = [r for r in rows if r["total_amount"] is not None and r["total_amount"] >= 0]
    distance_rows = [r for r in rows if r["distance_miles"] is not None and r["distance_miles"] >= 0]
    ratio_rows = [r for r in amount_rows if r["distance_miles"] is not None and r["distance_miles"] > 0]
    assert len(rows) == 4 and len(amount_rows) == 2
    assert sum(r["total_amount"] for r in amount_rows) == 30
    assert sum(r["total_amount"] for r in amount_rows) / len(amount_rows) == 15
    assert sum(r["distance_miles"] for r in distance_rows) / len(distance_rows) == Decimal(5) / 3
    assert sum(r["duration_minutes"] for r in rows) / len(rows) == 25
    assert sum(r["total_amount"] for r in ratio_rows) / sum(r["distance_miles"] for r in ratio_rows) == 5


def test_anomaly_cases_cover_each_rule_and_reference_boundaries():
    cases = anomaly_cases()
    assert len(cases) == len({case.name for case in cases})
    assert {c.rule for c in cases} == {"demand_hourly", "amount_hourly", "duration_hourly"}
    assert {c.expected_status for c in cases} == {"normal", "anomalous", "not_evaluable"}
    by_name = {c.name: c for c in cases}
    assert by_name["demand_drop_zero"].observed == by_name["demand_drop_zero"].observed_support == 0
    assert by_name["demand_drop_zero"].expected_severity == "high"
    assert len(by_name["five_references"].reference_values) == 5
    assert by_name["amount_support_29"].observed_support == 29
    assert by_name["amount_anomaly"].observed_support == 30
    assert by_name["unknown_zone"].pickup_zone_key == -1
    assert by_name["amount_zero_reference"].reference_values == (Decimal(0),) * 6
    for case in cases:
        assert len(case.reference_values) == len(case.reference_dates) == len(case.reference_support)
        assert case.bucket_date not in case.reference_dates
        assert all(day.month == 1 and day.weekday() < 5 for day in case.reference_dates)
        assert (case.expected_severity is not None) == (case.expected_status == "anomalous")


@pytest.mark.parametrize("case", ["valid", "duplicate_id", "missing_column"])
def test_zone_csv_cases(case, tmp_path):
    path = write_zone_csv(tmp_path, case=case)
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 2
    if case == "duplicate_id":
        assert rows[0]["LocationID"] == rows[1]["LocationID"]
    elif case == "missing_column":
        assert "Zone" not in rows[0]
    else:
        assert len({r["LocationID"] for r in rows}) == 2


def test_parquet_is_deterministic_and_does_not_overwrite(tmp_path):
    first = write_synthetic_parquet(tmp_path, "first.parquet")
    second = write_synthetic_parquet(tmp_path, "second.parquet")
    assert hashlib.sha256(first.read_bytes()).digest() == hashlib.sha256(second.read_bytes()).digest()
    with pytest.raises(FileExistsError):
        write_synthetic_parquet(tmp_path, "first.parquet")
    with pytest.raises(ValueError):
        write_synthetic_parquet(tmp_path, "../bad.parquet")


def test_writers_refuse_raw_directory():
    raw = Path(__file__).resolve().parents[2] / "data" / "raw"
    with pytest.raises(ValueError, match="data/raw"):
        write_synthetic_parquet(raw)
    with pytest.raises(ValueError, match="data/raw"):
        write_zone_csv(raw)


def test_ai_cases_are_data_without_live_provider():
    cases = {case["name"]: case["outcome"] for case in ai_failure_cases()}
    assert cases["auth_error"] == "401"
    assert cases["budget_exhausted"] == "pending_budget"
    assert cases["invented_reference"]["evidence_refs"] == ["not_in_package"]
    assert "execute SQL" in cases["zone_prompt_injection"]
