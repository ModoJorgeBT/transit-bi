# T-028 — verificada

Objetivos: OB-001, OB-008. Requisitos: RF-003, ARQ-006, DAT-016, API-003, DW-018.

Encolado idempotente y conflicto de cuerpo, dos consumidores con una reclamación, lease y heartbeat probados en SQL real.

Límite: Las rutas HTTP de encolado mantienen T-048.

Criterio: Dos consumidores no reclaman el mismo trabajo; misma clave/cuerpo reutiliza y cuerpo diferente produce conflicto.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
