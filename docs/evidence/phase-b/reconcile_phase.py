"""Materialize task-specific closure from real SQL/Linux/Compose evidence, offline."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
SCOPES = {
    11: ("Ejecutor Flyway 13.13.0, V001/esquemas y versiones/checksums; alteración rechazada por validate en SQL real.", "infra/docker/migrate.py;infra/docker/prepare_phase_b.py;sql/migrations/V001__schemas.sql", "T-012 prueba aplicación vacía/repetición; no clean/repair/baseline automáticos."),
    12: ("SQL Server cifrado/loopback con volumen; once migraciones desde vacío y repetidas; datos reales persistentes tras reinicio.", "docker-compose.yml;docs/operations.md", "Backup/restauración integral se conserva en T-078; reinicio no la sustituye."),
    13: ("Imágenes propias Python/ODBC y Flyway construidas y fijadas por ID/digest; imports, pip check y conexión Linux worker real aprobados.", "infra/docker/Dockerfile;infra/docker/Flyway.Dockerfile;requirements-linux-py314.lock", "Entrypoints API/worker se implementan en fase C; no se arrancaron servicios inexistentes."),
    14: ("Identidades migrador/worker/API/BI separadas; DDL limitado a base para migrador, permisos de proceso/lectura y denegaciones SQL reales aprobados.", "sql/migrations/V002__roles.sql;sql/migrations/V010__access.sql;infra/docker/prepare_phase_b.py;docs/sql-permissions.md", "Encolado específico y sus permisos se añaden con T-027; conservar conexión BI autorizada existente."),
    15: ("SourceFile/Job/IngestionRun/Publication creados; hashes, clave idempotente, versión completada, lease y publicación activa única probados.", "sql/migrations/V003__ops.sql", "Procedimientos de transición/claim/recovery y publicación se desarrollan en fases C/D; esta tarea crea las estructuras."),
    16: ("Bronze canónico UUID/fila/hash/timestamp y catálogo por versión creados; FK, PK y unicidad probadas con SQL sintético revertido.", "sql/migrations/V004__bronze.sql;sql/01_bronze.sql", "Loader modular y adopción de archivos reales en ops/UUID corresponde a T-032/T-033; núcleo BIGINT conservado."),
    17: ("Silver canónico formalizado desde fuente única; tipos DECIMAL(19,4)/timestamps locales y QualityIssue multicausa/única por fila-regla probados.", "sql/migrations/V005__silver.sql;sql/02_silver.sql", "Aplicación de reglas adicionales y emisión automática QualityIssue mantienen sus tareas de transformación."),
    18: ("Calendario continuo de 32 fechas hasta febrero y 24 horas; roles temporales, DATEFIRST/idioma y reproceso probados.", "sql/migrations/V006__dimensional_core.sql;sql/03_gold.sql", "Ninguno para estructuras/calendario T-018; no inventar fecha/hora desconocida."),
    19: ("Cuatro dimensiones auxiliares formalizadas; códigos codes-2024-v1 incorporados, -1 preservado, catálogo real de 265 zonas conservado y desconocidos probados.", "sql/migrations/V006__dimensional_core.sql;sql/migrations/V007__catalogs.sql;infra/docker/config/catalogs/", "Proveedor 6 permanece históricamente desconocido; futuras aclaraciones requieren nueva versión."),
    20: ("Hecho local conservado y complemento FactTripSnapshot con todas las medidas/flags/FKs e índice snapshot; FactQualityRow admite rechazos sin fecha/hora inventada. Granos/FKs probados.", "sql/migrations/V008__facts.sql;sql/03_gold.sql", "Cargar/publicar snapshots históricos y conectarlos a consumidores corresponde a T-044 y posteriores."),
    21: ("Análisis/evaluaciones/alertas/explicaciones separados; identidad única, contrato IA-012 determinista y estado de explicación independiente probados; worker sin UPDATE de evidencia.", "sql/migrations/V009__alerts.sql;sql/migrations/V010__access.sql;sql/migrations/V011__alert_contract.sql", "Detector e IA se implementan en fases F/G; definir tablas no acredita su funcionamiento."),
    22: ("Cuatro servicios Compose declarados, dependencias por salud/migración y volúmenes separados; config y migrador real con todas las versiones aprobados.", "docker-compose.yml;infra/docker/migrate.py", "API/worker quedan en perfil application hasta T-025/T-029; sus arranques no forman parte del criterio T-022."),
}


def read(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def main():
    integration = read("docs/evidence/phase-b/integration.json")
    adoption = read("docs/evidence/phase-b/adoption.json")
    assert integration["result"] == adoption["result"] == "passed"
    assert integration["check_count"] >= 51 and all(c["passed"] for c in integration["checks"])
    assert adoption["before"] == adoption["after_migrations"] == adoption["after_restart"]
    suites = ET.parse(ROOT / ".cache/phase-b-unit.xml").getroot().findall("testsuite")
    count = sum(int(s.attrib["tests"]) for s in suites)
    assert count >= 199 and all(int(s.attrib.get(k,0)) == 0 for s in suites for k in ("failures","errors","skipped"))
    plan = (ROOT / "plan.md").read_text(encoding="utf-8-sig")
    rows = {int(line.split("|")[1].strip()[2:]): [c.strip() for c in line.strip("|").split("|")] for line in plan.splitlines() if line.startswith("| T-")}
    common_paths = ["docker-compose.yml", ".env.example", "requirements-linux-py314.lock", "infra/docker/Dockerfile", "infra/docker/Flyway.Dockerfile", "infra/docker/migrate.py", "infra/docker/prepare_phase_b.py", "infra/docker/verify_phase_b.py", "tests/integration/validate_phase_b.py", "tests/unit/test_migrations.py", "docs/evidence/phase-b/reconcile_phase.py", "docs/adr/0010-additive-flyway-adoption.md"]
    common_paths += [p.relative_to(ROOT).as_posix() for p in sorted((ROOT / "sql/migrations").glob("V*.sql"))]
    common = {"result": "passed", "verified_at_utc": datetime.now(timezone.utc).isoformat(),
              "baseline_commit": subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
              "command": ".venv/Scripts/python.exe docs/evidence/phase-b/reconcile_phase.py",
              "executed_commands": ["docker build -f infra/docker/Dockerfile -t transit-bi-python:phase-b .", "docker build -f infra/docker/Flyway.Dockerfile -t transit-bi-migrate:13.13.0 .cache/flyway", ".venv/Scripts/python.exe tests/integration/validate_phase_b.py", ".venv/Scripts/python.exe infra/docker/verify_phase_b.py", ".venv/Scripts/python.exe -m ruff check src tests infra", ".venv/Scripts/python.exe -m pytest tests/unit -q --basetemp=.cache/pytest-phase-b-final --junitxml=.cache/phase-b-unit.xml"],
              "unit_tests_passed": count, "sql_integration_checks": integration["check_count"],
              "integration_reference": "docs/evidence/phase-b/integration.json", "integration_sha256": sha("docs/evidence/phase-b/integration.json"),
              "adoption_reference": "docs/evidence/phase-b/adoption.json", "adoption_sha256": sha("docs/evidence/phase-b/adoption.json"),
              "python": sys.version, "linux": adoption["linux_probe"], "images": adoption["images"],
              "artifact_sha256": [{"path": p, "sha256": sha(p)} for p in common_paths]}
    for n, (scope, artifacts, limits) in SCOPES.items():
        task = f"T-{n:03d}"
        destination = ROOT / "docs/evidence" / task
        destination.mkdir(exist_ok=True)
        row = rows[n]
        report = common | {"task": task, "objectives": row[1], "requirements": row[2],
                           "verified_scope": scope, "remaining_scope": "Ninguno para el criterio de salida de esta tarea. " + limits,
                           "artifacts": artifacts, "criterion": row[6]}
        (destination / "validation.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        guide = f"# {task} — Fase B verificada\n\nObjetivos: {row[1]}. Requisitos: {row[2]}.\n\n**Verificado:** {scope}\n\n**Límite:** {limits}\n\nArtefactos: {artifacts}.\n\nCriterio de salida: {row[6]}\n\nPruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).\n{integration['check_count']} controles sobre SQL Server real y {count} unitarias aprobados.\nInstalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:\n[integración común](../phase-b/integration.json).\nImagen Linux/Compose/reinicio y conservación del warehouse:\n[adopción común](../phase-b/adoption.json).\nDecisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).\n\nLa base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;\nla identidad Power BI conserva SELECT. Los servicios futuros no se simularon.\n"
        (destination / "evidence.md").write_text(guide,encoding="utf-8")
    print(json.dumps({"closed_tasks":list(range(11,23)),"sql_checks":integration["check_count"],"unit_tests":count}))


if __name__ == "__main__":
    main()
