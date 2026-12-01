"""Gitleaks: historial + archivos candidatos; salida pública solo resumida."""

from datetime import datetime, timezone
import json
from pathlib import Path
import random
import shutil
import string
import subprocess
import tempfile

from check_repository import ROOT, candidate_files


def scan(args, report):
    binary = ROOT / ".cache/tools/gitleaks/gitleaks.exe"
    command = [str(binary), *args, "--config", str(ROOT / ".gitleaks.toml"), "--redact=100", "--no-banner", "--report-format=json", "--report-path", str(report)]
    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, check=False)
    if result.returncode not in {0, 1}:
        raise RuntimeError("Falló el escáner Gitleaks; salida omitida para no registrar secretos")
    findings = json.loads(report.read_text(encoding="utf-8")) if report.exists() else []
    if result.returncode == 0 and findings:
        raise RuntimeError("Resultado inconsistente del escáner")
    return result.returncode, len(findings)


def main():
    cache = ROOT / ".cache"
    cache.mkdir(exist_ok=True)
    workspace = Path(tempfile.mkdtemp(prefix="secret-scan-", dir=cache)).resolve()
    assert workspace.is_relative_to(cache.resolve())
    snapshot = workspace / "candidate"
    snapshot.mkdir()
    paths = candidate_files(include_untracked=True)
    for name in paths:
        target = snapshot / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    history_code, history_count = scan(["git", str(ROOT), "--log-opts=--all"], workspace / "history.json")
    candidate_code, candidate_count = scan(["dir", str(snapshot)], workspace / "candidate.json")
    # Control positivo sin credenciales reales ni token completo en el repositorio.
    control = workspace / "positive-control"
    control.mkdir()
    rng = random.Random(6006)
    synthetic = "gh" + "p_" + "".join(rng.choices(string.ascii_letters + string.digits, k=36))
    (control / "synthetic.txt").write_text(synthetic, encoding="utf-8")
    control_code, control_count = scan(["dir", str(control)], workspace / "control.json")
    if control_code != 1 or control_count < 1:
        raise RuntimeError("El control positivo del escáner no fue detectado")
    output = ROOT / ".cache/ci-results"
    output.mkdir(parents=True, exist_ok=True)
    passed = history_code == candidate_code == 0
    summary = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "scanner": "Gitleaks 8.30.1", "result": "passed" if passed else "failed", "history_findings": history_count, "candidate_findings": candidate_count, "positive_control_detected": True, "candidate_files": len(paths), "redaction": "100%", "secret_values_logged": False}
    (output / "secrets-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary))
    if not passed:
        raise SystemExit("Escáner detectó posibles secretos; revisar reportes locales redactados, no publicar valores")


if __name__ == "__main__":
    main()
