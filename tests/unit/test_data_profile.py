"""T-007: perfiles exactos sobre fuentes sintéticas pequeñas."""

import hashlib
import json

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from ingestion.profile import markdown_profile, profile_parquet
from tests.fixtures.builders import write_synthetic_parquet, yellow_trip


def test_profile_is_complete_bounded_and_conserves_original(tmp_path):
    rows = [yellow_trip(VendorID=1 if index % 2 else 2) for index in range(23)]
    path = write_synthetic_parquet(tmp_path, rows=rows)
    before = path.read_bytes()
    report = profile_parquet(path, batch_size=4)
    assert report["rows_profiled"] == report["metadata_rows"] == 23
    assert report["maximum_batch_rows_observed"] <= 4
    assert report["batches_processed"] == 6
    assert report["source_sha256"] == report["source_sha256_after"] == hashlib.sha256(before).hexdigest()
    assert path.read_bytes() == before
    assert report["provenance"] == "local_unverified"
    columns = {item["name"]: item for item in report["columns"]}
    assert columns["VendorID"]["categories"] == {"1": 11, "2": 12}
    assert columns["trip_distance"]["minimum"] == "2.25"
    assert columns["tpep_pickup_datetime"]["minimum"].startswith("2024-01-15 08:00:00")
    assert all(col["null_count"] + col["non_null_count"] == 23 for col in report["columns"])
    assert "local_unverified" in markdown_profile(report)


def test_null_nan_inf_and_all_null_have_distinct_counts(tmp_path):
    table = pa.table(
        {
            "trip_distance": pa.array([None, float("nan"), float("inf"), -2.0]),
            "all_null": pa.array([None] * 4, type=pa.int64()),
        }
    )
    path = tmp_path / "numeric.parquet"
    pq.write_table(table, path)
    report = profile_parquet(path, batch_size=1)
    distance, empty = report["columns"]
    assert (distance["null_count"], distance["nan_count"], distance["infinite_count"]) == (1, 1, 1)
    assert distance["minimum"] == distance["maximum"] == "-2.0"
    assert empty["null_count"] == 4 and empty["minimum"] is None
    json.dumps(report, allow_nan=False)


def test_category_limit_is_explicit_and_retained_counts_stay_exact(tmp_path):
    path = tmp_path / "codes.parquet"
    pq.write_table(pa.table({"VendorID": [1, 2, 3, 1]}), path)
    report = profile_parquet(path, batch_size=1, max_categories=2)
    col = report["columns"][0]
    assert not col["categories_complete"]
    assert col["categories"] == {"1": 2, "2": 1}
    assert col["untracked_value_occurrences"] == 1


def test_extended_timestamp_does_not_require_python_datetime(tmp_path):
    path = tmp_path / "dates.parquet"
    column = pa.array([253402300800000000], type=pa.int64()).cast(pa.timestamp("us"))
    pq.write_table(pa.table({"tpep_pickup_datetime": column}), path)
    report = profile_parquet(path)
    assert report["columns"][0]["minimum"].startswith("10000-")


def test_empty_profile_still_reports_schema(tmp_path):
    path = write_synthetic_parquet(tmp_path, case="empty")
    report = profile_parquet(path)
    assert report["rows_profiled"] == 0 and len(report["columns"]) == 19


@pytest.mark.parametrize("size", [0, 50001, True, 1.5])
def test_rejects_invalid_batch_size(size, tmp_path):
    with pytest.raises(ValueError, match="batch_size"):
        profile_parquet(tmp_path / "unused.parquet", batch_size=size)


def test_detects_source_change_during_scan(tmp_path, monkeypatch):
    path = write_synthetic_parquet(tmp_path)
    hashes = iter(["0" * 64, "1" * 64])
    monkeypatch.setattr("ingestion.profile.file_sha256", lambda path: next(hashes))
    with pytest.raises(ValueError, match="cambió"):
        profile_parquet(path)
