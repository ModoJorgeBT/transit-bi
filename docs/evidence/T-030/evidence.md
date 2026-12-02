# T-030 — verificada

Objetivos: OB-001. Requisitos: RF-001, DAT-003 a DAT-004, SEG-005.

Entrada local confinada por basename y procedencia local_unverified persistida por el worker; original conservado.

Límite: La prueba Windows usa resolución sustituida cuando el host no permite crear symlinks reales.

Criterio: Importación local funciona sin red; rutas absolutas, traversal y enlaces fuera de la carpeta resuelta se rechazan.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
