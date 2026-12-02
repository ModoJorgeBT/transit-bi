# T-029 — verificada

Objetivos: OB-001, OB-008. Requisitos: ARQ-005 a ARQ-007, DAT-016, RNF-003.

Worker real en Compose; despacho completo local a Gold, heartbeat 30 s/lease 120 s, recuperación y tres intentos, compuerta de arranque comprobados.

Límite: Detectores e IA se incorporan con sus propias tareas; tipos aún no implementados fallan explícitamente.

Criterio: API y worker arrancan con migraciones completas; el fallo de migrador bloquea su arranque. Lease 120 s, heartbeat 30 s y máximo tres intentos verificados con reloj controlado.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
