# T-044 — verificada

Objetivos: OB-003, OB-004. Requisitos: RF-004, DW-010, DW-014, DW-018.

Gold canónico invocado dentro de publicación; solo elegibles, medidas/flags y claves conservados; fixture y núcleo mensual verificados.

Límite: Vistas/API de consumo histórico mantienen tareas posteriores.

Criterio: Conteo igual a elegibles, nueve FKs dimensionales y FK a Bronze válidas, medidas/flags idénticos y PK archivo/fila sin duplicados.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
