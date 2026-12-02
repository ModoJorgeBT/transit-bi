# API de datos y detección determinista — evidencias

T-026/T-027 y T-048–T-061; OB-001/004/006/007/008. Contrato spec.md 5.0.0 sin cambios de reglas.

- [API de datos](api-data.json): SQL Server real, ASGI, 401/403/404/409/422/503, encolado, idempotencia y conflicto asíncrono.
- [Oráculo SQL/JSON](metric-oracle.json): PR-015, ambas zonas, fecha final exclusiva, población vacía y denominadores. Fixture semántico aislado conforme ADR-0008; DAX no ejecutado.
- [Análisis y alertas](analyses.json): mes sintético completo, 2232 evaluaciones, tres alertas previstas, soporte, referencia, zonas desconocidas, idempotencia, rollback, filtros y explicaciones múltiples.
- [Runtime local](runtime.json): API y worker reales en Compose, migraciones V001–V015, HTTP autenticado y warehouse intacto: Bronze/Silver 2964624, Gold 2963720, total firmado 79411248.8500 USD.
- [GitHub Actions aprobado](https://github.com/ModoJorgeBT/transit-bi/actions/runs/46779663119): 284 unitarias en checkout limpio, lint, empaquetado y escaneo de secretos. [Metadatos del run](github-run.json), commit `2c9b2e0a8511e02e3ded3f66f154888862cc26ad`. Las integraciones SQL corresponden a la evidencia local separada.

Reproducción desde la raíz, con SQL Server local y cuentas de desarrollo configuradas:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/unit -q --basetemp=.cache/pytest-api-anomalies-final --junitxml=.cache/api-anomalies-unit.xml
.\.venv\Scripts\python.exe tests/integration/api/test_data_contracts.py
.\.venv\Scripts\python.exe tests/integration/api/test_metric_oracle.py
.\.venv\Scripts\python.exe tests/integration/api/test_analyses.py
.\.venv\Scripts\python.exe docs/evidence/api-anomalies/close_tasks.py
```

Las suites crean bases aisladas con nombres aleatorios y fixtures sintéticos; no borran ni recrean TransitBI. El verificador runtime realiza una actualización local explícita: construye imágenes, aplica migraciones aditivas y reinicia API/worker; conserva SQL y datos. No se ejecuta como efecto de imports.

Los JSON por tarea registran comando, entrada, resultados, versiones, commit base/runtime y SHA-256 de artefactos. Las unitarias usan el transporte ASGI real sin necesitar httpx. Las integraciones consultan SQL Server real; no usan SQLite para certificar SQL.

Límites: no hay proveedor LLM habilitado; `origin=template`/`skipped_disabled` identifica el resumen determinista. Un intento exitoso sintético se usa exclusivamente para probar selección de explicación. No se acredita IA real, ejecución DAX, aceptación integral ni benchmark del detector sobre el archivo original de tres millones de filas (T-062–T-082).
