# T-035 — verificada

Objetivos: OB-002, OB-004. Requisitos: DAT-010 a DAT-015.

Normalización modular de códigos, timestamps locales, DECIMAL(19,4), no finitos/fracciones/overflow y duración por límites de segundo probados.

Límite: El Parquet conserva la fuente sin pérdida; excepciones de representación también se registran en Bronze.

Criterio: Casos nulos, NaN, infinitos, fracciones y overflow verificados; mitad decimal y precisión cumplen el contrato.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
