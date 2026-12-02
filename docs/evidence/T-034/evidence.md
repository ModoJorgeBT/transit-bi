# T-034 — verificada

Objetivos: OB-002. Requisitos: DAT-006, DQ-012.

Hash canónico independiente de posición; grupos persistidos por archivo; las dos filas duplicadas reciben WARN y ninguna desaparece.

Límite: Coincidencia de hash produce observación, nunca deduplicación por similitud.

Criterio: Dos filas iguales generan observación en ambas; total de filas no disminuye; hash independiente de su posición.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
