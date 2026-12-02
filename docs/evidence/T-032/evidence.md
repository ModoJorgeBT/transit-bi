# T-032 — verificada

Objetivos: OB-001, OB-002. Requisitos: DAT-002, DAT-005, DAT-008, API-021.

Manifiesto/hash/esquema/filas y UUID persistidos; hash repetido reutiliza; período conflictivo lanza 409 tipificado o termina el trabajo failed/source_period_conflict sin publicar.

Límite: El adaptador HTTP de estos errores se incorpora en T-048; no se certifica una ruta HTTP ausente.

Criterio: Hash repetido reutiliza fuente; conflicto conocido o descubierto por worker sigue la semántica HTTP/trabajo de API-021.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
