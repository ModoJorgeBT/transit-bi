# T-060 — verificada

Objetivos: OB-006. Requisitos: API-003, API-006, API-015 a API-016, API-021.

POST de análisis valida publicación/versión/permisos, encola 202, reutiliza por configuración y completa 200; GET expone configuración/hash, estados, conteos y cobertura.

Límite: El procesamiento se realiza en worker, fuera de la solicitud.

Criterio: Snapshot no publicado/versiones inexistentes se rechazan; API encola y devuelve soportes/estados coherentes.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
