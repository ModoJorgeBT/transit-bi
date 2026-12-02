# T-041 — verificada

Objetivos: OB-002. Requisitos: DAT-018, DQ-014, RF-008.

Compuerta exacta 5 %/>5 % en Python y SQL, failed/quality_gate_failed y diagnóstico persistidos; publicación anterior intacta.

Límite: El umbral sigue en 5 %; modificarlo requiere nueva versión y decisión humana.

Criterio: Fixtures con 5 % pasan y con más de 5 % fallan; resultado y diagnóstico persistidos; ninguna publicación parcial.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
