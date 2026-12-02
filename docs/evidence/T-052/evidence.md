# T-052 — verificada

Objetivos: OB-008. Requisitos: PR-006, API-001 a API-014, API-020 a API-022.

Contratos de datos positivos/negativos, autenticación, idempotencia, filtros y OpenAPI exportado con modelos/respuestas/ejemplos y todas las rutas funcionales protegidas.

Límite: Endpoint de explicación IA y aceptación integral se amplían en T-067/T-077.

Criterio: Casos positivos/negativos pasan; contrato exportado no contiene rutas funcionales sin autenticación. Se ampliará con análisis/IA.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
