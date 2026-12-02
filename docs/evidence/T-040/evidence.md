# T-040 — verificada

Objetivos: OB-002. Requisitos: RF-008, DW-004 a DW-005, DQ-015.

Clasificador conectado a upsert Silver y QualityIssue única por fila/regla; multicausa, conteo distinto y triggers anti-DELETE probados.

Límite: Las vistas/modelo de calidad de Power BI mantienen sus tareas de consumidor.

Criterio: PR-003: todas las filas conservadas, causas múltiples y reproceso sin pérdida; probar un trigger que impida DELETE en una base sintética.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
