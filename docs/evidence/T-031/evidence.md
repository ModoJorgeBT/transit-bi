# T-031 — verificada

Objetivos: OB-001. Requisitos: RF-001, DAT-001, DAT-007, SEG-005, SEG-010.

Streaming HTTPS validado, redirecciones restringidas, límites/timeouts/reintentos y publicación atómica; descarga oficial real coincide con el original.

Límite: No se reemplaza el Parquet original; la copia oficial permanece ignorada por Git.

Criterio: Pruebas de red simulada pasan; adquisición oficial controlada registra procedencia; un fallo no deja archivo final truncado.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
