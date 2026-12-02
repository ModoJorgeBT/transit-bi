# Cierre y evidencias vigentes

Contrato 5.1.0; HTML principal autorizado (ADR-0013). El Ã­ndice por tarea se genera con `python docs/evidence/final/close_delivery.py` y la matriz con `python docs/evidence/reconciliation/reconcile.py`. Ambos reutilizan pruebas: no ejecutan ETL ni proveedor.

- `github-run.json`: calidad y SQL real verdes, 330 unitarias, dieciocho migraciones, imagen, backup/restore y proveedor simulado.
- `warehouse.json` y `restore.json`: resultados vigentes de CI; `history/` conserva los reportes anteriores, no deben usarse como prueba de la versiÃ³n actual.
- `ai-budget.json`: veintiuna alertas sintÃ©ticas; veinte llamadas simuladas, una pendiente y replay sin gasto.
- `ai-existing-review.json`: siete explicaciones reales existentes cotejadas con SQL; ninguna llamada nueva.
- `delivery.json`: conciliaciÃ³n con transit_worker, mes completo, hardware y cÃ¡lculo de referencia que reproduce todos los flags.
- `runtime.json`: reinicio SQL/API/worker con datos, snapshot/anÃ¡lisis/alertas persistentes; IA deshabilitada para evitar gasto.
- `security.json`: escaneo, control positivo y riesgo de clave no rotada aceptado por el usuario.
- `acceptance.json`: once CA para esta entrega, con excepciÃ³n explÃ­cita; el PBIP nativo no se presenta como reporte.
- `../bi/`: prueba DAX nativa conservada, refresh actual, revisiÃ³n de Edge y capturas de ambas pÃ¡ginas y explicaciÃ³n real.

Las evidencias histÃ³ricas conservan fecha/versiÃ³n/hash; un resultado simulado no acredita llamadas reales. Los originales permanecen en data/raw ignorado por Git. La autorizaciÃ³n de este cierre no autoriza nuevas llamadas ni gasto de IA.

- deliverables.json: SHA-256 y verificación de lectura de los dos Word, la presentación de diez diapositivas y el guion regenerados.
