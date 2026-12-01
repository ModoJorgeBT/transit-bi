"""T-008: esquema/manifiesto sobre fixtures; sin API/SQL ni red."""

from copy import deepcopy
import json
from pathlib import Path

import pyarrow as pa
import pytest

from ingestion.contracts import (
    MANIFEST_VERSION,
    TRIP_URL,
    VERSION,
    ZONE_URL,
    code_observations,
    describe_schema,
    manifest_contract,
    sources_config,
    validate_manifest,
    validate_parquet,
    validate_schema,
    validator,
    write_contracts,
    yellow_contract,
)
from tests.fixtures.builders import schema_cases, write_synthetic_parquet, yellow_schema


def local_manifest():
    return {
        "manifest_version": MANIFEST_VERSION,
        "data_contract_version": VERSION,
        "spec_version": "5.0.0",
        "source_file_id": "6b7fe7cc-1005-4d83-bb0c-78cb818d8b14",
        "source_type": "yellow_trips",
        "service": "yellow",
        "period": "2024-01",
        "file_name": "synthetic.parquet",
        "source_mode": "local",
        "provenance": "local_unverified",
        "source_url": None,
        "bytes": 100,
        "sha256": "0" * 64,
        "acquired_at_utc": "2024-01-01T00:00:00Z",
        "expected_rows": 1,
        "physical_schema": describe_schema(yellow_schema())["columns"],
    }


@pytest.mark.parametrize("case", schema_cases(), ids=lambda case: case.name)
def test_physical_schema_compatibility(case, tmp_path):
    path = write_synthetic_parquet(tmp_path, case=case.name)
    if case.name in {"missing_required", "wrong_timestamp_type", "empty"}:
        with pytest.raises(ValueError):
            validate_parquet(path)
    else:
        result = validate_parquet(path)
        assert result["schema_version"] == VERSION
        if case.name == "missing_optional":
            assert result["missing_optional_columns"] == ["Airport_fee"]
        if case.name == "extra_column":
            assert result["extra_columns"] == ["synthetic_extra"]


@pytest.mark.parametrize(
    "name,expected",
    [
        ("integral_float_code", "representable"),
        ("fractional_code", "invalid"),
        ("null_code", "null"),
        ("nan_code", "invalid"),
        ("infinite_code", "invalid"),
        ("overflow_code", "invalid"),
    ],
)
def test_row_codes_observed_without_rejecting_the_file(name, expected):
    case = next(c for c in schema_cases() if c.name == name)
    assert code_observations(case.table)["VendorID"][expected] == 1
    assert case.table.schema.field("VendorID").type == case.table["VendorID"].type


def test_descriptor_rejects_duplicate_extra_column_names_and_timezone():
    duplicate = pa.schema(
        [*yellow_schema(), pa.field("unknown_extra", pa.int64()), pa.field("unknown_extra", pa.string())]
    )
    with pytest.raises(ValueError, match="duplicados"):
        validate_schema(duplicate)
    schema = yellow_schema().set(1, pa.field("tpep_pickup_datetime", pa.timestamp("us", tz="UTC")))
    with pytest.raises(ValueError):
        validate_schema(schema)


def test_nullable_values_do_not_make_required_columns_optional():
    descriptor = describe_schema(yellow_schema())
    validator(yellow_contract()).validate(descriptor)
    descriptor["columns"] = [c for c in descriptor["columns"] if c["name"] != "tpep_pickup_datetime"]
    assert not validator(yellow_contract()).is_valid(descriptor)


def test_manifest_local_and_official_modes_are_distinct():
    local = local_manifest()
    assert validate_manifest(local) == local
    official = local | {"source_mode": "official", "provenance": "official_download", "source_url": TRIP_URL}
    validate_manifest(official)
    with pytest.raises(ValueError):
        validate_manifest(local | {"source_url": TRIP_URL})
    with pytest.raises(ValueError):
        validate_manifest(official | {"source_url": ZONE_URL})


@pytest.mark.parametrize(
    "change",
    [
        {"source_file_id": "invalid"},
        {"period": "2024-02"},
        {"service": "green"},
        {"bytes": True},
        {"bytes": 0},
        {"expected_rows": 0},
        {"sha256": "not-a-hash"},
        {"file_name": "../file.parquet"},
        {"source_mode": "arbitrary"},
        {"unexpected": "do-not-log-value"},
        {"acquired_at_utc": "2024-01-01T00:00:00-06:00"},
        {"acquired_at_utc": "2024-02-30T00:00:00Z"},
        {"acquired_at_utc": "2024-01-01 00:00:00Z"},
    ],
)
def test_invalid_manifest_is_rejected_without_echoing_values(change):
    with pytest.raises(ValueError) as caught:
        validate_manifest(local_manifest() | change)
    assert "do-not-log-value" not in str(caught.value)


def test_manifest_duplicate_physical_columns_fail():
    manifest = local_manifest()
    manifest["physical_schema"].append(deepcopy(manifest["physical_schema"][0]))
    with pytest.raises(ValueError):
        validate_manifest(manifest)


def test_contract_files_are_valid_reproducible_and_current(tmp_path):
    paths = write_contracts(tmp_path)
    first = {name: (tmp_path / name).read_bytes() for name in paths}
    write_contracts(tmp_path)
    assert all((tmp_path / name).read_bytes() == value for name, value in first.items())
    root = Path(__file__).resolve().parents[2]
    for name in paths:
        assert json.loads((root / name).read_text(encoding="utf-8")) == json.loads(
            (tmp_path / name).read_text(encoding="utf-8")
        )
    validator(manifest_contract())
    validator(yellow_contract())
    assert sources_config()["sources"]["yellow_trips"]["url"] == TRIP_URL
    assert sources_config()["local_bytes_verified_against_official"] is False
