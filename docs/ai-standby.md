# Registro histórico: pausa inicial de fase I

Estado actual: la fase I fue retomada con Copilot/Azure y quedó acreditada por las evidencias de T-062–T-068. El texto siguiente conserva la decisión inicial y no describe el estado vigente. Ver docs/ai-review.md y docs/acceptance.md.

Por instrucción del usuario del 2026-12-01, T-062 a T-068 se dejan en espera mientras se completa la entrega de datos y BI.

El código iniciado en `src/ai_agent/` y `infra/docker/config/models.json` se conserva como trabajo incompleto. No está conectado al worker, no hay proveedor activo ni modelo seleccionado, y no se certifican sus tareas ni integración real. La elección de Copilot nativo queda registrada para una futura reanudación.

Las alertas deterministas siguen disponibles con evidencia y resumen `origin=template`, estado `skipped_disabled`. Ningún resultado se presenta como explicación de un LLM. Los endpoints de explicación API-019 y la revisión de cinco casos reales permanecen diferidos.

La entrega J/K usa HTML como visualización equivalente autorizada y un modelo TMSL/consultas M/medidas DAX versionados. La aceptación del MVP original que exige IA real conserva ese pendiente; el acta final identifica explícitamente el alcance entregado.
