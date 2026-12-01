# ADR-0003 — Detección transparente con mediana/MAD

- Fecha: 2026-12-01
- Estado: aceptada como regla inicial de spec.md; calibración y validación pendientes
- Requisitos: AN-001 a AN-014, IA-001 a IA-004
- Tareas: T-053 a T-059, T-062 a T-068

## Contexto

El MVP dispone inicialmente de un mes de viajes y no cuenta con etiquetas independientes de anomalías. Se necesita justificar cada señal con una métrica, población comparable y regla reproducible.

## Alternativas

- Reglas con mediana, MAD y compuertas de desvío absoluto/relativo.
- Modelos no supervisados de mayor complejidad, que requerirían otra especificación y evaluación.
- Pedir a un LLM que decida las anomalías, sin un criterio numérico reproducible.

## Decisión

Implementar las tres reglas y umbrales de `spec.md`, con referencias por zona, hora y day_type; separar la detección del agente que explica los resultados. La selección busca transparencia y facilidad de contraste en el alcance académico, no demuestra precisión superior a otros métodos.

## Consecuencias y validación

El análisis será retrospectivo; habrá segmentos no evaluables por bajo soporte. Los casos MAD cero y referencia cero tienen comportamiento definido en AN-007. Los umbrales son heurísticos y cualquier cambio requiere versionado. Verificar PR-008 y PR-009; no afirmar fraude, causalidad o precisión real sin etiquetas.
