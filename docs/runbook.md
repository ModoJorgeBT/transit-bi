# Operación y recuperación — Transit BI

Entrega visual principal: HTML. Modelo TMSL/M/DAX conservado. Contrato 5.2.0; ADR-0013/0014. Los resultados iniciales de cierre 5.1 se conservan como baseline.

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

`python infra/bi/verify_runtime.py` realiza la actualización y prueba de reinicio explícitas, preserva volúmenes y deshabilita IA para esa ejecución. No es un import ni un reset. La API debe retornar 200 en `/health/live` y `/health/ready`; readiness exige dieciocho migraciones SQL.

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
