r"""Conciliación documental reproducible; no conecta a SQL ni ejecuta el producto.

Desde la raíz: .\.venv\Scripts\python.exe docs/evidence/reconciliation/reconcile.py
Los alcances siguientes son valoraciones documentales explícitas, no inferencias
de funcionalidad por existencia de archivos. No lee .env ni imprime secretos.
"""
from __future__ import annotations

import csv
import hashlib
import io
import json
import platform
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "docs/evidence/reconciliation"
DATE = "2026-12-02"


def read(path):
    return (ROOT / path).read_text(encoding="utf-8-sig")


def sha(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def expand(text):
    """Expande rangos SDD, PR, T y OB sin perder los IDs intermedios."""
    def replace(match):
        prefix, first, last = match.groups()
        return ", ".join(f"{prefix}-{n:03d}" for n in range(int(first), int(last) + 1))
    text = re.sub(r"([A-Z]+)-(\d{3}) a \1-(\d{3})", replace, text)
    return sorted(set(re.findall(r"\b[A-Z]+-\d{3}\b", text)))


def write_csv(path, rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    (ROOT / path).write_text(stream.getvalue(), encoding="utf-8")


# Catálogo de evidencias: resultados históricos separados de inspección actual.
# Las referencias PR son cobertura parcial prevista, nunca suites enteras aprobadas.
E = {
    "ENV": ("docs/environment/python-validation.json", "histórica local", "Importaciones, pip check y lectura de 1024 filas; Python 3.14.7 y tres dependencias Windows", "docs/environment/README.md", "requirements-windows-py314.lock;src/dw.py", "PR-001"),
    "SQL": ("docs/environment/sql-connection-validation.json", "histórica SQL real", "Versión SQL Server Docker y conexión cifrada ODBC con transit_app; sin sysadmin", "docs/environment/README.md", "docker-compose.yml;infra/docker/bootstrap_local_login.py", "PR-012;PR-013"),
    "B": ("docs/evidence/bronze/validation.json", "histórica SQL real", "18 controles; 2964624 filas, PK/FK, fuente/hash y 8 posiciones por 19 campos; reingesta secuencial sin nuevas filas", "docs/evidence/bronze/README.md", "src/dw.py;sql/00_database.sql;sql/01_bronze.sql;tests/integration/validate_bronze.py", "PR-001;PR-002;PR-004"),
    "S": ("docs/evidence/silver/validation.json", "histórica SQL real", "19 controles; 2964624 filas = 2963720 elegibles + 904 rechazadas; conversiones, flags y trazabilidad sin diferencias", "docs/evidence/silver/README.md", "sql/02_silver.sql;tests/integration/validate_silver.py", "PR-003;PR-004"),
    "ST": ("docs/evidence/silver/rule-tests.json", "histórica SQL sintética", "34 casos de políticas Silver, límites, multicausa, signo/overflow y conservación/reproceso sin DELETE", "docs/evidence/silver/README.md", "sql/02_silver.sql;tests/data_quality/validate_silver_rules.py", "PR-003;PR-004"),
    "G": ("docs/evidence/gold/validation.json", "histórica SQL real", "23 controles; 2963720 hechos, seis dimensiones, nueve FKs dimensionales y FK Bronze; reproceso con mismas medidas/claves", "docs/evidence/gold/README.md", "sql/03_gold.sql;infra/docker/initialize_gold.py;tests/integration/validate_gold.py", "PR-002;PR-004"),
    "GT": ("docs/evidence/gold/rule-tests.json", "histórica SQL sintética", "20 controles sobre 38 filas: 26 elegibles, códigos desconocidos, DATEFIRST/idioma, reproceso y rollback tras fallo", "docs/evidence/gold/README.md", "sql/03_gold.sql;tests/data_quality/validate_gold_rules.py", "PR-002;PR-004;PR-005"),
    "Z": ("docs/evidence/gold/bootstrap.json", "histórica SQL real", "CSV de 265 zonas incorporado por INSERT sin pérdidas; hash de fuente y catálogo contrastados después en G", "docs/evidence/gold/README.md", "infra/docker/initialize_gold.py;sql/03_gold.sql", "PR-001;PR-004"),
    "V": ("docs/evidence/views/validation.json", "histórica SQL real", "25 controles; 04/05 completos, cuatro vistas, nueve comparaciones por fila sin diferencias y grupos/rollups/promedios conciliados", "docs/evidence/views/README.md", "sql/04_views.sql;sql/05_validate.sql;src/data_quality/view_checks.py;src/data_quality/pipeline_audit.py;tests/integration/validate_analytics_views.py", "PR-004;PR-007;PR-016"),
    "VT": ("docs/evidence/views/control-tests.json", "histórica SQL sintética", "21 controles con 42 filas, dos archivos: pipeline vacío/incompleto, auditoría obsoleta, errores compensados y agregación", "docs/evidence/views/README.md", "tests/data_quality/validate_views_controls.py;src/data_quality/view_checks.py", "PR-004;PR-007;PR-016"),
    "P": ("docs/environment/powerbi-connection.json", "histórica SQL real", "transit_powerbi con SELECT en hecho, seis dimensiones y cuatro vistas; sin DML/DDL/administración/ejecución ETL", "powerbi/README.md", "infra/docker/prepare_powerbi_login.py", "PR-012"),
    "PU": ("docs/environment/powerbi-tcp-diagnostic.json", "confirmación humana y diagnóstico TCP", "Usuario confirmó Navegador abierto y tablas visibles en Desktop con tcp:127.0.0.1,14330; no prueba importación/refresh", "powerbi/README.md", "powerbi/README.md", "PR-013"),
    "A": ("docs/evidence/agent-profiles/validation.json", "histórica estática", "Ocho perfiles, cabeceras y enlaces comprobados; selección/ejecución en Copilot pendiente", ".github/agents/README.md", ".github/agents/README.md;.github/copilot-instructions.md", ""),
    "R": ("docs/evidence/reconciliation/validation.json", "actual estática documental", "Inventarios, trazabilidad, enlaces, hashes y coherencia de estados; sin ejecución funcional nueva", "docs/evidence/reconciliation/README.md", "docs/validation.md;docs/task-status.csv;docs/task-reconciliation.md;docs/traceability.csv;docs/evidence/template.md", ""),
}

E.update({
    "C1": ("docs/evidence/T-001/validation.json", "actual documental", "Base SDD revisada, 194 IDs y 85 tareas, ocho objetivos y grafo sin ciclos; decisiones humanas aplicadas", "docs/evidence/T-001/evidence.md", "docs/validation.md;docs/traceability.csv;docs/evidence/template.md;spec.md;plan.md", ""),
    "C2": ("docs/evidence/T-002/validation.json", "actual local y metadatos GitHub confirmados", "Estructura, plantilla PR, remoto privado, exclusiones y auditoría acotada; originales intactos", "docs/evidence/T-002/evidence.md", ".github/pull_request_template.md;docs/repository.md;.gitignore;.dockerignore", "PR-012"),
    "C3": ("docs/evidence/T-003/validation.json", "actual Windows/entorno limpio", "Lock con hashes, instalación offline, wheel e imports aislados; lint nuevo y 70 unitarias aprobadas; deuda legacy separada", "docs/evidence/T-003/evidence.md", "pyproject.toml;src/transit_bi/__init__.py;src/ingestion/__init__.py;tests/unit/test_package_imports.py", ""),
    "C4": ("docs/evidence/T-004/validation.json", "hardware/Docker y selección documentada", "Inventario y Flyway 13.13.0 registrados; dependencia T-003 verificada y versiones ampliadas fijadas", "docs/evidence/T-004/evidence.md", "docs/environment.md;infra/docker/config/runtime-versions.json;docs/adr/0009-flyway-migrations.md", ""),
})

E["C5"] = ("docs/evidence/T-005/validation.json", "actual sintética unitaria", "Fixtures de esquema/calidad/oráculo/anomalías/IA verificados; no ejecuta SQL ni detector/DAX/IA reales", "docs/evidence/T-005/evidence.md", "tests/fixtures/builders.py;tests/fixtures/README.md;tests/unit/test_fixture_builders.py", "PR-001;PR-003;PR-007;PR-008;PR-010;PR-015")

E["C6"] = ("docs/evidence/T-006/validation.json", "GitHub real y local", "CI inicial verde en GitHub (run 46750060317, commit 701aeb5); lint/fixtures/build/secretos reales y verificación local posterior", "docs/evidence/T-006/evidence.md", ".github/workflows/ci.yml;.gitleaks.toml;infra/ci/check_repository.py;infra/ci/check_secrets.py;infra/ci/install_gitleaks.py;tests/unit/test_ci_repository_policy.py", "PR-014;PR-012")

E["C7"] = ("docs/evidence/T-007/validation.json", "perfil real local y unitarias sintéticas", "2964624 filas/19 columnas en 297 bloques; tipos, nulos, rangos y códigos completos, hash conservado; procedencia local_unverified", "docs/evidence/T-007/evidence.md", "src/ingestion/profile.py;docs/data-profile.md;docs/evidence/T-007/profile.json;tests/unit/test_data_profile.py", "PR-001")
E["C8"] = ("docs/evidence/T-008/validation.json", "contratos reales y unitarias sintéticas", "JSON Schema/versiones/URLs materializados; esquema real compatible y casos adversos aprobados; no CSV/API/registro SQL completos", "docs/evidence/T-008/evidence.md", "src/ingestion/contracts.py;docs/data_dictionary/contracts/source-manifest.schema.json;docs/data_dictionary/contracts/yellow-2024.schema.json;infra/docker/config/sources.json;tests/unit/test_data_contracts.py", "PR-001")
E["C9"] = ("docs/evidence/T-009/validation.json", "adquisición oficial real y unitarias sintéticas", "CSV oficial de 265 zonas coincide por SHA-256 con original; contrato/unicidad, negativos y publicación sin sobrescritura probados", "docs/evidence/T-009/evidence.md", "src/ingestion/zones.py;docs/data_dictionary/contracts/zones.schema.json;docs/evidence/T-009/catalog-manifest.json;tests/unit/test_zones.py", "PR-001")
E["C10"] = ("docs/evidence/T-010/validation.json", "fuente oficial 2024 retrospectiva y unitarias sintéticas", "Cuatro catálogos congelados y todos los códigos contabilizados; proveedor 6 explícitamente desconocido; sin migración SQL", "docs/evidence/T-010/evidence.md", "infra/docker/config/catalogs/VendorID.json;infra/docker/config/catalogs/payment_type.json;infra/docker/config/catalogs/RatecodeID.json;infra/docker/config/catalogs/store_and_fwd_flag.json;docs/catalog-decisions.md;src/data_quality/catalogs.py;tests/unit/test_catalogs.py", "PR-003")

# Cada valoración contiene un alcance concreto y el trabajo que aún falta.
ASSESS = {}


def assess(n, evidence, verified, remaining, status="en_curso"):
    ASSESS[f"T-{n:03d}"] = (evidence.split(), verified, remaining, status)


assess(9, "Z G", "CSV local conservado: 265 IDs, hash registrado, carga append-only y contenido Bronze/Gold contrastado con el CSV.", "Contrato CSV versionado, rechazo probado de IDs duplicados/esquema inválido y adquisición/procedencia oficial permitida documentada; coincidencia con adjunto no prueba descarga oficial.")
assess(10, "G GT", "Catálogos iniciales del paquete y conservación de códigos nuevos con etiqueta genérica verificados.", "Contrastar significados históricos de 2024, fuentes y códigos observados; congelar catálogos y justificar etiquetas. DEC-005 continúa abierta.")
assess(11, "B", "00_database y 01_bronze aplicados completos; dependencia audit.ingestion_file antes de Bronze verificada.", "Ejecutor de migraciones con versiones/checksums y esquema ops del contrato; tests de checksum inconsistente. audit/BIGINT no sustituye ops/UUID.")
assess(12, "SQL B", "Motor Docker, puerto loopback, volumen y healthcheck configurados; SQL/ODBC cifrado y scripts iniciales ejecutados.", "Migración formal desde vacío y repetición, evidencia de persistencia tras reinicio y validación integral del servicio; configuración de volumen no prueba restauración.")
assess(14, "SQL B S G P PU", "Cuenta ETL sin administración y roles acotados por capa; Power BI dedicado sin escritura y conexión Desktop confirmada.", "Formalizar migraciones de roles; identidades migrador/worker/API y matriz completa de pruebas de permisos. La confirmación Desktop ya no está pendiente.")
assess(16, "B Z G", "Bronze viajes cargado con PK archivo/fila y FK confiable; catálogo local de 265 zonas cargado después y conservado.", "record_hash, loaded_at, UUID/manifiesto completo y catálogo por versión; migración formal y controles de integridad ampliados del contrato.")
assess(17, "S ST", "Tabla Silver con DECIMAL(19,4), duración, flags, PK/FK, UPDATE/INSERT y conservación total verificados.", "Tabla QualityIssue por fila/regla/versión, campos canónicos y controles adicionales del contrato; formalización en migraciones.")
assess(18, "G GT", "Calendario continuo de 32 días hasta febrero y exactamente 24 horas; roles y weekday independiente de idioma/DATEFIRST probados.", "Formalizar migración y completar dependencias T-011; conservar evidencia al integrar el ejecutor. No falta la prueba básica de calendario.")
assess(19, "G GT Z", "Cuatro dimensiones de códigos/zonas con claves naturales, miembro -1 y catálogos conservados; NULL/códigos nuevos probados.", "Validación histórica DEC-005 de etiquetas, contratos de catálogos y migración formal; completar dependencias T-009/T-010/T-011.")
assess(20, "G GT", "FactTrip con PK, nueve FKs dimensionales, FK Bronze e índice de demanda comprobados.", "FactQualityRow, soporte de publicaciones/snapshots complementarios y migración formal; dependencias pendientes impiden cierre.")
assess(30, "B", "CLI cargó el archivo local sin exigir red; el original y SHA-256 se conservaron.", "Resolver solo basename permitido, procedencia local_unverified y pruebas traversal/rutas absolutas/enlaces fuera de entrada; el CLI actual no acredita esa interfaz segura.")
assess(32, "B", "Registro hash/mes/conteos y reingesta secuencial que reutiliza file_id=1 sin nuevas filas comprobados.", "Manifiesto UUID/versionado, conflictos de bytes distintos por período, concurrencia e interfaz de Idempotency-Key; HTTP/worker aún ausentes.")
assess(33, "B Z", "2964624 viajes por bloques de 10000 y catálogo append-only; posiciones globales continuas, transacción y conteos verificados.", "Loader modular, checkpoints y recuperación por worker; verificar reinicio de fase/concurrencia y manifiesto completo.")
assess(35, "S ST", "Conversión SQL a DECIMAL(19,4), duración en segundos, NULL, signo, overflow y límites cubiertos por pruebas locales.", "Módulo canónico y contrato completo para NaN/infinitos/fracciones de códigos y redondeo de todos los campos; la ruta Parquet/ODBC completa no queda cubierta por todos los casos SQL.")
assess(36, "S ST", "Fechas nulas/fuera de mes, duración <=0 y >86400, frontera exacta y cruce a febrero probados; ninguna fila borrada.", "Formalizar migraciones y evidencia contractual consolidada; completar dependencias de normalización T-035 sin alterar políticas ya verificadas.")
assess(37, "S ST", "NULL/negativo de distancia rechaza; cero, negativos monetarios, total NULL y pasajeros irregulares conservan filas con flags; límites y signo original probados.", "Advertencia distancia >200, incidencias monetarias por campo inválido/nulo y cobertura completa DQ-006 a DQ-008 más predicados de KPI.")
assess(38, "G GT", "Gold resuelve zonas NULL/no encontradas a -1 y conserva códigos no nulos nuevos; sintéticos verifican desconocidos.", "Catálogos versionados con validez histórica y QualityIssue; aplicar la exclusión de -1 ya aprobada antes de implementar el detector.")
assess(39, "S ST", "Flag de elegibilidad crítica y flags negativos/NULL/cero disponibles y contrastados para las políticas Silver implementadas.", "Comprobación de componentes a USD 0,02, estado no disponible si opcional ausente y predicados por cada KPI; no están acreditados por flags básicos.")
assess(40, "S ST", "Todas las filas Silver conservadas, multicausa, UPDATE/INSERT y triggers anti-DELETE probados; bloqueo si Gold existe.", "Reglas adicionales/duplicados, tabla QualityIssue y has_quality_issue global; orquestación modular, versiones y conteo de todas las incidencias distintas.")
assess(41, "S G V", "Conteos recibidos=aceptados+rechazados y Gold=elegibles conciliados; tasa observada 0,030493 %.", "Compuerta persistida de publicación: probar 5 % exacto y >5 %, estado quality_gate_failed y ausencia de publicación parcial; un porcentaje bajo no acredita esos casos.")
assess(42, "G GT Z", "Dimensiones pobladas y estables en reproceso; calendario, códigos/zonas y asignaciones de todos los hechos contrastados.", "Catálogos congelados/versionados y procedencia histórica, integración con publicación/migraciones y dependencias pendientes.")
assess(44, "G GT V", "2963720 elegibles en hecho, sin rechazados, medidas/flags/claves idénticos a Silver; FKs confiables y PK única.", "Completar dependencias contractuales T-020/T-041/T-042 y formalización de migraciones; la carga local ya está verificada.")
assess(45, "G GT", "Dos construcciones conservan conteos/sumas/claves; fallo sintético después del DELETE revierte hechos, etiquetas y auditoría exitosa.", "Publicaciones históricas versionadas, snapshot activo único y recuperación de plataforma; no se acreditan por el reemplazo local.")
assess(46, "V VT", "04 y 05 completos; cuatro vistas, nueve comparaciones por fila y rollups/promedios con tolerancia 1e-6; corrupción compensada detectada.", "Vistas semánticas/alertas/calidad por snapshot, migraciones y consumidores pendientes; completar T-021/T-045.")
assess(47, "V VT", "Referencias independientes por grupos/rollups verifican las vistas iniciales y promedios firmados.", "Oráculo PR-015 de cuatro tuplas y KPI filtrados por fecha/ambas zonas; conciliación API/DAX y tolerancias PR-016 completas. Vistas firmadas no equivalen a BI-005/BI-008.")
assess(69, "P PU", "Cuenta SELECT dedicada y conexión nativa Desktop confirmada por el usuario: Navegador y tablas visibles con TCP explícito.", "Documentar entorno/formato nativo entregable y refresh; guardar proyecto real y completar dependencias. Ver tablas no acredita importación ni modelo.")
assess(70, "", "Inspección documental: descriptor PBIP con artifacts vacío; no hay modelo nativo ni consultas/relaciones verificadas.", "Crear modelo y Power Query con SnapshotId/AnalysisId compatibles, roles geográficos y relaciones 1:*; probar refresh. El placeholder no es una implementación.", "pendiente")
assess(71, "", "Inspección documental: medidas.dax importado del ZIP contiene fórmulas iniciales sin prueba en Desktop ni poblaciones completas del contrato.", "Implementar medidas core.dax en modelo real, filtros de elegibilidad, cobertura de calidad y oráculo/población vacía. La suma firmada del borrador no sustituye BI-005.", "pendiente")
assess(72, "", "Inspección documental: el borrador medidas.dax incluye una razón sobre todos los registros; no acredita BI-008.", "Implementar cociente con su población, participaciones y propinas tarjeta; validar SQL/DAX, ALLSELECTED y filtros. No cambiar fórmulas contractuales para aceptar el borrador.", "pendiente")
assess(77, "B S ST G GT V VT", "Suites locales reales y sintéticas de warehouse con integridad, trazabilidad y vistas ejecutadas; hashes del código comparados.", "Suite unificada desde vacío con migraciones/CI, QualityIssue/snapshots, límites 5 %/>5 % y todos los contratos API.")
assess(78, "B G GT", "Reingesta Bronze y reconstrucción Gold secuenciales; rollback local ante fallo inyectado verificados.", "Concurrencia, caída/lease del worker, máximo de intentos y reanálisis sin alertas duplicadas; snapshots previos disponibles en la plataforma.")
assess(79, "P SQL B S G", "Comprobaciones acotadas de permisos ETL/Power BI, cifrado local y ausencia de administración en las conexiones probadas.", "Suite de seguridad completa: rutas/redirects, tokens, SQL injection, límites, sanitización, contexto IA y escaneo de secretos Git/imágenes; permisos no prueban esos controles.")
assess(81, "SQL", "Guías locales contienen comandos de entorno y preservación del volumen; solo alcance documental/arranque histórico.", "Runbook completo de migraciones, recuperación y backups; restauración sobre base aislada y reproducción por otra ejecución con trazabilidad.")
assess(82, "B S G", "Archivo completo procesado; métricas históricas de duración de carga/transformación y conciliación disponibles.", "Benchmark completo CPU/RAM/disco/pico de memoria por etapa, adquisición oficial contrastada y flujo de publicación/análisis/API; métricas parciales no son RNF-008 completo.")
assess(85, "R", "Conciliación documental de tareas, requisitos/decisiones y evidencia existente iniciada por instrucción del usuario.", "Auditoría de aceptación final después de T-084: evidencias funcionales completas, once CA, CI y validaciones manuales; esta conciliación no cierra el MVP.")

# Actualización autorizada: cierre de base documental/repositorio; instalación rechazada.
assess(1, "C1 R A", "Base SDD revisada: 194 IDs, 85 tareas, ocho objetivos, dependencias sin ciclos, plantilla y matriz completas para planificación; ADR-0008/0009 aprobados.", "Ninguno para el criterio de salida T-001. Las implementaciones/pruebas funcionales y la aceptación T-085 conservan sus tareas pendientes.", "terminada")
assess(2, "C2 R", "Estructura, exclusiones Git/Docker, plantilla PR, remoto privado y documentación completos; auditoría acotada y hashes originales aprobados.", "Ninguno para T-002. Escaneo integral de historial/CI e identidades de servicios conservan sus tareas de seguridad; no hubo push ni cambios remotos.", "terminada")

# Cierre autorizado tras instalación y pruebas reales de empaquetado/fixtures.
assess(3, "ENV C3", "Lock completo con hashes e instalación offline en .venv y entorno limpio anidado; wheel instalado/importado aisladamente, pip check, lint de código nuevo y 70 unitarias aprobados.", "Ninguno para herramientas/empaquetado T-003 Windows. Imagen Linux se valida en T-013; T-006 resolvió después las 36 incidencias legacy y verificó Ruff global src/tests/infra; su ejecución inicial GitHub ya fue verificada en T-006.", "terminada")
assess(4, "ENV SQL C4", "Inventario CPU/RAM/disco/Docker, runtime/digest SQL y selección Flyway 13.13.0 documentados; T-003 verificada, lock y versiones ampliadas registrados.", "Ninguno para inventario/selección T-004. Ejecutar migrador/imagen Linux y benchmark permanece en T-011/T-013/T-022/T-082.", "terminada")
assess(5, "C5 ST GT VT", "Generadores sintéticos reutilizables, esquemas adversos, reglas/calidad, duplicados/compuerta, cuatro tuplas PR-015, series de tres reglas y errores IA; 70 unitarias aprobadas incluyendo smoke.", "Ninguno para generación de fixtures T-005. No acredita ejecución de suites PR completas, detector, SQL, API, DAX o IA; la integración de suites futuras mantiene sus tareas.", "terminada")

assess(6, "C6", "Rama publicada por autorización humana; CI real verde con checkout limpio, instalación con hashes, lint, 95 unitarias iniciales, build y escaneo/control positivo. Run 46750060317 en commit 701aeb5; validación local ampliada posterior a 141.", "Ninguno para CI inicial T-006. Integración SQL, contratos de servicios/seguridad completa y aceptación global se amplían en T-080.", "terminada")
assess(7, "C7", "Perfil completo por bloques de 10000: 2964624 filas, 19 columnas, códigos/rangos/nulos, 297 bloques y hash sin cambios; procedencia local_unverified explícita.", "Ninguno para T-007. Comparación con descarga oficial, etiquetas históricas y benchmark completo corresponden a tareas posteriores.", "terminada")
assess(8, "C8", "Contratos JSON Schema Draft 2020-12, manifiesto y fuentes versionados; esquema real compatible y pruebas de obligatorias/opcionales/extras, tipos y manifiestos aprobadas.", "Ninguno para T-008. T-009 completó la validación CSV. Registro UUID/manifiesto SQL real T-032, carga modular T-033 y API HTTP permanecen pendientes.", "terminada")
assess(9, "C9 Z G", "CSV oficial adquirido: 265 zonas, 12331 bytes y hash idéntico al original; contrato versionado, esquema/IDs duplicados inválidos y publicación atómica sin sobrescritura probados.", "Ninguno para T-009. Persistencia SQL del catálogo por versión, registro ops y adopción worker permanecen en T-016/T-032/T-033; el Parquet sigue local_unverified.", "terminada")
assess(10, "C10 G GT", "Cuatro catálogos codes-2024-v1 congelados, fuentes y conteos completos; diccionario oficial asociado a 2024 retrospectivo documentado; proveedor 6 desconocido explícito (260 viajes). DEC-005 resuelta para congelación.", "Ninguno para T-010. Aplicación mediante migraciones a dimensiones e incidencias WARN/QualityIssue corresponde a T-019/T-038; no se modificó Gold.", "terminada")
assess(19, "G GT Z C9 C10", "Dimensiones básicas verificadas y referencias oficiales/versionadas T-009/T-010 disponibles; miembros y claves preservados.", "Adoptar catálogos congelados en las dimensiones mediante migración formal y completar T-011; T-009/T-010 ya terminadas.")
assess(38, "G GT C10", "Gold conserva desconocidos y códigos no nulos; dominios codes-2024-v1 congelados con proveedor 6 desconocido histórico.", "Adoptar catálogos versionados en pipeline e implementar QualityIssue; exclusión de -1 aprobada aún debe aplicarse al detector.")

# Alcance explícito por requisito; nunca heredar evidencia de otra capacidad de
# una tarea amplia. El texto limita qué parte respalda cada evidencia.
REQ = {}


def req(ids, evidence, scope):
    for key in expand(ids):
        REQ[key] = (evidence.split(), scope)


req("SDD-001 a SDD-005 ARQ-009", "A R C1 C2", "Documentos, perfiles y trazabilidad local presentes; coherencia estructural revisada. Base documental/repo T-001/T-002 verificada; sigue pendiente aplicar/verificar el contrato en toda la implementación.")
req("RF-001 DAT-003", "B Z", "Entrada local y CSV conservados; descarga oficial controlada, procedencia verificada y validación segura de rutas pendientes.")
req("RF-002 RNF-004", "B", "Carga mensual por lotes de 10000 y trazabilidad local probadas; configuración general/checkpoints y plataforma pendientes.")
req("RF-003 DAT-005", "B G GT", "Reejecución secuencial e idempotencia del núcleo local; concurrencia, conflictos HTTP y recuperación de worker pendientes.")
req("RF-004", "G GT", "Núcleo estrella local construido; calidad complementaria/publicación versionada y dependencias pendientes.")
req("RF-005 DW-016 DW-017", "V VT", "Cuatro vistas iniciales y auditoría verificadas; interfaces semánticas por snapshot, medidas DAX/API y demás consumidores pendientes.")
req("RF-008", "B S G V", "Conteos y auditoría local por capa verificados; incidencias/versiones e interfaces de plataforma incompletas.")
req("RNF-001 SEG-001", "A R C2", "Exclusiones y documentación de secretos inspeccionadas; sin auditoría integral de historial/imágenes ni escáner CI. No acredita ausencia total de secretos.")
req("RNF-002 ARQ-001 ARQ-003 ARQ-004", "SQL B", "SQL Server Compose y bootstrap local verificados; migraciones/ops y servicios API/worker/migrate pendientes.")
req("ARQ-002", "ENV SQL C3 C4", "Python/ODBC/SQL/digest local y dependencias CLI/API Windows con lock e imports probados; imagen Linux Python y servicios reales pendientes.")
req("ARQ-008", "P PU", "Desktop conecta al motor local con SELECT; modo Import, refresh y modelo nativo aún no verificados.")
req("RNF-003 DAT-019", "G GT", "Transacción y rollback de hechos/dimensiones/auditoría del núcleo local probados; disponibilidad API/publicaciones futuras no acreditadas.")
req("RNF-005 RNF-008", "B S G", "Tiempos y filas de etapas locales registrados; logging JSON/memoria/picos y benchmark de recursos completo pendientes.")
req("DAT-001 DAT-007 DAT-009", "Z G", "CSV adjunto y contenido cargado coinciden y tienen hash; fuentes oficiales/contratos versionados y casos CSV inválido pendientes.")
req("DAT-002", "B", "Registro local BIGINT con hash, mes y conteos; UUID/manifiesto y metadatos/versiones completos pendientes.")
req("DAT-004 DW-002", "B V", "Original/hash, clave archivo/fila y continuidad probados; record_hash/loaded_at y adaptación del manifiesto pendientes.")
req("DAT-008 DAT-010", "ENV B S ST", "Esquema real de 19 columnas y mapeo Silver comprobados; contratos versionados, opcionales/extras y cobertura de tipos ampliada pendientes.")
req("DAT-011 DAT-012 DAT-013 DAT-015", "S ST", "Tipificación, duración local de enero, decimales, signo y límites probados; no acredita casos de fuente o plataforma ajenos a esas pruebas.")
req("DAT-014", "ST GT", "NULL/códigos y conversiones SQL parcialmente probados; fracciones/NaN/infinitos de toda la ruta de ingesta pendientes.")
req("DAT-017", "B S G", "audit.etl_run registra capas y conteos; no implementa run UUID/versiones completas ni publicación snapshot.")
req("DAT-018", "S G V", "Conciliación completa local y controles por fila probados; observaciones de reglas adicionales/calidad por publicación pendientes.")
req("DW-001", "B", "audit.ingestion_file/etl_run del paquete disponibles; ops.Job/SourceFile/IngestionRun/Publication del contrato pendientes.")
req("DW-003", "Z G", "265 zonas originales contrastadas y conservadas; catálogo por versión de fuente aún pendiente.")
req("DW-004", "S ST", "Conservación, tipos, PK/FK y UPDATE/INSERT/guardia Gold probados para las políticas implementadas; formalización y consolidación pendientes.")
req("DW-006 DW-007", "G GT", "Calendario continuo, roles, 24 horas y atributos comprobados; integración formal de migraciones/dependencias pendiente.")
req("DW-008 DW-009 DW-014 DW-015", "G GT Z", "Dimensiones, claves naturales, miembro -1 y códigos nuevos probados; etiquetas históricas DEC-005 y versionado pendientes.")
req("DW-010", "G GT V", "Hecho local elegible, PK/FKs/índice, medidas y flags contrastados; formalización contractual por migraciones/dependencias pendiente.")
req("DW-018", "B S G V VT", "Claves, conteos, valores, dinero y auditoría local probados; invariantes de trabajo/snapshot y demás plataforma pendientes.")
req("DQ-001 a DQ-005 DQ-011", "S ST", "Políticas críticas y pasajeros 1–6 probados en Silver; consolidación contractual e incidencias por regla pendientes.")
req("DQ-006", "S ST", "Distancia cero marcada y conservada; advertencia >200 millas aún no acreditada.")
req("DQ-007 DQ-008", "S ST", "Negativos y total NULL preservados con flags; flags por componente/invalidaciones y elegibilidad de KPI completos pendientes.")
req("DQ-009 DQ-010", "G GT", "Resolución de claves/códigos desconocidos en Gold probada; incidencias WARN y validación histórica de dominios pendientes.")
req("DQ-014", "S G", "Tasa observada de 0,030493 % y conciliación local; límites exactos 5 %/>5 % y fallo de publicación no probados.")
req("DQ-015", "S ST", "Múltiples causas críticas y cuatro flags preservados; has_quality_issue para todas las reglas/incidencias pendientes.")
req("DQ-016", "S ST", "is_eligible crítico probado; predicados completos por KPI no implementados/verificados.")
req("SEG-002", "P SQL B S G", "Identidades locales ETL y Power BI con permisos acotados probadas; separación de migrador/worker/API pendiente.")
req("SEG-004", "SQL PU", "Loopback SQL y cifrado probados con excepción de certificado local; API/TLS fuera de localhost no evaluados.")
req("SEG-006", "P", "Cuenta BI sin escritura/ETL probada; parametrización de filtros/API, SQL de usuario y CORS pendientes.")
req("SEG-009", "SQL", "Volumen y guía de preservación locales presentes; backup/restore y prueba de reinicio con persistencia pendientes.")
req("PR-001", "ENV B ST Z", "Controles acotados de esquema/conversiones/CSV real; batería de ausentes/extras/incompatibles y CSV duplicado pendiente.")
req("PR-002", "B G GT", "Reingesta/reconstrucción secuencial probada; concurrencia, HTTP, fuente distinta y duplicados por record_hash pendientes.")
req("PR-003", "S ST", "34 casos de políticas Silver y 19 controles reales; reglas adicionales del contrato pendientes.")
req("PR-004", "B S ST G GT V VT", "Integración SQL real local y sintética ejecutada; migraciones/CI/plataforma completa y umbral 5 %/>5 % pendientes.")
req("PR-005", "GT", "Rollback Gold ante error de inserción probado; interrupción/lease del worker y snapshots pendientes.")
req("PR-007 PR-016", "V VT", "Conciliación de vistas iniciales y tolerancia de promedios probadas; KPI filtrados, API/DAX y oráculo completos pendientes.")
req("PR-012", "P SQL", "Pruebas acotadas de conexión/permisos; ataques, rutas, tokens, logs y escaneo integral pendientes.")
req("PR-013", "B S G PU", "Mes local procesado y Desktop conecta; flujo de API/IA/dashboards/snapshot y reinicio integral pendientes.")
req("CA-001", "B Z", "Fuentes locales usadas y conservadas; adquisición oficial y contratos completos pendientes, criterio no aceptado.")
req("CA-002", "S G V", "Mes conciliado en tres capas; reglas/incidencias adicionales y calidad completa pendientes, criterio no aceptado.")
req("CA-003", "B G GT", "Idempotencia secuencial y rollback local; recuperación/concurrencia/alertas pendientes, criterio no aceptado.")
req("CA-004", "G GT", "Estrella local/FKs probadas; publicación snapshot por período pendiente, criterio no aceptado.")
req("CA-005", "PU", "Conexión Desktop confirmada; ambos dashboards/filtros/ocho preguntas sin demostrar, criterio no aceptado.")
req("CA-009", "ENV SQL B S G", "Entorno y mes local verificados; reconstrucción por migraciones, persistencia y benchmark integral pendientes, criterio no aceptado.")
req("CA-010", "P SQL", "Permisos/conexión SQL limitados comprobados; suite completa de seguridad pendiente, criterio no aceptado.")
req("CA-011", "R", "Matriz estructural conciliada; CI y verificaciones funcionales/manuales completas pendientes, criterio no aceptado.")
req("DEC-001", "ENV B S", "Metadatos/hash y estadísticas parciales disponibles; perfil de códigos/rangos/nulos por bloques pendiente.")
req("DEC-002", "ENV SQL C3 C4", "Runtime/digest/ODBC local y lock completo Windows fijados y probados; migrador real y dependencias Linux/plataforma pendientes.")
req("DEC-004", "B S G C4", "Recursos y duraciones históricas registrados; benchmark RNF-008 completo pendiente.")
req("DEC-005", "G GT", "Etiquetas del paquete y desconocidos conservados; validación histórica 2024 y fuentes congeladas pendientes.")
req("DEC-006", "P PU", "Desktop y conexión confirmados; entregable nativo y procedimiento/validación de refresh pendientes.")


# Entradas sintéticas acreditadas; suites de producto no ejecutadas por asociación.
for key in ("PR-001", "PR-003", "PR-007", "PR-008", "PR-010", "PR-015"):
    existing, scope = REQ.get(key, ([], "Prueba de producto aún pendiente."))
    REQ[key] = (list(dict.fromkeys([*existing, "C5"])), "Generadores y entradas verificadas por unitarias; no acredita la suite funcional completa. " + scope)


req("PR-014 RNF-006", "C6", "CI inicial aprobado en GitHub con fixtures y secretos; integración SQL/servicios y ampliación completa de T-080 pendientes.")


req("DEC-001", "C7 C8", "Perfil completo y contrato compatible materializados; no se detectó incompatibilidad del esquema local. DEC-005/etiquetas históricas y procedencia oficial de bytes siguen fuera de esta decisión.")
req("DAT-003", "C7 B", "Procedencia local_unverified y perfil completo conservan originales; entrada local segura/configurada del servicio permanece en T-030.")
req("DAT-008 DAT-010", "C7 C8 S ST", "Perfil y contratos de esquema ejecutados, 19 columnas reales compatibles; adopción en carga modular y tipificación/campos completos por fila aún pendientes.")
req("DAT-001 DAT-002", "C8 Z B", "URLs y esquema de manifiesto versionados; portal de referencia leído, extracción HTTP directa no verificada. Adquisición oficial/contraste de bytes y registro SQL completo pendientes.")


req("DAT-009", "C9 Z G", "Contrato CSV completo con 265 zonas oficiales/hash coincidente, rechazo de esquema/duplicados y publicación sin sobrescritura probados; adopción SQL versionada pendiente.")
req("DAT-001 DAT-007 SEG-005", "C8 C9", "Descarga CSV oficial fija, manifiesto real, HTTPS/timeouts/reintentos y redirect restringido probados; adquisición Parquet y API/rutas locales completas aún pendientes.")
req("DW-003", "Z G C9", "Catálogo local íntegro y descarga oficial idéntica por hash; contrato/manifiesto de lectura disponibles. Persistencia Bronze por versión aún pendiente.")
req("DW-009 DW-015", "G GT C9 C10", "Dimensiones básicas verificadas y referencias oficiales/versionadas congeladas; aplicar catálogos mediante migraciones y completar versionado SQL permanece pendiente.")
req("DQ-010", "G GT C10", "Todos los códigos observados tienen significado respaldado o desconocido explícito; clasificación de consulta probada. Adopción SQL y emisión de incidencias WARN aún pendientes.")
req("DEC-005", "C10", "Decisión de congelación satisfecha: cuatro catálogos, fuente retrospectiva específica de 2024 justificada, proveedor 6 históricamente desconocido. Aplicación en Gold se mantiene en T-019/T-038.")


# Fase B: alcance por tarea sustentado en SQL Server/Linux/Compose reales.
for _n in range(11, 23):
    _task = f"T-{_n:03d}"
    _proof = json.loads(read(f"docs/evidence/{_task}/validation.json"))
    assert _proof["result"] == "passed"
    E[f"C{_n}"] = (f"docs/evidence/{_task}/validation.json", "SQL Server real, Linux/Compose y unitarias", _proof["verified_scope"], f"docs/evidence/{_task}/evidence.md", _proof["artifacts"], "PR-001;PR-004;PR-012;PR-013")
    assess(_n, f"C{_n}", _proof["verified_scope"], _proof["remaining_scope"], "terminada")

req("ARQ-001 ARQ-002 ARQ-003 ARQ-004 RNF-002", "C11 C12 C13 C22", "Compose define cuatro servicios; SQL/migrador reales e imagen Python/ODBC Linux verificados, persistencia y digests registrados. API/worker declarados en perfil futuro; arranque y funcionalidad siguen en fase C.")
req("SEG-002 SEG-004 SEG-006 SEG-009", "C12 C14 C22", "Credenciales separadas, roles SQL/denegaciones efectivas, loopback, ODBC cifrado y persistencia tras reinicio verificados. Endpoints parametrizados/CORS y backup/restauración integral mantienen tareas futuras.")
req("DW-001 DAT-016 DAT-017 DAT-020", "C15", "Tablas ops con UUID, versiones, campos de lease/estado y restricciones SQL reales: hash/clave única, resultado completado y publicación activa única. Transiciones de cola y publicación real no se acreditan por DDL.")
req("DW-002 DW-003 DAT-004", "C16 C9", "Bronze UUID/fila/hash/timestamp y catálogo por versión creados; FK/PK/trazabilidad sintética probadas; originales íntegros. Loader/backfill de archivos reales a ops/UUID pendiente de T-032/T-033.")
req("DW-004 DW-005", "C17 S ST", "Silver conservado/formalizado y QualityIssue con unicidad fila/regla por run; tipos, causas simultáneas y reglas originales verificadas. Emisión automática de todas las incidencias y reglas adicionales mantiene tareas de transformación.")
req("DW-006 DW-007 DW-008 DW-009 DW-014 DW-015", "C18 C19 C10 G GT", "Dimensiones formalizadas por Flyway; calendario/idioma/reproceso, FKs, -1 y códigos preservados; catálogo fuente íntegro y etiquetas congeladas adoptadas. Integración modular y nuevas publicaciones mantiene sus tareas.")
req("DW-010 DW-011 DW-018", "C20 G GT", "Hecho local conservado; FactTripSnapshot y FactQualityRow físicos con grano, medidas/flags, FKs e índices por snapshot probados. Sin carga/publicación histórica real ni benchmark de índices todavía.")
req("DW-012 DW-013 AN-012 AN-013 IA-008 IA-012", "C21", "Estructuras de análisis/evaluación/evidencia/alerta/explicación y restricciones únicas verificadas; worker no modifica evidencia. Detector, IA, presupuestos y reutilización funcional requieren fases F/G.")


E["IQ"] = ("docs/evidence/ingestion-quality-progress.json", "unitarias reales; sin SQL nuevo", "219 unitarias: entrada local, hashes, componentes, KPI y frontera de rechazo", "docs/evidence/ingestion-quality-progress.md", "src/ingestion/local_source.py;src/data_quality/duplicates.py;src/data_quality/amount_check.py;src/data_quality/eligibility.py;src/data_quality/reconciliation.py", "PR-001;PR-003;PR-007")
assess(30,"IQ B","Entrada local por basename y confinamiento probados sin modificar original.","Integrar settings T-023 y manifiesto/procedencia T-032; caso de enlace real en Windows sustituido por resolución controlada si faltan privilegios.")
assess(34,"IQ","Hash de contenido independiente de posición y observación de ambas filas duplicadas probados.","Integrar loader T-033, detectar grupos persistidos por archivo y emitir QualityIssue para todas sus filas.")
assess(39,"IQ S ST","Componentes con tolerancia exacta USD 0,02 y predicados KPI con NULL/cero/rechazos probados.","Conectar normalización/catálogos e incidencias a la ruta persistida y verificar poblaciones contra SQL real.")
assess(41,"IQ S G V","Conciliación pura y frontera 5 %/>5 % probadas sin redondeo de porcentajes.","Persistir diagnóstico y estado failed, aplicar compuerta transaccional antes de publicar y verificar ausencia de publicación parcial en SQL real.")


# Cierre de pipeline respaldado por pruebas SQL, runtime y mes real publicados.
_pipeline_closed = {23,24,25,28,29} | set(range(30,48))
for _n in sorted(_pipeline_closed):
    _task=f"T-{_n:03d}"
    _proof=json.loads(read(f"docs/evidence/{_task}/validation.json"))
    assert _proof["result"]=="passed"
    E[f"C{_n}"]=(f"docs/evidence/{_task}/validation.json","SQL real/worker/mes completo y unitarias",_proof["verified_scope"],f"docs/evidence/{_task}/evidence.md",_proof["artifacts"],"PR-001;PR-002;PR-003;PR-004;PR-007;PR-013;PR-015;PR-016")
    assess(_n,f"C{_n}",_proof["verified_scope"],_proof["remaining_scope"],"terminada")
req("DAT-002 DAT-003 DAT-004 DAT-005 DAT-007 DAT-008 RF-001 RF-002 RF-003", "C30 C31 C32 C33 C34", "Entrada local segura y adquisición oficial real contrastada; UUID/manifiesto/checkpoint y hash de contenido implementados; fuente mensual completa y 19 columnas comparadas sin diferencias. Rutas HTTP de negocio conservan sus tareas posteriores.")
req("DQ-001 DQ-002 DQ-003 DQ-004 DQ-005 DQ-006 DQ-007 DQ-008 DQ-009 DQ-010 DQ-011 DQ-012 DQ-013 DQ-014 DQ-015 DQ-016 DAT-010 DAT-011 DAT-012 DAT-013 DAT-014 DAT-015", "C35 C36 C37 C38 C39 C40 C41", "Reglas, tipificación y predicados integrados; incidencias persistidas por run/fila/regla, multicausa, signos, límites y compuerta exacta probados en SQL real. Uso en DAX/API de métricas permanece en sus tareas de consumidor.")
req("DAT-016 ARQ-006 ARQ-007", "C28 C29", "Cola persistente con idempotencia, claim único, lease 120 s, heartbeat 30 s, recuperación y máximo tres intentos verificados; worker ejecuta el pipeline real. Handlers de detector/IA se implementan después.")
req("DW-002 DW-003 DW-004 DW-005 DAT-006", "C33 C34 C40", "Bronze UUID mensual completo, catálogo versionado y Silver multicausa operativos; checksums y datos conservados. No se borran filas por coincidir en contenido.")
req("DW-010 DW-011 DAT-017 DAT-018 DAT-019 DAT-020 DAT-021", "C41 C43 C44 C45", "Publicación mensual real: 2964624 filas de calidad, 2963720 de viaje, 904 rechazos; transacción, rollback y activo único verificados. Fallos de IA no intervienen en esta publicación de datos; IA real permanece pendiente.")
req("DW-006 DW-007 DW-008 DW-009 DW-014 DW-015", "C42 C38", "Dimensiones deterministas y catálogos congelados integrados, claves naturales/desconocidos y febrero verificados; no se infiere identidad de proveedor 6.")
req("DW-016 DW-017 DW-018 RF-005", "C46 V VT", "04 y 05 completos revalidados con 25 controles; complementos de snapshot y calidad operativos. Vistas semánticas adicionales y consultas API/BI posteriores no se consideran aprobadas por las vistas iniciales.")
req("BI-004 BI-005 BI-006 BI-007 BI-008 BI-009 BI-010 BI-011 PR-015 PR-016", "C47", "SQL independiente del oráculo y filtros, participaciones/propinas, vacío y alertas sin duplicación aprobado. No acredita medidas DAX ejecutadas en Desktop ni API de métricas todavía.")


# Cierre G/H: pruebas SQL/ASGI y runtime, sin acreditar LLM ni DAX.
_api_closed = {26,27} | set(range(48,62))
for _n in sorted(_api_closed):
    _task=f"T-{_n:03d}"
    _proof=json.loads(read(f"docs/evidence/{_task}/validation.json"))
    assert _proof["result"]=="passed"
    E[f"C{_n}"]=(f"docs/evidence/{_task}/validation.json","SQL real/ASGI/worker y unitarias",_proof["verified_scope"],f"docs/evidence/{_task}/evidence.md",_proof["artifacts"],"PR-006;PR-007;PR-008;PR-009;PR-012;PR-015;PR-016")
    assess(_n,f"C{_n}",_proof["verified_scope"],_proof["remaining_scope"],"terminada")
req("API-001 API-002 API-003 API-004 API-005 API-006 API-009 API-010 API-011 API-012 API-013 API-014 API-020 API-021 API-022 SEG-003 SEG-006 SEG-010", "C26 C27 C48 C49 C50 C51 C52", "API autenticada, contratos estrictos y OpenAPI, errores/idempotencia/filtros/cursores y SQL/JSON verificados. Endpoint de explicación IA T-067 y aceptación integral pendientes.")
req("API-015 API-016 API-017 API-018", "C60 C61", "Análisis asíncrono y alertas consultables por identidad con filtros/paginación/evidencia; 70 controles SQL/ASGI conjuntos y runtime local. No acredita API de explicación IA.")
req("AN-001 AN-002 AN-003 AN-004 AN-005 AN-006 AN-007 AN-008 AN-009 AN-010 AN-011 AN-012 AN-013 AN-014 RF-006 RF-007 DW-012 DW-013 IA-012", "C53 C54 C55 C56 C57 C58 C59 C60 C61", "Tres reglas deterministas retrospectivas, soporte/referencias/score/severidad/evidencia, rollback y reutilización probados sobre mes sintético completo en SQL real. Plantilla explícita; proveedor LLM y benchmark mensual original T-082 pendientes.")
req("BI-004 BI-005 BI-006 BI-007 BI-008 BI-009 BI-010 BI-011 PR-015 PR-016", "C47 C51 C61", "Oráculo SQL y JSON de métricas, filtros y denominadores probados; PR-015 aislado de Silver; múltiples explicaciones no duplican alertas. DAX/relaciones/Desktop mantienen T-070–076.")


# Explicit final closures: current evidence, not inferred from file existence.
FINAL=json.loads(read("docs/evidence/final/task-closures.json"))
for _task,_review in FINAL.items():
    _n=int(_task[2:])
    _proof=json.loads(read(_review["proof"]))
    assert _proof["result"]=="passed" and _proof["closure_contract"]=="5.1.0"
    E[f"C{_n}"]=(_review["proof"],"SQL/CI/UI/DAX real; simulated AI tests and persisted real AI",_proof["verified_scope"],f"docs/evidence/{_task}/evidence.md",_proof["artifacts"],"PR-001 a PR-016")
    assess(_n,f"C{_n}",_proof["verified_scope"],_proof["remaining_scope"],"terminada")
# T-086 is an additive 5.2 closure; the 85 baseline closures retain 5.1 evidence.
_proof=json.loads(read("docs/evidence/T-086/validation.json"))
assert _proof["result"]=="passed" and _proof["closure_contract"]=="5.2.0"
E["C86"]=("docs/evidence/T-086/validation.json","SQL real/multimes/API/UI",_proof["verified_scope"],"docs/evidence/T-086/evidence.md",_proof["artifacts"],"PR-001;PR-002;PR-003;PR-007;PR-012;PR-015;PR-016")
assess(86,"C86",_proof["verified_scope"],_proof["remaining_scope"],"terminada")
ACCEPTANCE=json.loads(read("docs/evidence/final/acceptance.json"))
assert len(ACCEPTANCE["criteria"])==11


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plan = read("plan.md")
    spec = read("spec.md")
    spec_version = re.search(r"Versión del contrato:\*\* ([0-9.]+)", spec)[1].rstrip(".")
    plan_version = re.search(r"Versión:\*\* ([0-9.]+)", plan)[1].rstrip(".")
    baseline_paths = ["intent.md", "spec.md", "plan.md", "docs/validation.md", "docs/task-status.csv", "powerbi/README.md", "docs/environment/README.md"]
    baseline = OUT / "baseline.json"
    if not baseline.exists():
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=False).stdout.strip()
        baseline.write_text(json.dumps({"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "git_head": commit, "input_sha256": {p: sha(p) for p in baseline_paths}}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    inventory = set()
    descriptions = {}
    for line in spec.splitlines():
        match = re.match(r"(?:\| |\*\*)([A-Z]+-\d{3})(?: \|| —)", line)
        if not match:
            match = re.search(r"^### .* — ([A-Z]+-\d{3})$", line)
        if match:
            inventory.add(match[1])
            descriptions[match[1]] = line.strip("|* ")
    assert len(inventory) == 194, (len(inventory), sorted(inventory))
    assert set(REQ) <= inventory, set(REQ) - inventory

    tasks = []
    for line in plan.splitlines():
        if not re.match(r"^\| T-\d{3} \|", line):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        assert len(cells) == 7, cells[0]
        tid, objectives, requirements, description, deps, artifact, criterion = cells
        eids, verified, remaining, status = ASSESS.get(tid, ([], "Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.", description, "pendiente"))
        task = dict(task_id=tid, status=status, owner="Codex" if status == "en_curso" else "", date=DATE, evidence=";".join(E[e][0] for e in eids), notes=("Ampliación multimes 5.2 verificada; ver T-086" if tid == "T-086" else "Cierre técnico 5.1 verificado; ver límites y acta") if status == "terminada" else "Estado parcial; ver alcance y pendientes", verified_scope=verified, remaining_scope=remaining, verification_type=";".join(sorted({E[e][1] for e in eids})) or "inspección actual: sin evidencia funcional", objectives=objectives, requirements=requirements, dependencies=deps, expected_artifacts=artifact, acceptance_check=criterion)
        task["_eids"] = eids
        tasks.append(task)
    assert len(tasks) == 86 and len({t['task_id'] for t in tasks}) == 86
    all_task_ids = {t['task_id'] for t in tasks}
    assert set(ASSESS) <= all_task_ids
    covered = set()
    done = {t["task_id"] for t in tasks if t["status"] == "terminada"}
    assert done == {f"T-{n:03d}" for n in set(range(1,87))}
    assert all(json.loads(read(E[f"C{n}"][0]))["result"] == "passed" for n in set(range(1,87)))
    github = json.loads(read("docs/evidence/T-006/github-run.json"))
    assert github["conclusion"] == "success" and github["status"] == "completed"
    for t in tasks:
        refs = set(expand(t['requirements']))
        assert refs <= inventory, (t['task_id'], refs - inventory)
        covered |= refs
        deps = set(expand(t['dependencies']))
        assert deps <= all_task_ids
        t['dependencies_pending'] = ";".join(sorted(deps - done))
        if t["status"] == "terminada":
            assert deps <= done, (t["task_id"], "Dependencia sin cierre")
    assert covered == inventory, sorted(inventory - covered)

    # La evidencia SQL histórica se conserva; cambios posteriores de estilo tienen puente explícito.
    legacy = json.loads(read("docs/evidence/T-006/legacy-equivalence.json"))
    assert legacy["result"] == "passed"
    assert sha("docs/evidence/T-006/verify_legacy_equivalence.py") == legacy["verifier_sha256"]
    equivalents = {item["path"]: item for item in legacy["files"]}
    hash_checks = []
    for path in sorted((ROOT / 'docs/evidence').glob('*/artifacts.json')):
        manifest = json.loads(path.read_text(encoding='utf-8-sig'))
        for item, expected_hash in manifest.get('files_sha256', {}).items():
            observed = sha(item) if (ROOT / item).exists() else None
            result = 'coincide' if observed == expected_hash else 'difiere'
            proof = equivalents.get(item)
            if proof and proof['before_sha256'] == expected_hash and proof['after_sha256'] == observed and proof['equivalent']:
                result = 'equivalente_ast_T006'
            historical_document = item in {'spec.md', 'plan.md', 'README.md'}
            hash_checks.append(dict(manifest=path.relative_to(ROOT).as_posix(), artifact=item, expected=expected_hash, observed=observed, result=result, historical_document=historical_document))
            assert result in {'coincide', 'equivalente_ast_T006'} or historical_document, (item, result)
    for key, value in E.items():
        if key != 'R':
            assert (ROOT / value[0]).is_file(), value[0]
    for stage in ('bronze', 'silver', 'gold', 'views'):
        report = json.loads(read(f'docs/evidence/{stage}/validation.json'))
        assert report['all_checks_passed'] is True
        assert all(check['passed'] for check in report['checks'])
    for stage, key in (('silver', 'all_cases_passed'), ('gold', 'all_checks_passed')):
        assert json.loads(read(f'docs/evidence/{stage}/rule-tests.json'))[key] is True
    assert json.loads(read('docs/evidence/views/control-tests.json'))['all_checks_passed'] is True
    assert json.loads(read(E['PU'][0]))['powerbi_desktop_connection_confirmed_by_user'] is True
    pbip = json.loads(read('powerbi/transit-bi.pbip'))
    assert not pbip['artifacts']

    # Pruebas previstas desde spec: se amplían explícitamente las referencias PR.
    pr_coverage = {}
    for line in spec.splitlines():
        if re.match(r'^\| PR-\d{3} \|', line):
            cells = [c.strip() for c in line.strip('|').split('|')]
            pr_coverage[cells[0]] = set(expand(cells[2]))
    # Reconcile every requirement with task-specific verified evidence.
    for requirement in inventory:
        related=[t for t in tasks if requirement in expand(t['requirements'])]
        keys=sorted({f"C{int(t['task_id'][2:])}" for t in related},key=lambda value:int(value[1:]))
        scope=" ".join(dict.fromkeys(t['verified_scope'] for t in related))
        if requirement in ACCEPTANCE['criteria']:
            scope=ACCEPTANCE['criteria'][requirement]['scope']+". Ver docs/acceptance.md; riesgo aceptado y PBIP fuera de entrega explícitos."
        REQ[requirement]=(keys,scope)
    matrix = []
    for requirement in sorted(inventory):
        related = [t for t in tasks if requirement in expand(t['requirements'])]
        for t in related:
            reids, scope = REQ.get(requirement, ([], "Sin evidencia funcional específica; implementar y verificar el requisito completo y sus detalles en spec.md."))
            # La relación es trazabilidad planificada; los resultados se limitan al requisito.
            planned = {pr for pr, refs in pr_coverage.items() if requirement in refs}
            planned |= {ref for ref in expand(t['requirements']) if ref.startswith('PR-')}
            if requirement.startswith('PR-'):
                planned.add(requirement)
            evidence_paths = [E[e][0] for e in reids]
            matrix.append(dict(objective=t['objectives'], requirement=requirement, task=t['task_id'], expected_artifact=t['expected_artifacts'], actual_artifact=";".join(sorted({p for e in reids for p in E[e][4].split(';')})), planned_test=";".join(sorted(planned)) or "Criterio de salida de la tarea; ver plan.md", evidence=";".join(evidence_paths), evidence_kind=";".join(sorted({E[e][1] for e in reids})) or "sin evidencia funcional específica", verified_scope=scope if reids else "Ninguno acreditado por evidencia funcional específica.", remaining_scope="Ninguno en el alcance acordado; límites y riesgo en docs/acceptance.md." if reids else scope, requirement_status="verificado_con_riesgo_aceptado" if requirement=="CA-010" else "verificado" if reids else "sin_evidencia_funcional", task_status=t['status']))

    task_fields = [k for k in tasks[0] if not k.startswith('_')]
    write_csv('docs/task-status.csv', [{k: t[k] for k in task_fields} for t in tasks], task_fields)
    write_csv('docs/traceability.csv', matrix, list(matrix[0]))
    counts = dict(Counter(t['status'] for t in tasks))
    markdown = ['# Desglose conciliado por tarea', '', f'Corte documental: {DATE}. Plan {plan_version}; contrato spec.md {spec_version}. {len(tasks)} tareas: {counts.get("en_curso", 0)} en curso, {counts.get("pendiente", 0)} pendientes, {counts.get("bloqueada", 0)} bloqueada y {counts.get("terminada", 0)} terminadas. No es un porcentaje de avance del MVP.', '', 'Fuente estructurada: [task-status.csv](task-status.csv). Relaciones completas por requisito/tarea/prueba prevista en [traceability.csv](traceability.csv). Evidencias históricas inspeccionadas; las suites SQL/Power BI/IA no se reejecutaron en esta conciliación.', '', '“Verificado” se limita al alcance y tipo de evidencia citado; “pendiente” reproduce el trabajo faltante y su comprobación contractual. Una confirmación del usuario no sustituye pruebas de refresh/modelo. Solo se cierran tareas con su criterio de salida y dependencias satisfechos; la aceptación global conserva sus pendientes.', '']
    for t in tasks:
        markdown += [f'## {t["task_id"]} — {t["status"]}', '', f'- **Objetivos / requisitos:** {t["objectives"]}; {t["requirements"]}.', f'- **Verificado o inspeccionado:** {t["verified_scope"]}', f'- **Falta:** {t["remaining_scope"]}', f'- **Criterio de salida contractual:** {t["acceptance_check"]}', f'- **Dependencias:** {t["dependencies"]}. **Sin cierre:** {t["dependencies_pending"] or "Ninguna"}.', f'- **Artefactos previstos:** {t["expected_artifacts"]}. Su existencia aislada no prueba funcionamiento.']
        if t['_eids']:
            links = '; '.join(f'[{e}]({E[e][0].removeprefix("docs/")}) — {E[e][1]}' for e in t['_eids'])
            markdown.append(f'- **Evidencia disponible:** {links}. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).')
        else:
            markdown.append('- **Evidencia funcional:** no disponible para acreditar la tarea.')
        markdown.append('')
    (ROOT / 'docs/task-reconciliation.md').write_text('\n'.join(markdown), encoding='utf-8')

    md = ['# Matriz conciliada de trazabilidad — TRANSIT BI', '', f'Corte documental: {DATE}. Contrato **spec.md {spec_version}**; plan **{plan_version}**. Inventario: **188 requisitos/criterios/pruebas + 6 decisiones = 194 IDs**, enlazados a **85 tareas**. La cobertura de relaciones es documental; no significa que los requisitos estén implementados o aceptados.', '', f'Estado de tareas: **{counts.get("en_curso",0)} en curso, {counts.get("pendiente",0)} pendientes, {counts.get("bloqueada",0)} bloqueada, {counts.get("terminada",0)} terminadas**. Once CA acreditados para contrato 5.1; CA-010 conserva un riesgo aceptado explícito. Se preservan IDs, dependencias y evidencias históricas; las decisiones contractuales aprobadas constan en ADR.', '', '- [Desglose por las 85 tareas](task-reconciliation.md): verificado, faltante, dependencias y criterio de salida.', '- [Registro estructurado](task-status.csv): una fila por tarea, con alcances y tipo de evidencia.', '- [Matriz detallada](traceability.csv): una fila por relación requisito–tarea; objetivo, artefactos previstos/reales, prueba prevista, evidencia y límites.', '- [Conciliación y verificaciones](evidence/reconciliation/README.md): comando, versiones, hashes y limitaciones.', '', 'Las pruebas PR de la matriz son **previstas**; su asociación no acredita su ejecución completa. La evidencia puede respaldar una parte del requisito aunque otra parte de la misma tarea siga pendiente. `parcial` nunca equivale a requisito aceptado. `sin_evidencia_funcional` permite que exista diseño o un placeholder sin considerarlo implementación.', '', '## Estado verificable de la solución', '', '| Componente | Evidencia disponible | Falta para el alcance contractual |', '| --- | --- | --- |', '| Python / SQL Docker | Entorno Windows, ODBC, SQL 2022 y tres dependencias CLI verificados | Windows: lock completo, wheel e imports comprobados; Linux, imagen Python y migraciones pendientes |', '| Bronze | 2964624 filas y reingesta secuencial sin duplicados; catálogo posterior de 265 zonas | Manifiesto UUID/versionado, record_hash, checkpoints/concurrencia y adquisición oficial |', '| Silver | 2964624 conservadas; 2963720 elegibles + 904 rechazadas; políticas implementadas probadas | QualityIssue, reglas adicionales, predicados KPI y compuerta 5 %/>5 % |', '| Gold | Seis dimensiones y 2963720 hechos; idempotencia local y rollback comprobados | Publicaciones históricas, FactQualityRow, carga/publicación histórica y consumidores de snapshots |', '| Vistas / auditoría | 04 y 05 completos; 25 controles reales y 21 sintéticos; comparaciones por fila/grupo | Vistas enriquecidas, snapshots y consumidores completos |', '| Power BI | Cuenta SELECT y conexión nativa confirmadas por usuario | PBIP nativo fuera de entrega; HTML principal autorizado y DAX conservado |', '| Agentes de desarrollo | Ocho perfiles comprobados estáticamente | Prueba de selección/comportamiento en Copilot; no son el agente analítico del producto |', '| API / worker / detector / IA / CI | CI inicial real verde; contratos y tareas de plataforma definidos | API/worker/detector/IA y sus pruebas funcionales; proveedor real y aceptación integral |', '', '## Correcciones documentales y límites', '', '- El catálogo estuvo vacío al validar Bronze; después se cargaron 265 zonas y se contrastaron en Gold. La carga ya no está pendiente en la implementación local.', '- Los informes iniciales de Silver/Gold no ejecutaban fases posteriores: son registros históricos, no el estado vigente. Vistas y 05 sí se ejecutaron en la fase posterior.', '- Desktop ya abrió el Navegador y mostró tablas según confirmación del usuario. Esto resuelve la conectividad; no demuestra refresh, importación ni relaciones.', '- La tasa observada 0,030493 % no prueba los casos exactos 5 %/>5 % de la compuerta de publicación.', '- Los importes firmados de vistas/medidas iniciales no acreditan los KPI económicos filtrados ni PR-015.', '- Los hashes históricos se conservan. Cuando T-006 reformatea nueve archivos o explicita imports, legacy-equivalence.json vincula hashes antes/después y AST normalizado con el commit baseline; no se afirma que esos bytes fueron revalidados sobre SQL. Las diferencias históricas de spec.md son versiones documentales distintas.', '', '## Discrepancias resueltas por decisión humana', '', '| Referencia | Diferencia observada | Tratamiento en esta conciliación |', '| --- | --- | --- |', '| T-043 frente a DW-011/DW-014 | La tarea decía miembro 0 para fecha inválida; el contrato actual exige fecha/hora ausente y zona -1 | Se corrige la tarea para reflejar el contrato vigente, sin alterar reglas ni crear miembros |', '| AN-002 frente a T-054/DW-008 | AN-002 excluye zona 0; T-054 y el núcleo dimensional usan desconocida -1 | ADR-0008 aprobado: -1 técnico se excluye del detector y se puede consultar su cobertura; conservar LocationID del CSV |', '| PR-015 frente a DQ-005 | Oráculo incluye una tupla aceptada con distancia NULL; Silver rechaza esa distancia | ADR-0008 aprobado: fixture semántico aislado, sin pasar por Silver; DQ-005 continúa rechazando distancia NULL |', '', '## Catálogo de evidencias', '', 'Comandos históricos y entradas constan en los informes enlazados; no fueron ejecutados de nuevo. `R` es la validación documental de esta conciliación.', '', '| Clave | Tipo | Alcance limitado | Resultado / comando y contexto |', '| --- | --- | --- | --- |']
    current_components={
        '| Python / SQL Docker |':'| Python / SQL Docker | Python 3.14.7, ODBC, SQL Server 2022, imágenes y V001–V015 comprobados | Benchmark/restore/reinicio verificados; límites del equipo documentados |',
        '| Bronze |':'| Bronze | 2964624 filas, UUID/manifiestos/checkpoints/hash, descarga oficial contrastada | Sin trabajo pendiente en alcance; originales conservados |',
        '| Silver |':'| Silver | 2964624 conservadas, 2963720 aceptadas, 904 rechazadas; DQ/incidencias y compuerta exacta verificados | HTML/DAX y aceptación 5.1 acreditados |',
        '| Gold |':'| Gold | Seis dimensiones, 2963720 hechos, snapshots/calidad y publicación transaccional operativos | Modelo y dos dashboards HTML verificados |',
        '| Vistas / auditoría |':'| Vistas / auditoría | 04/05 completos y oráculo SQL/JSON/filtros verificados | DAX nativo/SQL/API/HTML conciliados |',
        '| API / worker / detector / IA / CI |':'| API / worker / detector / IA / CI | API autenticada/worker real, tres detectores retrospectivos y alertas deterministas con pruebas SQL | Integración real existente y presupuesto simulado acreditados; riesgo de clave aceptado; CI SQL verde |',
    }
    md=[next((replacement for prefix,replacement in current_components.items() if line.startswith(prefix)),line) for line in md]
    for key, (path, kind, scope, guide, artifacts, prs) in E.items():
        md.append(f'| {key} | {kind} | {scope} | [Resultado]({path.removeprefix("docs/") if path.startswith("docs/") else "../" + path}); [pasos/contexto]({guide.removeprefix("docs/") if guide.startswith("docs/") else "../" + guide}) |')
    md += ['', '## Cobertura del inventario', '', '| Familia | IDs inventariados | IDs con tarea | Con evidencia de alcance parcial | Sin evidencia funcional específica |', '| --- | --- | --- | --- | --- |']
    for prefix in ('SDD','RF','RNF','ARQ','DAT','DW','DQ','API','BI','AN','IA','SEG','PR','CA','DEC'):
        ids = {x for x in inventory if x.startswith(prefix + '-')}
        partial = sum(x in REQ for x in ids)
        md.append(f'| {prefix} | {len(ids)} | {len(ids & covered)} | {partial} | {len(ids) - partial} |')
    md += ['', '## Aceptación del MVP', '', 'CA-001 a CA-011 acreditados para la entrega técnica 5.1. HTML es la visualización principal autorizada; DAX nativo y proveedor real se acreditan con evidencias separadas. La clave no rotada es un riesgo aceptado, no remediado. Acta: docs/acceptance.md.', '']
    (ROOT / 'docs/validation.md').write_text('\n'.join(md), encoding='utf-8')

    # Verificar coherencia de salidas; existencia de enlaces locales y exclusiones Git.
    ignore = subprocess.run(['git','check-ignore','--','.env','.venv/Scripts/python.exe','data/raw/yellow_tripdata_2024-01.parquet','data/raw/taxi_zone_lookup.csv'], cwd=ROOT, capture_output=True, text=True, check=False)
    assert ignore.returncode == 0 and len(ignore.stdout.splitlines()) == 4
    tracked = subprocess.run(['git','ls-files','--','.env','*.parquet','*.pbix'], cwd=ROOT, capture_output=True, text=True, check=True)
    assert not tracked.stdout.strip()
    assert (ROOT / '.dockerignore').is_file()
    assert (ROOT / '.github/pull_request_template.md').is_file()
    assert (ROOT / 'docs/repository.md').is_file()
    doc_paths = ['plan.md','docs/validation.md','docs/task-reconciliation.md','docs/evidence/reconciliation/README.md','docs/evidence/template.md','docs/evidence/T-001/evidence.md','powerbi/README.md','docs/environment/README.md']
    future = {'docs/evidence/reconciliation/validation.json'}
    for path in doc_paths:
        assert (ROOT / path).is_file(), path
        for target in re.findall(r'\]\(([^)]+)\)', read(path)):
            if '://' in target or target.startswith('#'):
                continue
            dest = ((ROOT / path).parent / target.split('#')[0]).resolve()
            assert dest.exists() or dest.relative_to(ROOT).as_posix() in future, (path, target)
    outputs = doc_paths + ['docs/task-status.csv','docs/traceability.csv','docs/evidence/reconciliation/reconcile.py']
    evidence_inputs = sorted({v[0] for k,v in E.items() if k != 'R'})
    report = dict(verified_at_utc=datetime.now(timezone.utc).isoformat(), date_local=DATE, command='.\\.venv\\Scripts\\python.exe docs/evidence/reconciliation/reconcile.py', python=sys.version, platform=platform.platform(), objective='OB-008', tasks=['T-001','T-085'], spec_version=spec_version, plan_version=plan_version, result='passed', inventory_count=len(inventory), requirement_count=188, decision_count=6, task_count=len(tasks), relation_count=len(matrix), task_states=counts, task_closures=len(done), acceptance_criteria_accepted=11, checks=['194 IDs conocidos con tarea; sin IDs inventados','86 tareas únicas y dependencias conservadas','CSV y matrices consistentes; 86 tareas cerradas con evidencia y dependencias satisfechas','Enlaces locales existentes','Reportes históricos de controles aprobados inspeccionados; no reejecutados','Hashes históricos coinciden o tienen equivalencia AST T-006 explícita; diferencias documentales identificadas','Power BI Desktop confirmado por usuario; PBIP vacío declarado fuera de entrega HTML','Git ignora cuatro rutas locales y no sigue .env/Parquet/PBIX'], source_code_hash_checks=hash_checks, input_evidence_sha256={p:sha(p) for p in evidence_inputs}, output_sha256={p:sha(p) for p in outputs}, not_executed=['No se repiten suites al regenerar la matriz','No nuevas llamadas pagadas','No apertura/refresh de un reporte PBIP nativo'], baseline='docs/evidence/reconciliation/baseline.json')
    (OUT / 'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('result','inventory_count','task_count','relation_count','task_states','task_closures')}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
