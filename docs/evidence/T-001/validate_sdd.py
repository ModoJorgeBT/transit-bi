"""T-001: estructura de trazabilidad y coherencia de decisiones aprobadas."""

from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]


def ids(text):
    def replace(match):
        prefix, first, last = match.groups()
        return ", ".join(f"{prefix}-{i:03d}" for i in range(int(first), int(last) + 1))
    text = re.sub(r"([A-Z]+)-(\d{3}) a \1-(\d{3})", replace, text)
    return set(re.findall(r"\b[A-Z]+-\d{3}\b", text))


def main():
    spec = (ROOT / "spec.md").read_text(encoding="utf-8")
    plan = (ROOT / "plan.md").read_text(encoding="utf-8")
    inventory = set()
    for line in spec.splitlines():
        match = re.match(r"(?:\| |\*\*)([A-Z]+-\d{3})(?: \|| —)", line) or re.search(r"^### .* — ([A-Z]+-\d{3})$", line)
        if match:
            inventory.add(match[1])
    assert len(inventory) == 199
    tasks = {}
    covered = set()
    objectives = set()
    for line in plan.splitlines():
        if not re.match(r"^\| T-\d{3} \|", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        assert len(cells) == 7 and cells[0] not in tasks
        assert ids(cells[2]) <= inventory
        covered |= ids(cells[2])
        objectives |= ids(cells[1])
        tasks[cells[0]] = ids(cells[4])
    assert len(tasks) == 88 and covered == inventory
    assert objectives == {f"OB-{i:03d}" for i in range(1, 9)}
    for dependencies in tasks.values():
        assert dependencies <= tasks.keys()
    visiting, visited = set(), set()

    def walk(task):
        assert task not in visiting, "Ciclo de dependencias"
        if task in visited:
            return
        visiting.add(task)
        for dependency in tasks[task]:
            walk(dependency)
        visiting.remove(task)
        visited.add(task)

    for task in tasks:
        walk(task)
    assert "zona técnica desconocida -1 quedará excluida" in spec
    assert "el miembro técnico -1 es consultable" in spec
    assert "zona 0 es consultable" not in spec and "miembro 0" not in plan
    assert "Prueba aislada del modelo semántico" in spec
    assert "DQ-005 continúa rechazando distancia NULL" in spec
    assert "Flyway Community 13.13.0" in spec
    assert "API, worker y migrador con ODBC" not in plan
    # Oráculo numérico del contrato, no prueba SQL/DAX ni de aceptación Silver.
    fixture = [(Decimal(10), Decimal(2), Decimal(10)), (Decimal(20), Decimal(0), Decimal(20)), (Decimal(-5), Decimal(3), Decimal(30)), (None, None, Decimal(40))]
    amounts = [a for a, _, _ in fixture if a is not None and a >= 0]
    distances = [d for _, d, _ in fixture if d is not None and d >= 0]
    pairs = [(a, d) for a, d, _ in fixture if a is not None and a >= 0 and d is not None and d > 0]
    assert len(fixture) == 4 and len(amounts) == 2 and sum(amounts) == 30
    assert sum(amounts) / len(amounts) == 15 and sum(distances) / len(distances) == Decimal(5) / 3
    assert sum(t for _, _, t in fixture) / len(fixture) == 25
    assert sum(a for a, _ in pairs) / sum(d for _, d in pairs) == 5
    paths = ["intent.md", "spec.md", "plan.md", "docs/evidence/template.md", "docs/adr/0008-sdd-unknown-zone-and-semantic-oracle.md", "docs/adr/0009-flyway-migrations.md", "docs/evidence/T-001/validate_sdd.py"]
    report = {"verified_at_utc": datetime.now(timezone.utc).isoformat(), "task": "T-088", "objective": "OB-008", "requirements": [f"SDD-{i:03d}" for i in range(1, 6)], "command": ".\\.venv\\Scripts\\python.exe docs/evidence/T-001/validate_sdd.py", "python": sys.version, "spec_version": "5.3.0", "plan_version": re.search(r"Versión:\*\* ([0-9.]+)", plan)[1].rstrip("."), "result": "passed", "known_ids": len(inventory), "task_count": len(tasks), "objectives_covered": sorted(objectives), "dependency_graph": "acyclic", "semantic_review": ["Tareas se mantienen en el alcance de intent y conservan IDs", "Evidencia parcial separada de requisitos/PR completos y pendientes", "Desconocido -1 alineado en DW, detector, API y tareas", "PR-015 aislado del pipeline; DQ-005 conserva rechazo NULL", "Flyway JDBC separado de Python/ODBC; ampliación multimes aditiva ADR-0014"], "business_decisions": "Aprobación humana registrada en ADR-0008/0009", "artifact_sha256": {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in paths}, "not_executed": ["SQL/ETL", "Medidas DAX en Power BI", "Detector/IA/API/CI"], "scope": "Revalidación SDD multimes T-086; el cierre T-001 original se conserva sin sobrescribir"}
    (ROOT / "docs/evidence/T-088/sdd.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("T-001: 199 IDs, 88 tareas, 8 objetivos, grafo sin ciclos y decisiones coherentes: OK")


if __name__ == "__main__":
    main()
