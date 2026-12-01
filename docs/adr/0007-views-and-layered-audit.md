# ADR-0007 — Vistas iniciales y auditoría por agregados y registros

- Fecha: 2026-12-01
- Estado: aceptada dentro de la solicitud de vistas y validación del usuario
- Requisitos: RF-005, DW-016/DW-017, SEG-002, PR-004, PR-007
- Tareas: T-046, T-047, T-077

## Decisión y contexto

Ejecutar completos los scripts originales 04 y 05, conservando los cuatro nombres y sus granos. Ofrecer SELECT sobre vistas mediante un rol específico, manteniendo la cuenta de consumo dedicada como tarea posterior. El usuario actual conserva sus roles ETL; no presentarlo como identidad de solo lectura.

Las vistas conservan importes firmados y NULL, sin equipararlos a utilidad o KPI filtrado. La vista horaria es dispersa, sin completar una rejilla de ceros, y la de rutas agrega todo el historial sin fecha/hora. Las extracciones para IA y los modelos de Power BI requieren sus contratos adicionales.

## Validación y alternativas

Aceptar solo la ejecución sin errores o la igualdad de sumas globales puede ocultar valores incorrectos: diferencias opuestas cancelan un total y un campo operativo puede cambiar sin afectar el importe. Complementar las guardas originales con comparación de claves, valores, reglas y flags entre capas.

Las vistas se contrastarán con agrupaciones independientes del hecho por timestamp y claves, con lectura por bloques de resultados agregados y tolerancia 1e-6 para promedios. Probar fallos intencionales en base sintética aislada: pipeline incompleto, Gold desactualizado, importes alterados, corrupciones compensadas, pérdida de registros, joins que duplican y promedio incorrecto de promedios.

## Consecuencias

No se cambia el SQL original para aparentar que detecta todos los errores; se documentan sus límites y se añade un verificador independiente. Los datos reales se consultan sin DML, conservando una marca de auditoría antes/después. Estas pruebas no implementan todavía consumidores, snapshots ni toda la suite de CI.
