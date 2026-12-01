"""T-010 / DEC-005, DQ-010: fuente, cobertura completa y desconocidos explícitos."""

import importlib.util
import json
from pathlib import Path

import pytest

from data_quality.catalogs import FIELDS, classify

DIRECTORY = Path("infra/docker/config/catalogs")


@pytest.mark.parametrize("field", sorted(FIELDS))
def test_all_observed_codes_accounted_for(field):
    profile = json.loads(Path("docs/evidence/T-007/profile.json").read_text(encoding="utf-8"))
    column = next(c for c in profile["columns"] if c["name"] == field)
    catalog = json.loads((DIRECTORY / f"{field}.json").read_text(encoding="utf-8"))
    assert column["categories_complete"]
    assert catalog["null_rows"] == column["null_count"]
    entries = {entry["code"]: entry for entry in catalog["entries"]}
    assert len(entries) == len(catalog["entries"])
    assert set(column["categories"]) <= set(entries)
    for code, count in column["categories"].items():
        assert entries[code]["observed_rows"] == count
        assert entries[code]["status"] in {"historical_unknown", "verified_retrospective_2024_source"}
    assert sum(e["observed_rows"] for e in entries.values()) + catalog["null_rows"] == profile["rows_profiled"]


def test_vendor_six_not_assigned_2025_interpretation():
    assert classify(DIRECTORY, "VendorID", 6) == {"code": 6, "label": "Codigo 6", "status": "historical_unknown", "warning": True}
    assert classify(DIRECTORY, "VendorID", 2)["label"] == "VeriFone Inc."


@pytest.mark.parametrize("field", sorted(FIELDS))
def test_missing_and_unrecognized_preserve_contract(field):
    null = classify(DIRECTORY, field, None)
    assert null["warning"] and null["code"] == (None if field == "store_and_fwd_flag" else -1)
    value = "X" if field == "store_and_fwd_flag" else 987
    unknown = classify(DIRECTORY, field, value)
    assert unknown["code"] == value and unknown["warning"]
    assert unknown["label"] == f"Codigo {value}"


def test_zero_and_99_are_real_codes_not_null():
    assert classify(DIRECTORY, "payment_type", 0)["code"] == 0
    assert classify(DIRECTORY, "RatecodeID", 99)["code"] == 99
    assert classify(DIRECTORY, "RatecodeID", 99)["status"] == "verified_retrospective_2024_source"
    assert classify(DIRECTORY, "RatecodeID", 99)["warning"]
    assert classify(DIRECTORY, "payment_type", 5)["warning"]


@pytest.mark.parametrize("value", [True, 1.5, float("nan"), "1"])
def test_refuse_untyped_numeric_code(value):
    with pytest.raises(ValueError):
        classify(DIRECTORY, "VendorID", value)


def test_catalog_generation_matches_frozen_files(tmp_path):
    spec = importlib.util.spec_from_file_location("freeze_catalogs", "docs/evidence/T-010/freeze_catalogs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    profile = json.loads(Path("docs/evidence/T-007/profile.json").read_text(encoding="utf-8"))
    source = json.loads(Path("docs/evidence/T-010/dictionary-extract.json").read_text(encoding="utf-8"))
    for field, catalog in module.catalogs(profile, source).items():
        assert catalog == json.loads((DIRECTORY / f"{field}.json").read_text(encoding="utf-8"))
    evidence = "\n".join(c["value"] for r in source["rows"] for c in r["cells"])
    assert "2=VeriFone Inc." in evidence
    assert "0= Flex Fare trip" in evidence
    assert "99 = Null/unknown" in evidence
    changed = tmp_path / "changed.xlsx"
    changed.write_bytes(b"synthetic changed source")
    with pytest.raises(ValueError, match="Fuente cambió"):
        module.extract(changed)
    # Un checkout Windows puede convertir LF a CRLF; el perfil semántico es igual.
    normalized = module.catalogs(profile, source)
    copied = tmp_path / "docs/evidence/T-007/profile.json"
    copied.parent.mkdir(parents=True)
    copied.write_bytes(Path("docs/evidence/T-007/profile.json").read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))
    module.ROOT = tmp_path
    assert module.catalogs(profile, source) == normalized
