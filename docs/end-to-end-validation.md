# Recorrido integral de entrega

Resultado técnico: aprobado para el contrato 5.1.0 y HTML como entrega visual principal.

1. El mes procesado y publicado se conserva; la conciliación actual con transit_worker acredita Bronze/Silver/Gold y conteos de snapshot, sin diferencia de dieciocho filas en el warehouse real.
2. SQL/API/HTML utilizan el mismo SnapshotId y un AnalysisId compatible. Los agregados diarios, horarios, zonas y pagos concilian; fecha final exclusiva y ambos roles de zona están probados.
3. Las diecisiete medidas DAX nativas se reutilizan con su prueba de oráculo, dimensión y población vacía; el BIM contiene diez tablas y catorce relaciones. No se presenta un PBIP nativo como reporte cargado.
4. El navegador real muestra ambos dashboards y las secciones de una explicación Azure ya persistida. Se cotejaron siete respuestas reales con el snapshot, referencias y números, cubriendo tres reglas × alza/caída.
5. Las pruebas nuevas de presupuesto, fallos y contexto usaron proveedor simulado. Cero llamadas reales nuevas. La no rotación de la clave es una excepción aceptada, no una remediación.
6. SQL/API/worker se reiniciaron sin resetear volúmenes. Conteos, total firmado, snapshot, análisis y 1,793 alertas persistieron; se restauró además una base sintética independiente con checksum y DBCC CHECKDB.
7. GitHub Actions pasó calidad y SQL real, migraciones y backup/restore desde vacío. La UI/DAX y la integración real histórica se acreditan con sus evidencias separadas, no como parte del job simulado.

Fuentes: `evidence/final/delivery.json`, `runtime.json`, `restore.json`, `github-run.json`, `ai-existing-review.json`; `evidence/bi/dax.json`, `refresh.json`, `browser.json`.
