# T-051 — verificada

Objetivos: OB-004. Requisitos: API-014, API-020, API-022, SEG-006.

Métricas por snapshot/rango exclusivo y ambas zonas, unidades y denominadores; SQL/JSON cotejados con PR-015, vacío/null e inyección/filtros inválidos probados.

Límite: El fixture PR-015 evita Silver conforme ADR-0008; no acredita ejecución DAX.

Criterio: SQL y JSON coinciden; población vacía da conteos 0 y razones null; filtros inválidos 422 y sin SQL libre.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
