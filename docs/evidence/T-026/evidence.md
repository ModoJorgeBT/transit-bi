# T-026 — verificada

Objetivos: OB-008. Requisitos: SEG-003, SEG-006, API-021.

Bearer reader/operator independientes, comparación constante, 401/403 antes de procesar cuerpos y CORS deshabilitado verificados.

Límite: No incluye proveedor IA ni exposición pública.

Criterio: GET protegido devuelve 401 sin token; reader obtiene 403 en POST; operador accede; comparación en tiempo constante.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
