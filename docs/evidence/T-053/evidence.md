# T-053 — verificada

Objetivos: OB-006. Requisitos: AN-001, AN-004 a AN-005, SDD-005.

anomaly-v1 y esquema JSON estrictos exportados; umbrales/mínimos contractuales, modo retrospectivo y hash canónico sensible a parámetros probados.

Límite: No se ajustaron heurísticas ni reglas de negocio.

Criterio: Umbrales y mínimos coinciden con spec; cambiar un parámetro modifica el hash; modo retrospectivo explícito.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
