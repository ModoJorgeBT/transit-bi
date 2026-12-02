# T-037 — verificada

Objetivos: OB-002, OB-004. Requisitos: DQ-005 a DQ-008, DQ-011.

Distancia NULL/negativa rechaza; cero/extrema, importes y pasajeros observan; signos pequeños sobreviven al redondeo y filas se conservan.

Límite: Advertencias no cambian por sí solas la elegibilidad del viaje.

Criterio: NULL no equivale a cero; negativos pequeños no desaparecen por redondeo; pasajeros 6/7 y advertencias sin rechazo probados.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
