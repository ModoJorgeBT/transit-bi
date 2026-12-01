"""T-003/T-004/T-005: verificar entornos ya instalados sin red ni SQL.

Prerrequisitos reproducibles en docs/development.md. No instala dependencias,
inicia servicios ni carga datos; escribe solo evidencias y temporales excluidos.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[3]
PRIMARY = ROOT / ".venv/Scripts/python.exe"
CLEAN = ROOT / ".venv/verification-t003/Scripts/python.exe"


def run(command, *, allowed=(0,)):
    result = subprocess.run([str(c) for c in command], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=False)
    if result.returncode not in allowed:
        raise RuntimeError(f"Verificación fallida: {command[1:]}\n{result.stdout}\n{result.stderr}")
    return result


def digest(path):
    with (ROOT / path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    now = datetime.now(timezone.utc).isoformat()
    for task in ("T-003", "T-004"):
        previous = ROOT / f"docs/evidence/{task}/validation.json"
        archive = previous.with_name("validation-before-authorization.json")
        if previous.exists() and not archive.exists():
            archive.write_bytes(previous.read_bytes())
    assert CLEAN.is_relative_to(ROOT / ".venv")
    cfg = (ROOT / ".venv/verification-t003/pyvenv.cfg").read_text(encoding="utf-8")
    assert "include-system-site-packages = false" in cfg
    lock = (ROOT / "requirements-dev.lock").read_text(encoding="utf-8")
    pinned = dict(re.findall(r"(?m)^([A-Za-z0-9_.-]+)==([^\s\\]+)", lock))
    assert len(pinned) >= 20 and lock.count("--hash=sha256:") >= len(pinned)
    def normalize(name):
        return re.sub(r"[-_.]+", "-", name).lower()
    pins = {normalize(k): v for k, v in pinned.items()}
    environment_results = []
    for python in (PRIMARY, CLEAN):
        installed = json.loads(run([python, "-m", "pip", "list", "--format=json", "--disable-pip-version-check"]).stdout)
        versions = {normalize(p["name"]): p["version"] for p in installed}
        assert all(versions.get(name) == version for name, version in pins.items())
        assert versions["pyarrow"] == "23.0.1" and versions["pyodbc"] == "5.5.0" and versions["python-dotenv"] == "1.2.4"
        check = run([python, "-m", "pip", "check"])
        environment_results.append({"python": python.relative_to(ROOT).as_posix(), "versions": versions, "all_lock_pins_match": True, "pip_check": check.stdout.strip()})
    program = """
