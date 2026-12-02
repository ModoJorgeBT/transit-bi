# T-061 — verificada

Objetivos: OB-007. Requisitos: RF-007, API-004, API-017 a API-018, IA-012.

Lista/detalle con evidencia IA-012, filtros y keyset sin duplicados; múltiples explicaciones no multiplican alertas y se prefiere la válida sobre un fallo posterior.

Límite: La explicación de prueba exitosa es sintética y solo verifica selección; no acredita proveedor LLM real.

Criterio: Paginación sin duplicados en conjunto estable; filtros de severidad/regla funcionan; explicaciones múltiples no multiplican alertas.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
