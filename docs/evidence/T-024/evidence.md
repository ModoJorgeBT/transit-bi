# T-024 — verificada

Objetivos: OB-008. Requisitos: RNF-005, SEG-008.

JSON correlacionado por request/job/run, redacción y RSS nativo muestreado cada 50 ms; tiempos y filas por etapa verificados.

Límite: RSS es un máximo muestreado, no el benchmark integral T-082.

Criterio: Logs correlacionables; pruebas detectan y redactan tokens, Authorization y cadenas de conexión.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
