"""Contrastar lint/refactor con el commit fuente sin ejecutar SQL."""

import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
MODULES = {"sql_support", "initialize_gold", "initialize_views", "data_quality.pipeline_audit", "data_quality.view_checks"}


def canonical(source, *, bronze=False):
    tree = ast.parse(source)
    body = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            node.names = [alias for alias in node.names if alias.name != "importlib" and not (bronze and alias.name == "sys")]
            if not node.names:
                continue
        if isinstance(node, ast.ImportFrom) and node.module in MODULES:
            for alias in node.names:
                body.extend(ast.parse(f"{alias.asname or alias.name} = importlib.import_module({node.module!r}).{alias.name}").body)
        else:
            body.append(node)
    tree.body = body
    return ast.dump(tree, include_attributes=False)


def main():
    baseline = ROOT / ".cache/t006-before/manifest.json"
    saved_path = ROOT / "docs/evidence/T-006/legacy-equivalence.json"
    saved = json.loads(saved_path.read_text(encoding="utf-8")) if saved_path.exists() else None
    expected = json.loads(baseline.read_text(encoding="utf-8")) if baseline.exists() else {item["path"]: item["before_sha256"] for item in saved["files"]}
    commit = saved["baseline_commit"] if saved else subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()
    changes = []
    for name, previous_sha in expected.items():
        git_source = subprocess.run(["git", "show", f"{commit}:{name}"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
        snapshot = ROOT / ".cache/t006-before" / name
        if snapshot.exists():
            original = snapshot.read_bytes()
            assert hashlib.sha256(original).hexdigest() == previous_sha
            previous_source = original.decode("utf-8")
        else:
            previous_source = git_source
        current = (ROOT / name).read_bytes()
        prior_ast = canonical(previous_source, bronze=name.endswith("validate_bronze.py"))
        current_ast = canonical(current.decode("utf-8"), bronze=name.endswith("validate_bronze.py"))
        assert prior_ast == current_ast, name
        assert canonical(git_source, bronze=name.endswith("validate_bronze.py")) == prior_ast
        changes.append({"path": name, "before_sha256": previous_sha, "after_sha256": hashlib.sha256(current).hexdigest(), "canonical_ast_sha256": hashlib.sha256(prior_ast.encode()).hexdigest(), "equivalent": True})
    report = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "result": "passed", "task": "T-006", "baseline_commit": commit, "files": changes, "verifier_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(), "normalization": "Whitespace no altera AST; ImportFrom de helpers equivale a importlib.import_module/atributo; se omite nuevo import importlib y sys no usado en Bronze", "limits": "No reejecuta SQL ni acredita integración nueva; conserva el comportamiento/consultas y el orden de carga de helpers", "command": ".venv/Scripts/python.exe docs/evidence/T-006/verify_legacy_equivalence.py"}
    (ROOT / "docs/evidence/T-006/legacy-equivalence.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"Equivalencia AST normalizada: {len(changes)} archivos verificados")


if __name__ == "__main__":
    main()
