# T-047 — verificada

Objetivos: OB-004. Requisitos: BI-004 a BI-011, PR-007, PR-015 a PR-016.

SQL independiente del oráculo 4/30/15/5÷3/25/5, filtros temporales/ambas zonas, participaciones, propinas, vacío y alertas sin multiplicación verificados.

Límite: No se declara ejecución DAX en Desktop ni API de métricas; T-071/T-072/T-050 las contrastan después.

Criterio: Oráculo produce 4 viajes, USD 30, promedio USD 15, 5/3 millas, 25 minutos y USD 5/milla, con tolerancias PR-016.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
