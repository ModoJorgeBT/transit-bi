"""T-086: reconcile only after real monthly, browser and CI proofs exist."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import subprocess

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/evidence/T-086"


def main():
    proofs = {}
    for name in ("integration", "real-month", "browser", "unit", "runtime", "sdd"):
        proof = json.loads((OUT / (name + ".json")).read_text(encoding="utf-8"))
        assert proof["result"] == "passed", name
        proofs[name] = proof
    ci = json.loads((OUT / "github-run.json").read_text(encoding="utf-8-sig"))
    assert ci["status"] == "completed" and ci["conclusion"] == "success"
    assert proofs["integration"]["check_count"] == 39
    assert proofs["unit"]["tests"] == 350
    assert proofs["runtime"]["migrations"] == 19
    real = proofs["real-month"]
    assert real["january_before"] == real["january_after"]
    assert real["run"]["accepted_rows"] + real["run"]["rejected_rows"] == real["parquet_rows"]
    paths = [
        "src/ingestion/periods.py", "src/ingestion/contracts.py",
        "src/ingestion/registry.py", "src/ingestion/downloader.py",
        "src/ingestion/service.py", "src/data_quality/pipeline.py",
        "src/transformation/service.py", "src/transformation/warehouse/dimensions.py",
        "src/api/schemas.py", "src/api/routes/data.py", "src/api/static/dashboard.js",
        "sql/migrations/V019__multimonth.sql", "tests/unit/test_multimonth.py",
        "tests/integration/test_multimonth.py", "infra/bi/browser_multimonth.mjs",
        "docs/adr/0014-multimonth.md",
    ]
    assert all((ROOT / path).is_file() for path in paths)
    report = {
        "task": "T-086", "result": "passed", "closure_contract": "5.2.0",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "command": "python docs/evidence/T-086/close.py",
        "code_commit": ci["headSha"], "python": platform.python_version(),
        "runtime_code_commit": proofs["runtime"]["code_commit"],
        "verified_scope": "Período calendario genérico, DQ-003 mensual, manifiesto v2 y URL oficial, aislamiento de caché/snapshot y selector HTML. 350 unitarias, 39 controles SQL con detector 2032, febrero real conciliado, enero preservado y navegador real; 19 migraciones y CI verde.",
        "remaining_scope": "Ninguno para T-086. Esquemas nuevos requieren contrato explícito; sin agregación intermensual. El análisis de cada nuevo snapshot se solicita explícitamente y no se generan explicaciones IA al cargar.",
        "objectives": ["OB-001", "OB-002", "OB-003", "OB-004", "OB-005", "OB-006", "OB-008"],
        "artifacts": ";".join(paths),
        "evidence_sha256": {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in OUT.glob("*.json") if path.name != "validation.json"},
        "artifact_sha256": {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() for path in paths},
        "new_provider_calls": 0,
        "limits": ["Baseline T-001..085 y DAX nativo conservados; no se afirma reejecución de Desktop", "Febrero local mantiene procedencia local_unverified; no se afirma descarga oficial", "Los informes finales 5.1 y entregables originales son históricos"],
    }
    (OUT / "validation.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    subprocess.run([str(ROOT / ".venv/Scripts/python.exe"), "docs/evidence/reconciliation/reconcile.py"], cwd=ROOT, check=True)
    print(json.dumps({"task": "T-086", "result": "passed", "period": real["period"], "accepted": real["run"]["accepted_rows"]}))


if __name__ == "__main__":
    main()
