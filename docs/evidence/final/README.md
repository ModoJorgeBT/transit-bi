# Cierre y evidencias vigentes

Contrato 5.1.0; HTML principal autorizado (ADR-0013). El índice por tarea se genera con `python docs/evidence/final/close_delivery.py` y la matriz con `python docs/evidence/reconciliation/reconcile.py`. Ambos reutilizan pruebas: no ejecutan ETL ni proveedor.

- `github-run.json`: calidad y SQL real verdes, 330 unitarias, dieciocho migraciones, imagen, backup/restore y proveedor simulado.
- `warehouse.json` y `restore.json`: resultados vigentes de CI; `history/` conserva los reportes anteriores, no deben usarse como prueba de la versión actual.
- `ai-budget.json`: veintiuna alertas sintéticas; veinte llamadas simuladas, una pendiente y replay sin gasto.
- `ai-existing-review.json`: siete explicaciones reales existentes cotejadas con SQL; ninguna llamada nueva.
- `delivery.json`: conciliación con transit_worker, mes completo, hardware y cálculo de referencia que reproduce todos los flags.
- `runtime.json`: reinicio SQL/API/worker con datos, snapshot/análisis/alertas persistentes; IA deshabilitada para evitar gasto.
- `security.json`: escaneo, control positivo y riesgo de clave no rotada aceptado por el usuario.
- `acceptance.json`: once CA para esta entrega, con excepción explícita; el PBIP nativo no se presenta como reporte.
- `../bi/`: prueba DAX nativa conservada, refresh actual, revisión de Edge y capturas de ambas páginas y explicación real.

Las evidencias históricas conservan fecha/versión/hash; un resultado simulado no acredita llamadas reales. Los originales permanecen en data/raw ignorado por Git. La autorización de este cierre no autoriza nuevas llamadas ni gasto de IA.
