# Transit BI

Plataforma académica para analizar viajes de taxis de Nueva York: patrones de movilidad, indicadores económicos y operativos, anomalías y alertas N1 explicadas por IA.

El MVP contempla taxis amarillos de enero de 2024, SQL Server, procesamiento histórico por lotes, FastAPI y dos dashboards de Power BI. La arquitectura de referencia está en [Arquitectura Proyecto.jpeg](docs/architecture/Arquitectura%20Proyecto.jpeg).

## Estado y metodología

Seguimiento conciliado: [alcance verificado y faltante de cada tarea](docs/task-reconciliation.md), [matriz de trazabilidad](docs/validation.md) y [registro estructurado](docs/task-status.csv). La conciliación documental no sustituye pruebas funcionales nuevas ni cierra tareas incompletas.

T-001 a T-008 verificadas por alcance: herramientas/fixtures, [CI inicial real verde](https://github.com/ModoJorgeBT/transit-bi/actions/runs/46750060317), [perfil completo local](docs/data-profile.md) y [contratos versionados](docs/data_dictionary/contracts/README.md). T-007/T-008 amplían la suite local a 141 pruebas; la evidencia histórica de esas tareas no verificaba procedencia; posteriormente la descarga oficial coincidió con el SHA-256 original (T-031). Ver [desarrollo](docs/development.md) y [fixtures](tests/fixtures/README.md). El CI inicial no acredita integración SQL, API, IA, DAX ni todo el MVP.

El repositorio contiene un núcleo Data Warehouse local ejecutado y validado. Bronze/Silver conservan **2 964 624 filas**; Gold contiene **2 963 720 elegibles** con seis dimensiones. Las cuatro vistas iniciales están creadas y `05_validate.sql` se ejecutó completo: conciliación **OK**, 25 comprobaciones reales y 21 controles sintéticos aprobados. Ver evidencias de [Bronze](docs/evidence/bronze/README.md), [Silver](docs/evidence/silver/README.md), [Gold](docs/evidence/gold/README.md) y [vistas/auditoría](docs/evidence/views/README.md). Migraciones V001–V015, API autenticada, worker, snapshots y detección determinista están operativos y verificados. El proveedor IA y los dashboards/modelo DAX contractuales mantienen sus tareas posteriores; no se declara completo el MVP.

El entorno de desarrollo tiene Python 3.14.7 y SQL Server Docker con conexión ODBC verificada. La cuenta `transit_app` no tiene permisos administrativos; usa roles acotados para Bronze, Silver y Gold. Ver [estado del entorno](docs/environment/README.md). Se cargaron las 265 zonas del CSV sin borrar registros existentes; Gold incluye además el miembro desconocido -1. El calendario tiene 32 días, del 1 de enero al 1 de febrero de 2024, para cubrir destinos del mes siguiente.

| Documento | Propósito |
| --- | --- |
| [intent.md](intent.md) | Intención estratégica, objetivos, alcance y MVP. |
| [spec.md](spec.md) | Contrato funcional y técnico con requisitos identificados. |
| [plan.md](plan.md) | Tareas, dependencias, verificaciones y evidencias. |
| [AGENTS.md](AGENTS.md) | Reglas de trabajo para agentes. |
| [docs/adr/](docs/adr/README.md) | Decisiones arquitectónicas y sus consecuencias. |

La cadena de trazabilidad es **Objetivo → Requisito → Tarea → Código → Prueba → Evidencia**. Las tareas permanecen pendientes hasta obtener la evidencia descrita en `plan.md`.

## Estructura

La carpeta actual es la raíz lógica `transit-bi/`; no se necesita crear otra carpeta anidada con ese nombre.

```text
transit-bi/
├── intent.md
├── spec.md
├── plan.md
├── README.md
├── AGENTS.md
├── .gitignore
├── .env.example
├── docker-compose.yml
├── .github/
│   ├── copilot-instructions.md
│   ├── agents/
│   └── workflows/
├── src/
│   ├── ingestion/
│   ├── transformation/
│   ├── data_quality/
│   ├── api/
│   ├── monitoring/
│   └── ai_agent/
├── sql/
│   ├── staging/
│   ├── silver/
│   ├── warehouse/
│   ├── views/
│   └── migrations/
├── data/
│   ├── raw/
│   ├── processed/
│   └── samples/
├── powerbi/
│   ├── transit-bi.pbip
│   ├── model/
│   └── measures/
├── tests/
│   ├── unit/
│   ├── integration/
│   └── data_quality/
├── infra/
│   ├── docker/
│   └── terraform/
└── docs/
    ├── architecture/
    ├── data_dictionary/
    └── adr/
```

Las carpetas vacías llevan `.gitkeep` para conservarse en Git. Los directorios auxiliares previstos en el plan se crearán cuando se implemente su tarea.

## Servicios locales

El archivo Compose inicial define **SQL Server** con volumen persistente, healthcheck y puerto restringido a `127.0.0.1`. Los servicios `migrate`, `api` y `worker` se agregarán en T-022, T-025 y T-029; no tienen implementaciones ficticias en esta base.

1. Instalar Docker con soporte para contenedores Linux y comprobar la compatibilidad del equipo conforme a DEC-002.
2. Si `.env` no existe, copiar la plantilla: `if (-not (Test-Path .env)) { Copy-Item .env.example .env }`. Conservar el archivo existente si ya contiene la configuración local.
3. Configurar en `.env` una contraseña local robusta para `MSSQL_SA_PASSWORD` y `ACCEPT_EULA=Y` tras revisar los términos de SQL Server. Dejar los tokens fuera de Git.
4. La plantilla ya fija `SQLSERVER_IMAGE` por tag y digest verificados durante la preparación del entorno. Conservar ese identificador o documentar y verificar cualquier cambio conforme a T-004.
5. Validar: `docker compose --env-file .env -f docker-compose.yml config --quiet`.
6. Iniciar SQL: `docker compose --env-file .env -f docker-compose.yml up -d sqlserver`.
7. Consultar estado con `docker compose ps`; detener conservando el volumen con `docker compose down`.

El Compose base inicia el motor. Se aplicaron 00/01 originales, 02 adaptado sin DELETE y 03 original completo mediante los helpers `infra/docker/initialize_bronze.py`, `initialize_silver.py` e `initialize_gold.py`. El sistema completo de migraciones del plan sigue pendiente. `sa` se reserva para bootstrap y healthcheck; cargas y transformaciones se ejecutaron con `transit_app` y los futuros servicios usarán identidades separadas.

## Datos, seguridad y Power BI

- El original local está en `data/raw/yellow_tripdata_2024-01.parquet`. No se modifica ni se incorpora a nuevos commits. La procedencia y el contenido se verificarán en T-007 y T-032.
- `.gitignore` excluye raw, processed, Parquet, credenciales, entornos virtuales, pesos, backups SQL, estado Terraform y cachés Power BI. `data/samples/` queda reservado a fixtures pequeños y sintéticos, preferiblemente CSV/JSON.
- Si un archivo ya estaba seguido por Git, ignorarlo no elimina sus versiones anteriores del historial. Esta organización retira el Parquet del índice para futuros commits; no reescribe historial ni publica cambios.
- `powerbi/transit-bi.pbip` es un descriptor inicial sin artefactos de reporte. T-069/T-070 lo completarán desde Power BI Desktop con reporte y modelo reales. El formato PBIP separa definiciones de reporte/modelo en archivos de texto: [documentación de Microsoft](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-overview).
- `infra/terraform/` reserva una posible evolución; no define recursos cloud ni autoriza despliegues fuera del MVP local.

## Siguiente trabajo

Seguir las dependencias de [plan.md](plan.md), empezando por registrar evidencias de la base, configurar Python y perfilar el archivo. La existencia de carpetas o plantillas no permite marcar una tarea completa sin su verificación.

## Paquete Data Warehouse incorporado

Se incorporaron `requirements.txt`, `src/dw.py`, `sql/00_database.sql` a `sql/05_validate.sql` y `powerbi/medidas.dax` desde `TRANSIT_BI_DataWarehouse.zip`, conservando sus bytes. `intent.md`, `spec.md` y `plan.md` se conservaron sin cambios durante esta importación.

- [Informe de incorporación y diferencias con SDD](docs/imports/TRANSIT_BI_DataWarehouse/README.md).
- [README original del paquete](docs/imports/TRANSIT_BI_DataWarehouse/README.package.md), conservado como documentación de origen, no como instrucciones ejecutadas ni cambios aprobados al contrato.
- [Manifiesto de archivos y hashes](docs/imports/TRANSIT_BI_DataWarehouse/manifest.json).

La plantilla `.env.example` mantiene las variables existentes y añade `SQL_SERVER`, `SQL_DRIVER`, `SQL_AUTH`, `SQL_USER`, `SQL_PASSWORD` y `SQL_TRUST_CERT` que utiliza el CLI. Durante la importación se creó `.env` sin credenciales; posteriormente, por decisión del usuario, se generaron contraseñas guardadas únicamente en ese archivo local. La plantilla pública continúa sin secretos. El CLI se ejecutará desde el host con `SQL_SERVER=127.0.0.1,14330`; esto es distinto de `sqlserver,1433` para futuros contenedores. No se copió ninguna contraseña del paquete.

El ZIP no incluía datos. Se conservó el Parquet local y se descargó `data/raw/taxi_zone_lookup.csv` desde la URL oficial del catálogo, comprobando encabezados y unicidad de 265 LocationID. Ambos archivos permanecen excluidos de Git. Las dependencias del paquete tienen rangos de versión, no un lockfile reproducible.

La importación inicial conservó el paquete sin ejecutarlo. Después el usuario autorizó las capas y vistas/auditoría. El SQL 02 se adaptó sin DELETE; su original permanece en `docs/imports/TRANSIT_BI_DataWarehouse/02_silver.original.sql`. Los scripts 03, 04 y 05 se ejecutaron completos y sin cambios. El reemplazo transaccional solicitado se limita a hechos Gold del archivo; no borra Bronze/Silver. La revisión 4.1.0 del contrato documenta el alcance de las vistas y los controles de auditoría. Las discrepancias descritas al importar son históricas.

## Consultas analíticas y auditoría

Disponibles: `gold.v_daily_kpi` (31 días con viajes), `gold.v_hourly_zone` (77 504 grupos), `gold.v_routes` (26 308 pares) y `audit.v_reconciliation` (estado por archivo). Cada agregado reconcilia con 2 963 720 registros y USD 79 411 248,85 de importe firmado. No equivale a utilidad ni a todos los KPI filtrados de negocio.

El rol `transit_analytics_reader` concede SELECT sobre esas cuatro vistas. El usuario ETL actual conserva sus otros roles; la identidad dedicada para Power BI todavía debe configurarse. Los detalles de grano, NULL, promedios y límites están en [el contrato de vistas](docs/data_dictionary/analytical-views.md).

Validación reproducible de solo lectura:

```powershell
.\.venv\Scripts\python.exe tests/integration/validate_analytics_views.py
```

Ejecuta todo `05_validate.sql` y añade comparación de posiciones/valores entre capas y de todos los grupos contra el hecho. Esto detecta alteraciones compensadas que una suma global no revela. Para consultas manuales complementarias está `sql/views/validate_views.sql`.

## Catálogos verificados — T-009/T-010

El CSV oficial de zonas coincide por SHA-256 con el original local (265 zonas). Contrato, manifiesto real y pruebas: [T-009](docs/evidence/T-009/evidence.md). Los códigos observados de enero tienen referencias congeladas y fuentes documentadas: [T-010](docs/catalog-decisions.md). Proveedor 6 queda históricamente desconocido; la incorporación de estas referencias a SQL se hará mediante las tareas de migración/dimensiones. Verificación offline: `python docs/evidence/T-009/verify_catalogs.py`.

## Fase B — infraestructura y migraciones verificadas

T-011 a T-022 completas: once migraciones Flyway versionadas, roles separados y estructuras operativas/calidad/snapshots/alertas. SQL existente y conexión Power BI conservados; 51 controles SQL y 199 unitarias aprobados. Imagen Linux Python/ODBC probada y persistencia tras reinicio comprobada. API/worker quedan declarados para fase C, sin afirmar que ya arranquen. [Operación](docs/operations.md), [permisos](docs/sql-permissions.md), [decisión de adopción](docs/adr/0010-additive-flyway-adoption.md) y [evidencia real](docs/evidence/phase-b/adoption.json).

## Pipeline modular operativo — T-030 a T-047

Ingesta UUID con checkpoint, reglas DQ persistidas, compuerta 5 %, publicación transaccional y snapshots de viajes/calidad verificados con fixtures y el mes completo. Se mantienen 2963720 viajes Gold de 2964624 filas recibidas; originales sin cambios. API/worker y salud están operativos en Compose; autenticación/contratos HTTP de negocio siguen en T-026/T-027. [Evidencias, comandos y límites](docs/evidence/pipeline/README.md).

## API y alertas verificadas — fases G/H

T-048–T-061 y dependencias T-026/T-027 cerradas. API en `http://127.0.0.1:8000/docs`, con bearer reader/operator independientes guardados únicamente en `.env`. Generar solo los faltantes mediante `python infra/docker/prepare_api_tokens.py`; no copiar tokens a documentación ni Git.

GET `/api/v1/publications` devuelve el snapshot activo. `/api/v1/metrics?snapshot_id=<UUID>` expone métricas y denominadores. POST `/api/v1/analyses` con `snapshot_id`, `ruleset_version=anomaly-v1` e `Idempotency-Key` encola el análisis; consultar después `/api/v1/analyses/<analysis_id>` y `/api/v1/alerts?analysis_id=<UUID>`.

El detector aplica demanda, importe y duración sobre snapshots publicados; sus alertas son retrospectivas y conservan soportes, referencias y umbrales. El resumen actual es una plantilla determinista identificada, sin proveedor LLM habilitado. [Evidencias y reproducción](docs/evidence/api-anomalies/README.md): 284 unitarias y 70 controles SQL/ASGI, con runtime Docker y Gold preservado.
