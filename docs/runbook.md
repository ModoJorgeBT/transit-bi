# Operación y recuperación — Transit BI

Entrega visual principal: HTML. Modelo TMSL/M/DAX conservado. Contrato 5.3.0; ADR-0013/0014/0015. Los resultados iniciales de cierre 5.1 se conservan como baseline. Guía de entrega revisada contra la consigna: [manual E7](entregables/manual-usuario-y-runbook.md), también integrado en el técnico E4.

## Chat de datos — ampliación 5.3.0, T-087

El botón **Asistente IA ↓** abre el panel común a ambas vistas. Aplica los filtros antes de preguntar; el chat utiliza los filtros del último resultado cargado, no cambios aún sin aplicar. Las respuestas anteriores conservan el alcance que tenían al enviarse.

Configura `AI_CHAT_ENABLED=true` en `.env` y recrea API/worker con `docker compose --profile application up -d api worker`. Azure usa `AI_ENDPOINT`, `AI_API_KEY` y `AI_MODEL_CONFIG_ID` solo en worker. No se necesita habilitar `AI_ENABLED`. La actualización inicial requiere renderizar/aplicar/validar V020 y reconstruir las imágenes; `python infra/bi/deploy_chat.py` realiza esa actualización local preservando snapshots y registra EV-T-087, sin llamar al proveedor.

Máximo compartido: 20 preguntas nuevas por día UTC. Se reserva una plaza incluso si Azure falla o la pregunta queda fuera de cobertura. Se exige Idempotency-Key para POST `/api/v1/bi/questions`; GET `/api/v1/bi/questions/{job_id}` consulta el resultado. El HTML reutiliza la clave de la última pregunta idéntica durante la sesión. No se reintenta automáticamente una llamada Azure reservada tras interrupción; `chat_attempt_interrupted` indica ese caso. Una pregunta nueva genera una nueva reserva y puede generar gasto. `chat_daily_budget` devuelve 429. `AI_CHAT_ENABLED=false` deshabilita nuevos envíos; los resultados existentes siguen consultables.

Ante fallos, consulta el código controlado del resultado: autenticación, cuota, timeout, contexto o salida inválida. No se muestran excepciones del proveedor. Las preguntas y respuestas quedan persistidas localmente; no introduzcas secretos. La prueba de navegador intercepta respuestas únicamente dentro del navegador de prueba; no instala un proveedor sintético en el producto. Se validó una consulta real Azure autorizada el 2026-12-08, separada de las pruebas sintéticas. El worker usa `AI_MODELS_PATH=/app/infra/docker/config/models.json` para resolver el registro dentro de la imagen instalada.

`infra/bi/verify_chat_live.py` conserva una clave idempotente fija de esa prueba autorizada. No cambiarla ni crear nuevas pruebas pagadas sin autorización. La opción `--resume-before-provider` solo reanuda ese mismo trabajo si falló por procesamiento, sin resultado y sin reserva de proveedor; nunca repite una llamada ya reservada. El fallo inicial por ruta de modelos no llegó al proveedor; la evidencia final acredita una sola llamada real.

## Uso en este equipo

1. Abrir `http://127.0.0.1:8000/` en el navegador o, en VS Code, ejecutar **Simple Browser: Show** y pegar esa dirección.
2. Conectar con `API_READER_TOKEN` de `.env`. No usar la contraseña SQL. El token permanece en memoria y se elimina del campo de entrada.
3. Elegir el mes publicado y la vista estratégica u operativa. El final del rango de fecha es exclusivo. Calidad por regla se refiere al archivo completo. Alertas responden a fecha y origen, nunca a destino/pago.
4. Abrir una alerta para ver evidencia, origen de la explicación, hipótesis, verificaciones y limitaciones. Consultar explicaciones guardadas no consume llamadas al proveedor.

El worker se dejó con `AI_ENABLED=false` en la verificación de cierre para evitar gastos nuevos. Las siete explicaciones reales existentes siguen visibles. No volver a ejecutar los scripts externos de T-068 ni crear trabajos de explicación sin autorización para llamadas nuevas. El usuario decidió conservar la clave actual; ese riesgo está documentado en el acta, sin copiar la clave.

## Arranque y reconstrucción

