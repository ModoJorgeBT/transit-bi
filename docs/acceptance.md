# Acta de cierre técnico — Transit BI

Fecha local: 2026-12-02. Contrato 5.1.0. Entrega principal HTML autorizada; modelo y DAX conservados.

Resultado: entrega técnica aceptada con el riesgo expresamente asumido por el usuario. El reporte PBIP nativo no se presenta como terminado. No se efectuaron llamadas pagadas nuevas para el cierre.

| Criterio | Resultado | Evidencia |
| --- | --- | --- |
| CA-001 | Adquisición local/oficial y manifiestos/esquemas — verificado | [official-download.json](evidence/pipeline/official-download.json) |
| CA-002 | Mes completo y calidad conciliados — verificado | [delivery.json](evidence/final/delivery.json) |
| CA-003 | Reprocesamiento, lease, rollback y unicidad — verificado | [warehouse.json](evidence/final/warehouse.json) |
| CA-004 | Estrella, FKs, grano y publicación única — verificado | [warehouse.json](evidence/final/warehouse.json) |
| CA-005 | Dos dashboards HTML y ocho preguntas; DAX conservado — verificado | [browser.json](evidence/bi/browser.json) |
| CA-006 | Contratos/autenticación/idempotencia/errores y filtros — verificado | [github-run.json](evidence/final/github-run.json) |
| CA-007 | Tres reglas, normales y no evaluables — verificado | [delivery.json](evidence/final/delivery.json) |
| CA-008 | Evidencia/estados y siete explicaciones reales revisadas — verificado | [ai-existing-review.json](evidence/final/ai-existing-review.json) |
| CA-009 | Compose, persistencia, restore y benchmark — verificado | [runtime.json](evidence/final/runtime.json) |
| CA-010 | Secretos/permisos/límites; riesgo de clave no rotada aceptado — riesgo aceptado | [security.json](evidence/final/security.json) |
| CA-011 | CI y trazabilidad final, con controles de UI/DAX separados — verificado | [github-run.json](evidence/final/github-run.json) |

## Excepciones y límites aceptados
- La clave Azure reportada expuesta no fue rotada por decisión expresa. No se declara remediado el riesgo.
- Se reutilizó la integración real de T-068: once intentos, siete válidos y cuatro fallidos; el costo registrado puede ser menor al real. No se autorizaron llamadas adicionales mediante este cierre.
- Las capturas y el refresh corresponden a HTML; las pruebas DAX se ejecutaron en el motor nativo, sin simular un PBIP terminado.
- No se infiere utilidad, fraude, causalidad, demanda no atendida ni estacionalidad anual.

## Entregables

Revisión T-088 (2026-12-08): los Word canónicos se actualizaron con las cinco fases exigidas por la consigna, resultados de la POC, lecciones y manual E7. Se añaden PDF E4 con anexo E7, manual PDF separado y Markdown autocontenido para NotebookLM. Las copias anteriores se conservaron localmente y sus evidencias se interpretan como históricas; la presentación PPTX original no se regeneró. La [validación documental T-088](evidence/T-088/validation.json) no sustituye la aceptación del profesor ni oculta las brechas de tercera fuente, refresco desatendido y UAT.
Documento técnico final, manual/runbook, presentación ejecutiva y guion en `docs/entregables/`. Modelo, consultas y DAX en `powerbi/`. Matriz y desglose por tarea en `docs/validation.md` y `docs/task-status.csv`. La auditoría reproducible verifica los IDs, dependencias y pruebas; no sustituye una evaluación académica externa.

## Ampliación posterior — T-086, contrato 5.2.0

Actualización posterior T-087 (2026-12-08, contrato 5.3.0): chat Azure integrado y habilitado en HTML/API/worker, con respuesta basada en hechos, cola persistente y presupuesto diario. Verificación: 374 unitarias, 26 controles SQL Server real, 11 Edge y una única consulta Azure expresamente autorizada con selección correcta de los viajes aceptados de enero. Reenvío idempotente sin otra llamada. Snapshots conservados; explicaciones masivas deshabilitadas. [EV-T-087](evidence/T-087/evidence.md) conserva el alcance y límites; no acredita evaluación semántica estadística ni ejecución CI remota nueva.

La entrega 5.1 y sus once criterios conservan sus evidencias históricas. T-086 añade períodos mensuales compatibles, con validación de bisiestos/cambio de año, aislamiento e idempotencia, catálogo compartido y selector HTML. Febrero de 2024 fue cargado y conciliado sin alterar enero. Su estado y límites se acreditan en [el cierre T-086](evidence/T-086/validation.json); el CSV y la matriz incorporan la tarea 86. No se atribuyen nuevas llamadas IA, un análisis real de febrero ni un reporte PBIP nativo a esta ampliación. Los entregables binarios originales corresponden al cierre 5.1.
