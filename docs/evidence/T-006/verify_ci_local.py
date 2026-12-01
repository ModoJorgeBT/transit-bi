"""Ejecutar validación local T-006 sin instalar, publicar o conectar a SQL."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]


def main():
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    temporary = Path(tempfile.mkdtemp(prefix="pytest-t006-", dir=cache)).resolve()
    assert temporary.is_relative_to(cache.resolve())
    junit = cache / "ci-results/unit-tests.xml"
    python = Path(sys.executable)
    commands = [
        [python, "docs/evidence/T-006/verify_legacy_equivalence.py"],
        [python, "infra/ci/check_repository.py"],
        [python, "-m", "pip", "check"],
        [python, "-m", "ruff", "check", "src", "tests", "infra"],
        [python, "-m", "pytest", "tests/unit", "-q", f"--basetemp={temporary}", f"--junitxml={junit}"],
        [python, "-m", "build", "--wheel", "--no-isolation", "--outdir", ".cache/package-dist"],
        [ROOT / ".cache/tools/actionlint/actionlint.exe", "-shellcheck=", "-pyflakes=", ".github/workflows/ci.yml"],
        [python, "infra/ci/check_secrets.py"],
    ]
    results = []
    for command in commands:
        result = subprocess.run([str(arg) for arg in command], cwd=ROOT, capture_output=True, check=False)
        assert result.returncode == 0, f"Falló {command[1:]}: {result.stdout}\n{result.stderr}"
        results.append({"command": [str(arg.relative_to(ROOT)) if isinstance(arg, Path) and arg.is_relative_to(ROOT) else str(arg) for arg in command], "exit_code": 0})
    suites = ET.parse(junit).getroot().findall("testsuite")
    count = sum(int(suite.attrib["tests"]) for suite in suites)
    assert count >= 95
    assert all(int(suite.attrib.get(key, 0)) == 0 for suite in suites for key in ("failures", "errors", "skipped"))
    secrets = json.loads((cache / "ci-results/secrets-summary.json").read_text(encoding="utf-8"))
    assert secrets["result"] == "passed" and secrets["positive_control_detected"]
    legacy = json.loads((ROOT / "docs/evidence/T-006/legacy-equivalence.json").read_text(encoding="utf-8"))
    assert legacy["result"] == "passed"
    paths = [".github/workflows/ci.yml", ".gitleaks.toml", "infra/ci/tool-versions.json", "infra/ci/check_repository.py", "infra/ci/check_secrets.py", "infra/ci/install_gitleaks.py", "tests/unit/test_ci_repository_policy.py", "docs/evidence/T-006/verify_ci_local.py", "docs/evidence/T-006/verify_legacy_equivalence.py", "requirements-dev.lock", "pyproject.toml"]
    github_path = ROOT / "docs/evidence/T-006/github-run.json"
    github = json.loads(github_path.read_text(encoding="utf-8-sig")) if github_path.exists() else None
    remote_success = bool(github and github["conclusion"] == "success" and github["status"] == "completed")
    if remote_success:
        prior_workflow = subprocess.run(["git", "show", github["headSha"] + ":.github/workflows/ci.yml"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8").replace("\r\n", "\n")
        assert prior_workflow == (ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8").replace("\r\n", "\n")
    report = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "task": "T-006", "objective": "OB-008", "requirements": ["RNF-006", "PR-014", "SEG-001"], "result": "passed", "result_scope": "local_current_and_initial_github" if remote_success else "local_only", "task_status": "terminada" if remote_success else "en_curso", "python": sys.version, "commands": results, "unit_tests_passed": count, "legacy_findings_resolved": 36, "legacy_files_equivalent": len(legacy["files"]), "lint": "src/tests/infra passed without ignores", "workflow_syntax": "actionlint passed", "actionlint": json.loads((cache / "t006-actionlint.json").read_text(encoding="utf-8-sig")), "secrets_scan": secrets, "tool_pins": json.loads((ROOT / "infra/ci/tool-versions.json").read_text(encoding="utf-8")), "artifact_sha256": [{"path": p, "sha256": hashlib.sha256((ROOT / p).read_bytes()).hexdigest()} for p in paths], "github_run_url": github["url"] if remote_success else None, "github_commit": github["headSha"] if remote_success else None, "remote_published": remote_success, "sql_or_data_pipeline_executed": False, "remaining": "Ninguno para CI inicial T-006; T-080 pendiente" if remote_success else "Registrar run verde real de GitHub Actions"}
    (ROOT / "docs/evidence/T-006/validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"local_validation": "passed", "unit_tests": count, "legacy_findings": 0, "secrets_findings": 0, "github_run": "success" if remote_success else "pending", "task_status": "terminada" if remote_success else "en_curso"}, indent=2))


if __name__ == "__main__":
    main()
