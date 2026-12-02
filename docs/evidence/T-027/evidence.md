# T-027 — verificada

Objetivos: OB-008. Requisitos: API-001 a API-006, API-020 a API-021, SEG-010.

Cuerpos/respuestas estrictos, enums/UUID, errores uniformes sin valores sensibles, 64 KiB, Idempotency-Key y cursor acotado por filtros probados.

Límite: Los contratos de explicación individual pertenecen a T-067.

Criterio: UUID/enums/campos extra inválidos producen 422 uniforme; límites/cursor validados; errores no exponen trazas.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
