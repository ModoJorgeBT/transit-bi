# T-059 — verificada

Objetivos: OB-006, OB-007. Requisitos: DW-012 a DW-013, AN-012 a AN-014, IA-012, PR-008 a PR-009.

2232 evaluaciones: normales/anómalas/no evaluables; tres alertas únicas; reanálisis reutiliza, configuración separa identidad, fallo tras lote revierte todo y conserva snapshot.

Límite: Plantilla determinista identificada; proveedor LLM/budget/revisión semántica T-062–068 y benchmark mensual T-082 siguen pendientes.

Criterio: Reanálisis idéntico no duplica; configuración distinta separa análisis; normales/no evaluables visibles; alerta guarda referencias y umbrales.

[Comandos, versiones, commit y hashes](validation.json). 284 unitarias y 70 controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.

[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).
