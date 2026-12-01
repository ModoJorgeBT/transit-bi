# Entorno local verificado

Fecha de preparación: 2026-12-01. Decisiones del usuario: utilizar Python 3.14 existente, SQL Server en Docker y contraseñas generadas almacenadas exclusivamente en `.env`.

| Componente | Resultado |
| --- | --- |
| Python del entorno `.venv` | 3.14.7, Windows x64 |
| PyArrow | 23.0.1 |
| PyODBC | 5.5.0 |
| python-dotenv | 1.2.4 |
| Dependencias | `pip check` sin conflictos; versiones exactas en `requirements-windows-py314.lock` |
| Parquet local | Metadatos: 2 964 624 filas, 19 columnas; lectura de un lote de 1 024 filas verificada |
| Código importado | `src/dw.py` analizado sintácticamente sin ejecutar el CLI |
| Driver | ODBC Driver 18 for SQL Server detectado por PyODBC |
| Motor Docker | SQL Server 2022, versión 16.0.4325.4, Developer Edition |
| Dirección desde Windows | `127.0.0.1,14330` |
| Dirección para futuros contenedores de la misma red | `sqlserver,1433` |
| Cuenta de conexión local | `transit_app`; sin sysadmin ni permiso para crear bases |
| Persistencia | Volumen Compose `transit-bi_sqlserver_data` |

Imagen fijada:

```text
mcr.microsoft.com/mssql/server:2022-CU28-ubuntu-22.04@sha256:4525e3efac9f3e241cb003bb2ff2a82818b502f37e12049d788b1a9fa7e13b7f
```

`requirements.txt` conserva los rangos del paquete original. El archivo lock de esta preparación fija únicamente sus tres librerías para Windows/Python 3.14; no acredita todavía el conjunto futuro FastAPI/Pydantic ni la imagen Python Linux de la arquitectura.

Actualización T-003/T-004: el lock inicial anterior se conserva como baseline. `requirements-dev.lock` fija además las herramientas y dependencias de plataforma Windows; su instalación con hashes, wheel e imports de FastAPI/Pydantic/ODBC fueron verificados en un entorno limpio dentro de `.venv`. [Evidencia actual](../evidence/T-003/validation.json) y [reproducción](../development.md). No acredita aún imagen Linux, servidor API, migrador ejecutado ni CI.

## Uso desde PowerShell / Visual Studio Code

En VS Code seleccionar `.venv\Scripts\python.exe` mediante **Python: Select Interpreter**. Cada terminal conserva su propio entorno; la activación efectuada por otra terminal no se propaga a VS Code.

PowerShell bloqueó `Activate.ps1` con la política actual. No se cambió esa política. Se puede utilizar el entorno directamente:

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip check
# Para reconstruir estas versiones en otro entorno Windows/Python 3.14:
.\.venv\Scripts\python.exe -m pip install -r requirements-windows-py314.lock
```

La activación es una comodidad para resolver `python` en PATH; no es necesaria para ejecutar este intérprete. `hashlib` y `csv` forman parte de la biblioteca estándar y se verificaron por importación.

## Conexión y alcance de los permisos

`.env` contiene las contraseñas generadas, SQL_AUTH=sql, SQL_SERVER=127.0.0.1,14330 y SQL_USER=transit_app. No se imprimieron ni versionaron secretos. `.env.example` permanece sin contraseñas y conserva la configuración de ejemplo del proyecto.

`sa` se utilizó para bootstrap del login, los scripts completos 00/01 y el rol Bronze, además del healthcheck del motor. La carga y su validación se ejecutaron con `transit_app`, sin permisos de sysadmin ni db_owner. El helper inicial `infra/docker/bootstrap_local_login.py` verifica conexión a `master`; el helper posterior `infra/docker/initialize_bronze.py` aplica únicamente 00/01 y concede el rol acotado `transit_bronze_loader`. El resto de roles/migraciones de T-014 sigue pendiente.

No ejecutar `src/dw.py init` con `transit_app`: no tiene permiso para crear bases ni aplicar DDL. Bronze/Silver conservan 2 964 624 filas; Gold contiene 2 963 720 hechos con seis dimensiones. La cuenta ejecuta `gold.usp_build` mediante `transit_gold_builder`, sin sysadmin, db_owner ni DELETE directo. Las cuatro vistas 04 y la auditoría 05 ya se ejecutaron y verificaron; reportes y demás plataforma siguen pendientes. El rol `transit_analytics_reader` agrega SELECT sobre las vistas, pero el usuario actual conserva sus roles ETL y no es una identidad puramente de lectura.

El uso local de `SQL_TRUST_CERT=yes` mantiene cifrado pero omite la validación del certificado autofirmado del servidor. No trasladar esa excepción a un entorno externo.

## Evidencia y limitaciones

- [python-validation.json](python-validation.json): versiones, driver, metadatos y lectura por lotes.
- [sql-connection-validation.json](sql-connection-validation.json): SELECT de versión/permisos desde la cuenta del proyecto, sin secretos.
- [Evidencia posterior de creación y carga Bronze](../evidence/bronze/README.md): scripts 00/01 completos, carga mensual y 18 comprobaciones. Los JSON de preparación inicial conservan su estado histórico anterior a crear el warehouse.
- [Evidencia Silver](../evidence/silver/README.md): políticas `silver-mvp-v2`, 34 casos sintéticos y 19 comprobaciones sobre el mes real; no se ejecutó Gold.
- [Evidencia posterior Gold](../evidence/gold/README.md): 03 completo, seis dimensiones, carga real/reproceso y rollback en prueba aislada. Los informes anteriores conservan su estado histórico al ejecutarse cada fase.
- [Vistas y auditoría](../evidence/views/README.md): cuatro vistas creadas, 05 completo y controles adicionales por registros y grupos; 25 comprobaciones reales y 21 sintéticas aprobadas, sin DML sobre los datos reales.
- [Permisos de Power BI](powerbi-connection.json) y [confirmación posterior Desktop](powerbi-tcp-diagnostic.json): cuenta dedicada SELECT y Navegador/tablas visibles confirmados por el usuario. Modelo, importación y refresh no están acreditados.
- [Estado conciliado por tarea](../task-reconciliation.md): separa resultados históricos, confirmación humana, inspección actual y pendientes. Los informes anteriores que indican “no se ejecutó Gold” describen la fase Silver de aquel momento, no el estado actual del proyecto.
- T-003/T-004 tienen evidencia posterior de cierre de herramientas/inventario; T-012/T-014 mantienen avances parciales. Linux/CI, migraciones, resto de identidades SQL y verificaciones completas siguen pendientes. T-006 resolvió posteriormente las 36 incidencias de lint con evidencia de equivalencia; la ejecución remota de CI y el resto del MVP siguen pendientes.
- La instancia `MSSQLSERVER` instalada en Windows permanece sin cambios. El contenedor usa otro puerto para separarlo de esa instalación.

Comandos de operación desde la raíz:

```powershell
docker compose --env-file .env -f docker-compose.yml ps
docker compose --env-file .env -f docker-compose.yml stop sqlserver
docker compose --env-file .env -f docker-compose.yml up -d sqlserver
```

El volumen contiene el estado SQL; no eliminarlo al detener o recrear el contenedor.
