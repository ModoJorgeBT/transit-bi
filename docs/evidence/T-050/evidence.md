# T-050 — verificada

Objetivos: OB-003. Requisitos: API-013, DAT-020 a DAT-021.

Publicación ausente 404, activa retorna snapshot/versiones; fallo de análisis conserva la publicación y su consulta HTTP.

Límite: Estado del análisis permanece separado del estado de los datos.

Criterio: Sin publicación devuelve 404; datos publicados no se invalidan por IA caída o referencia insuficiente.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
