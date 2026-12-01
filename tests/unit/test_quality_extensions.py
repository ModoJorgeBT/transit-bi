"""T-034/T-039/T-041: pure rules; SQL persistence remains separately verifiable."""

from decimal import Decimal

import pytest

from data_quality.amount_check import COMPONENTS, check_amount
from data_quality.duplicates import duplicate_positions, record_hash
from data_quality.reconciliation import reconcile
from data_quality.eligibility import predicates


def test_five_percent_boundary_and_failure():
    assert reconcile(100, 95, 5, 100, 95)["passed"]
    assert reconcile(100, 94, 6, 100, 94)["error_code"] == "quality_gate_failed"
    assert reconcile(100, 95, 5, 99, 95)["error_code"] == "reconciliation_failed"


@pytest.mark.parametrize("value", [-1, 1.5, True, None])
def test_invalid_counts(value):
    with pytest.raises(ValueError):
        reconcile(value, 0, 0, 0, 0)


def test_amount_tolerance_and_missing_optional():
    row = {name: Decimal(0) for name in COMPONENTS}
    row["fare_amount"] = Decimal(10)
    row["total_amount"] = Decimal("10.02")
    assert not check_amount(row)["warning"]
    row["total_amount"] = Decimal("10.0201")
    assert check_amount(row)["warning"]
    del row["airport_fee"]
    assert not check_amount(row)["available"]


def test_duplicate_hash_excludes_position_without_deleting():
    rows = [{"file_id": 1, "source_row": n, "fare_amount": 10.0} for n in (1, 2)]
    hashes = [record_hash(row) for row in rows]
    assert hashes[0] == hashes[1]
    assert duplicate_positions(hashes) == [1, 2]
    assert len(rows) == 2
    assert record_hash({"x": None}) != record_hash({"x": 0})
    assert record_hash({"x": 1}) != record_hash({"x": "1"})


def test_kpi_nulls_zero_and_rejected_populations():
    assert not any(predicates({"is_eligible": True}).values())
    row = {"is_eligible": 1, "total_amount": Decimal(10), "distance_miles": Decimal(0), "duration_seconds": 60}
    flags = predicates(row)
    assert flags["is_amount_eligible"] and flags["is_distance_eligible"]
    assert not flags["is_amount_distance_eligible"]
    row["is_eligible"] = 0
    assert not any(predicates(row).values())
