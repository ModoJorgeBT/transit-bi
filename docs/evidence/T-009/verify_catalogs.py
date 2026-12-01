"""Verificación offline T-009/T-010; no descarga ni escribe SQL."""

from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]


def sha(path):
    with (ROOT / path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def main():
    sys.path.insert(0, str(ROOT / "src"))
    from ingestion.contracts import validate_manifest
    from ingestion.zones import validate_file, zone_contract

    acquisition = read("docs/evidence/T-009/catalog-manifest.json")
    manifest = acquisition["manifest"]
    validate_manifest(manifest)
    original = validate_file(ROOT / "data/raw/taxi_zone_lookup.csv", manifest["sha256"])
    official = validate_file(ROOT / "data/raw" / manifest["file_name"], manifest["sha256"])
    assert original == official and original["rows"] == 265
    assert original["bytes"] == manifest["bytes"] == 12331
    assert manifest["provenance"] == "official_download"
    assert read("docs/data_dictionary/contracts/zones.schema.json") == zone_contract()
    assert sha("data/raw/yellow_tripdata_2024-01.parquet") == "c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510"
    profile = read("docs/evidence/T-007/profile.json")
    source = read("docs/evidence/T-010/dictionary-extract.json")
    assert len(source["rows"]) == 4 and source["dataset_id"] == "rwwi-khbc"
    binary = ROOT / ".cache/catalogs/yellow-2024-dictionary.xlsx"
    if binary.exists():
        assert hashlib.sha256(binary.read_bytes()).hexdigest() == source["sha256"]
    directory = ROOT / "infra/docker/config/catalogs"
    paths = sorted(directory.glob("*.json"))
    assert len(paths) == 4
    for path in paths:
        catalog = json.loads(path.read_text(encoding="utf-8"))
        assert catalog["source_sha256"] == source["sha256"]
        assert catalog["profile_sha256"] == hashlib.sha256((ROOT / "docs/evidence/T-007/profile.json").read_text(encoding="utf-8").encode("utf-8")).hexdigest()
        assert sum(e["observed_rows"] for e in catalog["entries"]) + catalog["null_rows"] == profile["rows_profiled"]
    cache = ROOT / ".cache"
    temporary = Path(tempfile.mkdtemp(prefix="pytest-catalogs-", dir=cache)).resolve()
    assert temporary.is_relative_to(cache.resolve())
    junit = cache / "catalog-tests.xml"
    commands = [
        [sys.executable, "-m", "ruff", "check", "src", "tests", "infra", "docs/evidence/T-009", "docs/evidence/T-010"],
        [sys.executable, "-m", "pytest", "tests/unit", "-q", f"--basetemp={temporary}", f"--junitxml={junit}"],
        [sys.executable, "-m", "pip", "check"],
    ]
    results = []
    for command in commands:
        run = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
        assert run.returncode == 0, f"{command[1:]}\n{run.stdout}\n{run.stderr}"
        results.append({"command": [".venv/Scripts/python.exe", *command[1:]], "exit_code": run.returncode})
    suites = ET.parse(junit).getroot().findall("testsuite")
    count = sum(int(s.attrib["tests"]) for s in suites)
    assert count >= 185
    assert all(int(s.attrib.get(k, 0)) == 0 for s in suites for k in ("failures", "errors", "skipped"))
    base = {"result": "passed", "verified_at_utc": datetime.now(timezone.utc).isoformat(),
            "baseline_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
            "command": ".venv/Scripts/python.exe docs/evidence/T-009/verify_catalogs.py",
            "commands": results, "python": sys.version,
            "versions": {n: importlib.metadata.version(n) for n in ("pyarrow", "jsonschema", "pytest", "ruff")},
            "unit_tests_passed": count, "sql_modified": False, "raw_originals_unchanged": True}
    files9 = ["src/ingestion/zones.py", "tests/unit/test_zones.py", "docs/data_dictionary/contracts/zones.schema.json", "docs/evidence/T-009/catalog-manifest.json", "docs/evidence/T-009/verify_catalogs.py"]
    files10 = ["src/data_quality/catalogs.py", "tests/unit/test_catalogs.py", "docs/evidence/T-010/freeze_catalogs.py", "docs/evidence/T-010/dictionary-extract.json", "docs/evidence/T-010/official-2024-metadata.json", "docs/catalog-decisions.md", *[p.relative_to(ROOT).as_posix() for p in paths]]
    def artifacts(files):
        return [{"path": p, "sha256": sha(p)} for p in files]
    report9 = base | {"task": "T-009", "objectives": ["OB-002", "OB-003"],
                      "requirements": ["DAT-001", "DAT-007", "DAT-009", "DW-003", "SEG-005"],
                      "rows": original["rows"], "official_sha256": official["sha256"],
                      "original_matches_official": True, "catalog_version": acquisition["catalog_version"],
                      "artifact_sha256": artifacts(files9),
                      "limits": ["Solo CSV contrastado; Parquet sigue local_unverified", "Registro SQL versionado/adopción worker pendientes T-016/T-032/T-033"]}
    report10 = base | {"task": "T-010", "objectives": ["OB-002", "OB-003"],
                       "requirements": ["DQ-010", "DW-009", "DW-015", "DEC-005"],
                       "catalog_version": "codes-2024-v1", "observed_codes_all_accounted_for": True,
                       "historically_unknown": [{"field": "VendorID", "code": 6, "observed_rows": 260}],
                       "source_sha256": source["sha256"], "artifact_sha256": artifacts(files10),
                       "limits": [source["temporal_limit"], "Sin migración/adopción de catálogos en SQL ni QualityIssue; T-019/T-038 pendientes"]}
    for task, report in (("T-009", report9), ("T-010", report10)):
        (ROOT / f"docs/evidence/{task}/validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"T-009": "passed", "T-010": "passed", "unit_tests": count, "zones": original["rows"], "official_matches_original": True}))


if __name__ == "__main__":
    main()
