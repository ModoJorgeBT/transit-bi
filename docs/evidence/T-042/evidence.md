# T-042 — verificada

Objetivos: OB-003. Requisitos: RF-004, DW-006 a DW-009, DW-014 a DW-015.

Dimensiones deterministas/catálogos conectados al pipeline; claves estables, febrero y desconocidos probados en ejecución y repetición.

Límite: No se requiere historia SCD2 de nombres en este MVP.

Criterio: Cargas repetidas conservan claves; fecha de febrero y desconocidos disponibles; todas las referencias Silver resuelven.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
