# T-055 — verificada

Objetivos: OB-006. Requisitos: AN-007, AN-011, PR-008.

Mediana par/impar, MAD cero/positivo, score, referencia cero, puertas y severidad con fracciones exactas; cuantización solo después de decidir.

Límite: Score usa doble precisión según el contrato; no se infiere exactitud predictiva.

Criterio: Casos pares/impares, MAD cero/positivo, referencia cero y umbrales exactos verificados sin redondear antes.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
