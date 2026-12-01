"""T-002: auditoría local acotada; no imprime secretos ni modifica Git."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import subprocess

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[3]


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout


def main():
    paths = [".env", ".venv/Scripts/python.exe", "data/raw/yellow_tripdata_2024-01.parquet", "data/raw/taxi_zone_lookup.csv", "volumes/example.mdf", "powerbi/example/.pbi/cache", "model.gguf"]
    for path in paths:
        assert git("check-ignore", "--", path).strip(), path
    tracked = git("ls-files", "-z").split("\0")
    tracked = [p for p in tracked if p]
    banned = [p for p in tracked if p == ".env" or p.endswith((".parquet", ".pbix", ".bak", ".mdf", ".ldf", ".gguf")) or p.startswith(".venv/")]
    assert not banned, "Hay archivos excluidos seguidos por Git; revisar el reporte sin eliminar sus bytes."
    remote = git("remote", "get-url", "origin").strip()
    assert remote == "https://github.com/ModoJorgeBT/transit-bi.git"
    required = [".gitignore", ".dockerignore", ".env.example", ".github/pull_request_template.md", "docs/repository.md"]
    assert all((ROOT / p).is_file() for p in required)
    for folder in (".github/agents", ".github/workflows", "src/ingestion", "src/transformation", "src/data_quality", "src/api", "src/monitoring", "src/ai_agent", "sql/staging", "sql/silver", "sql/warehouse", "sql/views", "sql/migrations", "data/raw", "data/processed", "data/samples", "powerbi/model", "powerbi/measures", "tests/unit", "tests/integration", "tests/data_quality", "infra/docker", "infra/terraform", "docs/architecture", "docs/data_dictionary", "docs/adr"):
        assert (ROOT / folder).is_dir(), folder
    # Valores solo en memoria; registrar únicamente localización de coincidencias.
    values = dotenv_values(ROOT / ".env")
    secrets = [v for k, v in values.items() if v and len(v) >= 12 and any(part in k.upper() for part in ("PASSWORD", "TOKEN", "SECRET"))]
    findings = []
    patterns = (r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", r"\bgh[pousr]_[A-Za-z0-9]{30,}\b", r"\bAKIA[A-Z0-9]{16}\b")
    for rel in tracked:
        path = ROOT / rel
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeError:
            continue
        if any(secret in content for secret in secrets) or any(re.search(pattern, content) for pattern in patterns):
            findings.append(rel)
    assert not findings, "Posibles secretos en archivos seguidos; valores omitidos."
    source_hashes = {}
    expected = {
        "data/raw/yellow_tripdata_2024-01.parquet": "c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510",
        "data/raw/taxi_zone_lookup.csv": "1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed",
    }
    for path, wanted in expected.items():
        with (ROOT / path).open("rb") as stream:
            observed = hashlib.file_digest(stream, "sha256").hexdigest()
        assert observed == wanted, path
        source_hashes[path] = observed
    artifacts = required + ["docs/evidence/T-002/validate_repository.py"]
    report = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "task": "T-002", "objective": "OB-008", "requirements": ["ARQ-009", "RNF-001", "SEG-001"], "command": ".\\.venv\\Scripts\\python.exe docs/evidence/T-002/validate_repository.py", "result": "passed", "ignored_paths": paths, "banned_tracked_files": banned, "tracked_text_secret_matches": findings, "secret_values_logged": False, "remote": remote, "visibility_confirmed_by_github_cli": "PRIVATE", "default_branch_confirmed_by_github_cli": "main", "github_metadata_command": "gh repo view ModoJorgeBT/transit-bi --json nameWithOwner,visibility,url,defaultBranchRef", "github_metadata_source": "Consulta real previa y decisión expresa del usuario; este script no vuelve a consultar GitHub", "original_source_sha256": source_hashes, "artifacts_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in artifacts}, "not_covered": ["Historial completo/archivos binarios grandes", "Escáner de secretos en CI", "Push/merge o publicación"], "python_dependencies": {"python-dotenv": "1.2.4"}}
    (ROOT / "docs/evidence/T-002/validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("T-002: exclusiones, estructura, remoto, auditoría acotada y hashes de originales: OK")


if __name__ == "__main__":
    main()
