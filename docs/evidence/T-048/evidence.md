# T-048 — verificada

Objetivos: OB-001. Requisitos: RF-009, API-003, API-006, API-009, API-021.

POST encola 202/Location; cuerpo canónico reutiliza trabajo; 409 por clave/cuerpo; completo retorna 200; conflicto de período falla asíncronamente sin cambiar publicación.

Límite: HTTP no ejecuta el procesamiento pesado.

Criterio: Responde 202 con Location sin esperar el mes; repetición completa 200 reused; conflicto asíncrono persiste como fallo.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