Para incorporar otro mes, seguir [la operación mensual del README](../README.md#incorporar-otro-mes): declarar `period=YYYY-MM` y un archivo local compatible, o adquisición oficial, en la API autenticada. Seguir el job hasta `succeeded` antes de seleccionar su publicación. La ingesta crea Bronze/Silver/Gold y snapshot; copiar un archivo, ejecutar únicamente el CLI legacy `src/dw.py load` o refrescar el navegador no sustituye ese pipeline. Recargar la página permite descubrir publicaciones nuevas. Los análisis se solicitan aparte por snapshot; un mes sin análisis se muestra explícitamente como tal.

Requisitos verificados: Python 3.14.7, Docker Compose, SQL Server 2022, ODBC Driver 18; puertos SQL 14330 y API 8000 en loopback. Utilizar los locks y digests del repositorio.

```powershell
# Crear .env solo cuando no exista; completar las credenciales localmente.
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip --isolated install --only-binary=:all: --require-hashes -r requirements-dev.lock
docker compose up -d sqlserver
.\.venv\Scripts\python.exe infra/docker/prepare_phase_b.py --database TransitBI
.\.venv\Scripts\python.exe infra/docker/migrate.py render
docker build -f infra/docker/Flyway.Dockerfile -t transit-bi-migrate:13.13.0 .cache/flyway
.\.venv\Scripts\python.exe infra/docker/migrate.py migrate
.\.venv\Scripts\python.exe infra/docker/prepare_phase_b.py --database TransitBI --attach-roles
.\.venv\Scripts\python.exe infra/docker/prepare_api_tokens.py
```

Configurar `SQL_USER`/`SQL_PASSWORD` de la aplicación con su cuenta no administrativa, las imágenes locales de `.env` y las cuentas separadas para API/worker/Power BI. Aceptar los términos de SQL Server antes de `ACCEPT_EULA=Y`. No imprimir `.env` ni `docker compose config` con sus secretos. Validar la configuración con `docker compose --profile application config --quiet`.

Construir la imagen Python con `docker build -f infra/docker/Dockerfile --build-arg TRANSIT_CODE_COMMIT=<commit> -t transit-bi-python:final .`, establecer `TRANSIT_PYTHON_IMAGE` y `TRANSIT_MIGRATE_IMAGE` a las imágenes construidas y ejecutar `docker compose --profile application up -d api worker`.

`infra/bi/verify_runtime.py` conserva el procedimiento del cierre histórico 5.1 y escribe su evidencia histórica; no usarlo para sobrescribir el cierre con otra versión. La actualización local actual del chat se acredita en `infra/bi/deploy_chat.py` y EV-T-087. La API debe retornar 200 en `/health/live` y `/health/ready`; readiness exige veinte migraciones SQL y no comprueba Azure.

## Datos, refresh y reintentos

Conservar los originales en `data/raw/`. No reemplazar bytes ni borrar Bronze/Silver. Ingestas nuevas requieren un nombre local permitido o adquisición oficial y una `Idempotency-Key`. Consultar `/docs` para los cuerpos estrictos y permisos. POST encola; GET consulta el resultado. Un mismo archivo reutiliza su identidad/checkpoint y una clave con otro cuerpo devuelve 409.

El dashboard fija el snapshot al conectarse. Cambiar filtros no cambia esa identidad. Para adoptar otra publicación, abrir una sesión nueva. Las alertas siempre deben pertenecer al snapshot seleccionado. La exportación CSV contiene agregados de la selección e identifica el snapshot; no exporta originales ni tokens.

Ante `retry_wait`, consultar el trabajo antes de enviar otra clave. El lease se recupera al caducar y hay como máximo tres reclamaciones. Fallos de calidad/publicación conservan Gold anterior. Un fallo de explicación no cambia la alerta ni sus valores. No ejecutar `clean`, `repair`, `DROP DATABASE` ni recrear volúmenes para reintentar.

## Backup y restauración

Guardar backups SQL con `COPY_ONLY,CHECKSUM` dentro de un destino protegido; no subir `.bak` a Git. Conservar los originales y un manifiesto de hashes aparte del backup SQL. SQL y processed usan volúmenes persistentes; reiniciar contenedores no los elimina.

`python tests/integration/test_restore.py` acredita el procedimiento sobre una base sintética existente: backup con checksum, RESTORE a un nombre nuevo sin REPLACE, cotejo de conteos y snapshots y DBCC CHECKDB. La evidencia vigente de CI está en `docs/evidence/final/restore.json`. Nunca restaurar encima de TransitBI como parte de una comprobación.

## Verificación y mantenimiento

- Unitarias/lint: `python -m pytest tests/unit -q` y `python -m ruff check src tests infra`.
- Contratos/SQL desde vacío: `python tests/integration/test_warehouse.py`; proveedor simulado, sin consumo externo.
- Presupuesto IA: `python tests/integration/test_ai_budget.py`; veintiuna alertas sintéticas, sin llamadas reales.
- Revisión visual: `python tests/integration/test_browser.py`; Edge local y token reader únicamente en memoria.
- Conciliación documental: `python docs/evidence/reconciliation/reconcile.py`; no vuelve a ejecutar el ETL ni el proveedor.
- Herramientas de documentos aisladas en `.cache/document-tools`, fijadas en `infra/reporting/requirements.lock`.

No regenerar evidencias históricas para cambiar su resultado. Archivar pruebas nuevas con fecha, comando, versiones y hash/commit. La disponibilidad futura del proveedor o el precio vigente no quedan garantizados por una llamada histórica.
