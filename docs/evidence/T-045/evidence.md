# T-045 — verificada

Objetivos: OB-001, OB-003. Requisitos: RF-003, RNF-003, DAT-017 a DAT-021.

Reemplazo Gold, snapshot de viajes/calidad y activación unidos transaccionalmente; repetición reutiliza y fallo tras DELETE restaura hechos y publicación.

Límite: La publicación por API y selección histórica de consumidores no se certifican por este núcleo.

Criterio: Reproceso no duplica hechos; un fallo posterior al DELETE restaura hechos y dimensiones anteriores. Esto no acredita snapshots históricos ni API de publicaciones.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
