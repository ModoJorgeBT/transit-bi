# T-046 — verificada

Objetivos: OB-003, OB-004, OB-006. Requisitos: RF-005, DW-016 a DW-018.

Cuatro vistas 04 y 05 completo revalidados: 25 controles reales, controles sintéticos históricos y ausencia de diferencias de valores/grupos.

Límite: Vistas semánticas adicionales y consumidores siguen sus tareas, conforme al alcance explícito T-046.

Criterio: Grupos y rollups concilian sin duplicación; promedios correctos; guardas fallan ante corrupción sintética y se detectan diferencias por registro aunque las sumas cancelen. No se promete el resto de vistas por esta fase inicial.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
