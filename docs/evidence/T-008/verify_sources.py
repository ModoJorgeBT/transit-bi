"""Evidencia reproducible T-007/T-008; perfil local, fixtures y metadatos, sin red/SQL."""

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


def main():
    sys.path.insert(0, str(ROOT / "src"))
    from ingestion.contracts import VERSION, validate_parquet

    source = "data/raw/yellow_tripdata_2024-01.parquet"
    expected_hash = "c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510"
    assert sha(source) == expected_hash
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix="pytest-sources-", dir=cache)).resolve()
    assert temporary.is_relative_to(cache.resolve())
    junit = cache / "sources-unit-tests.xml"
    commands = [
        [sys.executable, "src/ingestion/profile.py", source, "--batch-size", "10000"],
        [sys.executable, "-m", "ruff", "check", "src", "tests", "infra"],
        [sys.executable, "-m", "pytest", "tests/unit", "-q", f"--basetemp={temporary}", f"--junitxml={junit}"],
        [sys.executable, "-m", "pip", "check"],
    ]
    results = []
    for command in commands:
        run = subprocess.run(command, cwd=ROOT, capture_output=True, check=False)
        assert run.returncode == 0, f"Error de validación: {command[1:]}\n{run.stdout}\n{run.stderr}"
        results.append({"command": [".venv/Scripts/python.exe", *command[1:]], "exit_code": run.returncode})
    suites = ET.parse(junit).getroot().findall("testsuite")
    total = sum(int(suite.attrib["tests"]) for suite in suites)
    assert total >= 141
    assert all(int(suite.attrib.get(key, 0)) == 0 for suite in suites for key in ("errors", "failures", "skipped"))
    profile = json.loads((ROOT / "docs/evidence/T-007/profile.json").read_text(encoding="utf-8"))
    assert profile["rows_profiled"] == profile["metadata_rows"] == 2964624
    assert profile["source_sha256"] == profile["source_sha256_after"] == sha(source) == expected_hash
    assert profile["maximum_batch_rows_observed"] <= 10000
    assert len(profile["columns"]) == 19
    assert all(c["null_count"] + c["non_null_count"] == profile["rows_profiled"] for c in profile["columns"])
    assert all(c["categories_complete"] for c in profile["columns"])
    actual = validate_parquet(ROOT / source)
    assert actual["rows"] == 2964624 and actual["schema_version"] == VERSION
    assert not actual["extra_columns"] and not actual["missing_optional_columns"]
    versions = {name: importlib.metadata.version(name) for name in ("pyarrow", "pyodbc", "python-dotenv", "jsonschema", "pytest", "ruff")}
    common = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "result": "passed", "command": ".venv/Scripts/python.exe docs/evidence/T-008/verify_sources.py", "commands": results, "python": sys.version, "versions": versions, "unit_tests_passed": total, "source_sha256": expected_hash, "original_unchanged": True, "source_provenance": "local_unverified", "sql_or_data_ingestion_executed": False, "official_data_downloaded": False}
    paths7 = ["src/ingestion/profile.py", "tests/unit/test_data_profile.py", "docs/data-profile.md", "docs/evidence/T-007/profile.json"]
    report7 = common | {"task": "T-007", "objectives": ["OB-001", "OB-002"], "requirements": ["DAT-003", "DAT-008", "DAT-010", "DEC-001"], "profiled_rows": 2964624, "columns": 19, "all_category_counts_complete": True, "maximum_batch_rows_observed": profile["maximum_batch_rows_observed"], "artifact_sha256": [{"path": p, "sha256": sha(p)} for p in paths7]}
    (ROOT / "docs/evidence/T-007/validation.json").write_text(json.dumps(report7, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    paths8 = ["src/ingestion/contracts.py", "tests/unit/test_data_contracts.py", "docs/data_dictionary/contracts/source-manifest.schema.json", "docs/data_dictionary/contracts/yellow-2024.schema.json", "infra/docker/config/sources.json", "requirements-dev.lock", "pyproject.toml", "docs/evidence/T-008/verify_sources.py"]
    report8 = common | {"task": "T-008", "objectives": ["OB-001", "OB-002"], "requirements": ["DAT-001", "DAT-002", "DAT-008", "DAT-009", "DAT-010", "API-002"], "schema_version": VERSION, "manifest_version": "source-manifest-v1", "actual_schema": actual, "artifact_sha256": [{"path": p, "sha256": sha(p)} for p in paths8], "limits": ["CSV/unicidad completa corresponde a T-009", "Manifiesto materializado como contrato, no registro SQL de adquisición de T-032", "API y carga modular pendientes; CLI legado conserva restricciones anteriores", "URLs explícitas de spec y referencia TLC; bytes locales no contrastados con descarga oficial"]}
    (ROOT / "docs/evidence/T-008/validation.json").write_text(json.dumps(report8, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"T-007": "passed", "T-008": "passed", "unit_tests": total, "rows_profiled": profile["rows_profiled"], "provenance": "local_unverified"}))


if __name__ == "__main__":
    main()
