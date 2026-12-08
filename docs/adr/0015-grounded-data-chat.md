# ADR-0015 — Chat Azure con selección de hechos

Fecha: 2026-12-08. T-087 / OB-004, OB-007, OB-008 / CHAT-001 a CHAT-005.

## Contexto
El usuario solicita integrar preguntas de datos en el HTML. El agente actual explica alertas; no tiene acceso libre al warehouse. Los importes y severidades deben permanecer deterministas.

## Alternativas
SQL generado por LLM permitiría preguntas abiertas, pero amplía permisos, costo y riesgo de consultas incorrectas. Prosa libre con recuperación conserva riesgo de cifras inventadas. Una selección de hechos mediante esquema cerrado permite evidencia verificable con el adaptador Azure existente.

## Decisión
El worker obtiene agregados mediante consultas parametrizadas y compone un catálogo acotado de hechos. Azure selecciona IDs relevantes o declara cobertura insuficiente. El servidor valida los IDs y presenta sus textos originales. No acepta texto SQL ni valores propuestos por el modelo. Cola y resultados persisten en SQL Server con migración aditiva V020. Se reserva presupuesto antes de la llamada y no se repite un intento de proveedor tras reinicio. Cada pregunta usa el alcance explícito del dashboard y no incorpora conversación previa.

## Consecuencias
Las cifras mostradas proceden de consultas verificadas. La cobertura se limita al catálogo; no ofrece análisis arbitrario ni explicaciones causales. El límite global de 20 preguntas/día incluye reservas sin respuesta; una caída tras reservar puede perder esa respuesta, pero evita repetir automáticamente llamadas facturables. La activación del chat es independiente de las explicaciones masivas. Las pruebas sintéticas no certifican la calidad de selección de Azure en vivo.

## Referencias SDD
intent.md, spec.md CHAT-001..005, plan.md T-087, ADR-0012, ADR-0013 y ADR-0014.
