# T-033 — verificada

Objetivos: OB-001, OB-002. Requisitos: RF-002, RNF-004, DAT-004, DW-002 a DW-003.

Carga modular con checkpoint y hash, reinicio sin duplicar y lote acotado; fuente mensual completa comparada en las 19 columnas; catálogo de 265 zonas versionado.

Límite: Se adopta el núcleo existente; esta verificación no obliga a reconstruir Silver/Gold del mes.

Criterio: Tamaño máximo de bloque verificado; original coincide con Bronze; reiniciar una fase no duplica archivo/fila.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
