# T-038 — verificada

Objetivos: OB-002, OB-003. Requisitos: DQ-009 a DQ-010, DW-014.

Referencias a catálogos congelados, código original preservado, 264 distinto de -1 y desconocidos sin pérdida del viaje probados.

Límite: Proveedor 6 sigue históricamente desconocido; no se infiere su identidad.

Criterio: Zona inexistente no elimina viaje; código original preservado; no se confunde miembro técnico -1 con LocationID desconocidos que sí existen en el catálogo.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