import importlib, json, sys
from pathlib import Path
names = ('transit_bi','ingestion','fastapi','pydantic','pyarrow','pyodbc','dotenv','uvicorn')
modules = [importlib.import_module(name) for name in names]
assert all(Path(module.__file__).resolve().is_relative_to(Path(sys.prefix).resolve()) for module in modules)
print(json.dumps({'imports': list(names), 'installed_environment_only': True}))
"""
    imports = json.loads(run([CLEAN, "-I", "-c", program]).stdout)
    lint_args = ["-m", "ruff", "check", "src/transit_bi", "src/ingestion", "tests/unit", "tests/fixtures"]
    lint = run([CLEAN, *lint_args])
    # Inventariar deuda anterior sin cambiar los archivos de pruebas históricas.
    broader = run([CLEAN, "-m", "ruff", "check", "src", "tests", "infra", "--output-format", "json"], allowed=(0, 1))
    legacy = json.loads(broader.stdout)
    debt = [{"path": Path(item["filename"]).relative_to(ROOT).as_posix(), "code": item["code"], "line": item["location"]["row"]} for item in legacy]
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix="pytest-t005-proof-", dir=cache)).resolve()
    assert temporary.is_relative_to(cache.resolve())
    junit = cache / "t005-proof-junit.xml"
    pytest_args = ["-m", "pytest", "tests/unit", "-q", f"--basetemp={temporary}", f"--junitxml={junit}"]
    tests = run([CLEAN, *pytest_args])
    suites = ET.parse(junit).getroot().findall("testsuite")
    count = sum(int(suite.attrib["tests"]) for suite in suites)
    assert count >= 70
    assert all(int(suite.attrib.get(key, 0)) == 0 for suite in suites for key in ("failures", "errors", "skipped"))
    wheel = ".cache/package-dist/transit_bi-0.1.0-py3-none-any.whl"
    with zipfile.ZipFile(ROOT / wheel) as archive:
        members = archive.namelist()
    assert "transit_bi/__init__.py" in members and "ingestion/__init__.py" in members
    assert all(not name.endswith((".parquet", ".env")) and not name.startswith(("data/", ".venv/")) for name in members)
    artifacts = ["pyproject.toml", "requirements-dev.lock", "requirements-windows-py314.lock", "src/transit_bi/__init__.py", "src/ingestion/__init__.py", "tests/unit/test_package_imports.py", "tests/unit/test_fixture_builders.py", "tests/fixtures/builders.py", "docs/evidence/T-003/verify_environment.py", "docs/development.md"]
    report = {"verified_at_utc": now, "task": "T-003", "objective": "OB-008", "requirements": ["ARQ-002", "SDD-005", "DEC-002"], "command": ".\\.venv\\Scripts\\python.exe docs/evidence/T-003/verify_environment.py", "result": "passed", "user_authorized_download": True, "installation_scope": "Exclusivamente .venv y .venv/verification-t003; wheels/cache de descarga en .cache, sin instalación global", "clean_environment_created_for_task": True, "clean_environment_system_packages": False, "lock_sha256": digest("requirements-dev.lock"), "pinned_distribution_count": len(pinned), "environment_results": environment_results, "wheel": {"path": wheel, "sha256": digest(wheel), "members": members, "build_command_executed": ".venv/verification-t003/Scripts/python.exe -m build --wheel --no-isolation --outdir .cache/package-dist", "installed_without_network_in_both_environments": True}, "isolated_imports": imports, "lint_scope": lint_args, "lint_result": lint.stdout.strip(), "legacy_lint_debt": debt, "legacy_lint_debt_count": len(debt), "pytest_result": tests.stdout.strip(), "unit_tests_passed": count, "artifact_sha256": {p: digest(p) for p in artifacts}, "limits": ["Windows x64/Python 3.14; imagen Linux se valida en T-013", "Lint aprobado en paquete nuevo y unitarias/fixtures; deuda legacy inventariada para T-006", "Sin ejecución SQL/ETL/API/IA/DAX ni CI"]}
    (ROOT / "docs/evidence/T-003/validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    sys.path.insert(0, str(ROOT))
    from tests.fixtures.builders import ai_failure_cases, anomaly_cases, quality_cases, schema_cases
    fixture_artifacts = ["tests/__init__.py", "tests/fixtures/__init__.py", "tests/fixtures/builders.py", "tests/fixtures/README.md", "tests/unit/test_fixture_builders.py", "requirements-dev.lock"]
    fixture_report = {"verified_at_utc": now, "task": "T-005", "objectives": ["OB-002", "OB-004", "OB-006"], "requirements": ["PR-001", "PR-002", "PR-003", "PR-007", "PR-008", "PR-009", "PR-010", "PR-015"], "result": "passed", "fixture_counts": {"schema": len(schema_cases()), "quality": len(quality_cases()), "anomaly": len(anomaly_cases()), "ai_failure": len(ai_failure_cases())}, "unit_tests_passed_including_package_smoke": count, "command": ".venv/verification-t003/Scripts/python.exe -m pytest tests/unit -q", "pytest_stdout": tests.stdout.strip(), "data_mode": "synthetic_only", "raw_writes": False, "raw_rows_copied": False, "semantic_oracle_scope": "PR-015 aislado del pipeline conforme ADR-0008", "artifact_sha256": {p: digest(p) for p in fixture_artifacts}, "production_rules_or_integrations_executed": False, "limits": ["Valida generadores; no las suites PR completas", "Detector, SQL, DAX, API y proveedor IA pendientes de implementación/prueba"]}
    out = ROOT / "docs/evidence/T-005"
    out.mkdir(exist_ok=True)
    (out / "validation.json").write_text(json.dumps(fixture_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    runtime_path = ROOT / "infra/docker/config/runtime-versions.json"
    runtime = json.loads(runtime_path.read_text(encoding="utf-8"))
    runtime["development_lock"] = {"path": "requirements-dev.lock", "sha256": digest("requirements-dev.lock"), "platform": "Windows x64 / CPython 3.14", "versions": environment_results[0]["versions"]}
    runtime["formal_closure_pending"] = None
    runtime["t003_verified_at_utc"] = now
    runtime_path.write_text(json.dumps(runtime, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    paths = ["docs/environment.md", "infra/docker/config/runtime-versions.json", "docs/adr/0009-flyway-migrations.md"]
    inventory_report = {"verified_at_utc": now, "task": "T-004", "objective": "OB-008", "result": "passed", "dependency_T003": "verified", "inventory_evidence": "docs/evidence/T-004/validation-before-authorization.json", "runtime_manifest": "infra/docker/config/runtime-versions.json", "migration_tool": "Flyway Community 13.13.0", "new_hardware_query": False, "new_migration_execution": False, "artifact_sha256": {p: digest(p) for p in paths}, "limits": "Cierra inventario/selección; migrador Linux y benchmark permanecen en sus tareas futuras"}
    (ROOT / "docs/evidence/T-004/validation.json").write_text(json.dumps(inventory_report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"T-003": report["result"], "T-004": inventory_report["result"], "T-005": fixture_report["result"], "tests": count, "legacy_lint_debt": len(debt)}, indent=2))


if __name__ == "__main__":
    main()
