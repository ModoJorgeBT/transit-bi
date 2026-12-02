# T-057 — verificada

Objetivos: OB-006. Requisitos: RF-006, AN-005 a AN-007, AN-009.

Importe 20→30 medium con soporte 30; 29 no evaluable; SQL demuestra exclusión de importes negativos de suma/conteo.

Límite: No se imputa cero a importes ausentes.

Criterio: Soporte 29 no evalúa; con 30, referencias USD 20 y observado USD 30 generan medium; negativos no contaminan la población.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
