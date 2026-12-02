# T-054 — verificada

Objetivos: OB-006. Requisitos: AN-002 a AN-006, DW-017.

Grilla 31×24 por zona resuelta, cero solo con snapshot publicado, referencia de otras fechas/day_type y cobertura -1; soporte 5/6 probado.

Límite: Feriados no tienen categoría propia en el MVP.

Criterio: Caída a cero visible solo sobre mes publicado; zona -1 excluida y reportada; 5 referencias no evalúan y 6 sí.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
