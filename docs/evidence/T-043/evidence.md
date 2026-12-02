# T-043 — verificada

Objetivos: OB-002, OB-003. Requisitos: DW-011, DAT-018.

FactQualityRow recibe cada fila, incluso rechazos; fecha/hora ausente sin miembro inventado y ambas zonas conservadas; observado cuenta filas.

Límite: Su refresh/modelado en Power BI continúa en la fase de BI.

Criterio: Conteo igual al recibido; observados cuentan filas, no incidencias; fecha/hora inválida permanece ausente, sin crear día/hora desconocido; zonas sin correspondencia usan -1 conforme a DW-011/DW-014.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
