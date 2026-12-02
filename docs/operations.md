# Operación local de fase B

T-011 a T-022; OB-008; RNF-002, SEG-004, SEG-009. Nunca ejecutar `down -v`,
`Flyway clean`, `repair` o un reset para resolver un problema de inicio.

## Instalación y migración

Preparar `.env` con las variables del ejemplo y levantar solo SQL. El bootstrap
crea las bases/logins explícitamente; Flyway nunca conecta como sa.

```powershell
docker compose up -d sqlserver
python infra/docker/prepare_phase_b.py
python infra/docker/migrate.py render
docker build -f infra/docker/Flyway.Dockerfile -t transit-bi-migrate:13.13.0 .cache/flyway
docker build -f infra/docker/Dockerfile -t transit-bi-python:phase-b .
python infra/docker/migrate.py info
python infra/docker/migrate.py migrate
python infra/docker/migrate.py validate
python infra/docker/prepare_phase_b.py --attach-roles
docker compose --profile application config --quiet
```

La imagen Python usa el mismo conjunto de versiones/hashes del lock de desarrollo,
instalado y comprobado independientemente en Linux. `requirements-linux-py314.lock`
es una selección completa validada por construcción real, no una afirmación de
compatibilidad basada únicamente en Windows. Incluye herramientas de desarrollo
para esta entrega académica. Imagen base Python y base Flyway están fijadas por
digest; ODBC 18.6.1.1-1 está fijado. Los paquetes del sistema se resuelven contra
repositorios firmados: una reconstrucción puede producir otro digest, que deberá
validarse antes de sustituir las imágenes locales fijadas en `.env`.

Los IDs/digests de las imágenes propias usadas constan en la evidencia de
adopción. Si se reconstruyen con otro ID, no editar silenciosamente la evidencia
previa: comprobarlas y actualizar la configuración local deliberadamente.

SQL y API publican solo loopback. Certificado autofirmado y `TrustServerCertificate`
son una excepción explícita del laboratorio local; la conexión sigue cifrada.
La documentación de instalación ODBC es la [guía oficial Microsoft](https://learn.microsoft.com/sql/connect/odbc/linux/installing-the-microsoft-odbc-driver-for-sql-server-on-linux).
Flyway verifica [checksums](https://documentation.red-gate.com/flyway/reference/commands/validate).

API/worker están declarados en perfil `application`, con comandos y dependencias
de SQL saludable/migraciones terminadas. **No activar este perfil antes de
T-025/T-029**: sus entrypoints todavía no existen. T-022 verifica configuración
y migrador reales, sin simular servicios futuros.

## Persistencia y respaldo

`sqlserver_data` conserva `/var/opt/mssql`; `processed_data` es independiente;
`data/raw` permanece en el host. Reiniciar un contenedor no elimina esos datos.
La fase B comparó conteos, sumas y permisos antes/después de migrar y reiniciar.

Para un respaldo de laboratorio, un administrador local puede ejecutar en SQL:

```sql
BACKUP DATABASE TransitBI TO DISK=N'/var/opt/mssql/data/TransitBI_manual.bak'
WITH COPY_ONLY, CHECKSUM;
RESTORE VERIFYONLY FROM DISK=N'/var/opt/mssql/data/TransitBI_manual.bak' WITH CHECKSUM;
```

Copiar ese backup a almacenamiento local protegido fuera del volumen del motor;
no versionarlo. Para restaurar, usar una instancia/base aislada, inspeccionar
`RESTORE FILELISTONLY` y asignar rutas nuevas con `MOVE`; no usar `WITH REPLACE`
sobre TransitBI. Verificar las capas y hashes de originales antes de apuntar
Power BI a la restauración. Estos son pasos operativos: **la prueba completa
backup/restauración sigue en T-078**, no fue ejecutada en esta fase.

## Evidencias

`python tests/integration/validate_phase_b.py` usa exclusivamente
`TransitBI_phase_b_test` y revierte sus filas sintéticas. La validación explícita
`python infra/docker/verify_phase_b.py` migra la base real, crea una base vacía
de control y reinicia brevemente SQL; se ejecutó una vez para la evidencia de
adopción. No necesita ejecutarse en cada import o arranque del producto.

## Actualización: pipeline operativo

T-025/T-029 ya verificaron salud y worker real. Se puede activar el perfil con
`docker compose --profile application up -d api worker`. El migrador debe
completar las quince versiones antes del arranque. La API expone salud pública y
rutas de negocio `/api/v1` con bearer reader/operator; ver ADR-0012.

Al construir la imagen, fijar `--build-arg TRANSIT_CODE_COMMIT=<commit probado>`.
El valor queda en la imagen y en IngestionRun. El verificador runtime prepara
únicamente el propietario UID 10001 del volumen processed antes del arranque;
no elimina archivos ni monta SQL/raw en ese bootstrap. Imágenes verificadas e
IDs locales constan en `docs/evidence/pipeline/runtime.json`.

El pipeline mensual fue ejecutado por la cola/worker real. Se mantiene la tabla
de hechos compatible con Power BI y se añaden snapshots y hechos de calidad.
No ejecutar limpiezas de Bronze/Silver para reintentar: el cargador reanuda
checkpoint y la clasificación actualiza/inserta conservando causas por run.

## API y detección

Las credenciales HTTP `API_READER_TOKEN` y `API_OPERATOR_TOKEN` están en `.env`; no son contraseñas de SQL ni se comparten con Power BI. La API usa transit_api; el worker transit_worker. Reader permite GET; operator también POST. Sin token: 401; reader en POST: 403. CORS permanece deshabilitado.

Consultar `http://127.0.0.1:8000/docs`. Un POST nuevo requiere `Idempotency-Key` y devuelve 202/Location; repetirlo completo devuelve 200/reused. El worker aplica la configuración versionada anomaly-v1 al snapshot indicado. Referencia insuficiente produce not_evaluable y no una alerta. Una zona técnica -1 se excluye de detección y se informa su cobertura.

La evidencia de runtime actual está en `docs/evidence/api-anomalies/runtime.json`; la de catorce migraciones en pipeline/runtime.json se conserva como registro histórico. `python infra/docker/verify_api_anomalies_runtime.py` construye y activa explícitamente las imágenes actuales y aplica únicamente migraciones versionadas pendientes; compara los conteos y total Gold antes/después. No ejecutar clean/repair ni reiniciar volúmenes para actualizar.
