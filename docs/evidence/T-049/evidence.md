# T-049 — verificada

Objetivos: OB-001, OB-002. Requisitos: RF-008 a RF-009, API-010 a API-012.

GET de trabajo/run/calidad coincide con SQL, incluye intentos/fase/UUID/conteos; errores y recursos ausentes están sanitizados.

Límite: No se exponen error_detail ni parámetros con secretos.

Criterio: Estados, intentos y conteos coinciden con SQL; UUID inexistente devuelve 404; diagnóstico sin secretos.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
