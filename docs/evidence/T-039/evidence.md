# T-039 — verificada

Objetivos: OB-002, OB-004. Requisitos: DQ-013, DQ-016, DAT-015.

Comprobación de componentes a USD 0,02 y no disponible si falta componente; predicados por KPI con NULL/rechazos/cero probados.

Límite: No se recalcula el importe oficial ni se imputa cero a opcionales.

Criterio: Tolerancia USD 0,02 verificada; opcional ausente no se imputa a cero; negativos y distancia cero tienen flags correctos.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
