# Spec — Transit BI

**Versión del contrato:** 5.3.0.
**Estado:** contrato vigente de entrega; implementación y límites acreditados en la matriz y evidencias.
**Fecha:** 2026-12-08.
**Documentos de origen:** [intent.md](intent.md) y `docs/architecture/Arquitectura Proyecto.jpeg`.  
**MVP:** taxis amarillos, procesamiento histórico por lotes mensuales; baseline `2024-01` y soporte de otros meses compatibles mediante T-086.

## Alcance visual autorizado — 2026-12-02

Conforme a ADR-0013, HTML es la visualización principal para T-069–T-076, BI-012–BI-015 y CA-005. Se mantienen el modelo dimensional, relaciones y fórmulas DAX de BI-001–BI-011. El refresh principal se verifica vía Gold/API con IDs fijados; las medidas DAX se acreditan con su evidencia nativa. No se exige ni se declara un reporte PBIP terminado para esta entrega. Todos los controles de población, filtros, unidades, trazabilidad y seguridad siguen vigentes. La no rotación de la clave Azure es un riesgo aceptado por el usuario, no una remediación.

## Soporte multimes — T-086

El período se recibe como YYYY-MM válido y se valida en servidor. API-002 acepta meses calendáricos distintos del baseline; DQ-003 compara el pickup con el mes de SourceFile, con fin exclusivo calculado y año bisiesto. DAT-001 genera la URL oficial por período sin aceptar URLs del usuario. SourceFile/publicación/caché y dashboard se aíslan por mes. Las columnas físicas compatibles y los límites de catálogos siguen vigentes; un mes nuevo no autoriza interpretar campos nuevos ni mezclar snapshots. Enero conserva su evidencia histórica. Ver ADR-0014.

## 1. Convenciones y autoridad del contrato

### Chat de datos — T-087 (2026-12-08)

| ID | Requisito |
| --- | --- |
| CHAT-001 | El HTML permitirá preguntas independientes de hasta 500 caracteres sobre el snapshot, fechas y zonas aplicados. Mostrará el alcance de cada respuesta, fuentes y límites; cambiar filtros no reinterpretará respuestas anteriores. |
| CHAT-002 | API autenticada reader/operator: POST `/api/v1/bi/questions` con Idempotency-Key encola; GET `/api/v1/bi/questions/{job_id}` consulta. No habrá llamadas Azure ni agregación pesada dentro del POST. |
| CHAT-003 | El worker construirá hechos mediante consultas parametrizadas existentes. Azure seleccionará únicamente IDs de evidencia en JSON estricto; el servidor compondrá la respuesta con textos y cifras originales. Rechazará referencias desconocidas, duplicadas o JSON inválido. Sin SQL libre, herramientas externas ni historial conversacional enviado al modelo. |
| CHAT-004 | Usar `AI_CHAT_ENABLED`, independiente de `AI_ENABLED`. Máximo global de 20 preguntas nuevas por día UTC, reservado transaccionalmente; reenvío idempotente no consume otra reserva. Máximo una llamada por trabajo, sin reintento automático tras reserva de proveedor, para evitar cobros duplicados ante lease/reinicio. Timeout 30 s, contexto 6000 caracteres y salida 800 tokens. |
| CHAT-005 | Persistir resultado, evidencia, versión de prompt, modelo y tokens disponibles en SQL Server. Claves solo en worker; no enviarlas al navegador ni guardarlas en logs. IA desactivada/proveedor fallido no afectará al dashboard. Preguntas fuera de los hechos disponibles responderán con cobertura insuficiente. |

Cobertura: indicadores existentes, día/hora de mayor o menor volumen, cinco zonas principales de origen/destino, tres rutas principales, pagos, conciliación del archivo y conteo de alertas. No cubre datos por viaje, comparaciones entre meses, búsqueda externa, causas, predicción ni consultas arbitrarias. Fechas y zonas se cambian en los filtros del dashboard, no mediante la pregunta. ADR-0015.

| ID | Requisito |
| --- | --- |
| SDD-001 | Los agentes deberán respetar este contrato y sus detalles de sección. `Deberá` indica una obligación verificable; `podrá` indica una opción. |
| SDD-002 | Cada cambio de código, modelo SQL, medida DAX o configuración deberá referenciar los IDs que implementa y la evidencia que los verifica. |
| SDD-003 | Cambios de alcance deberán reflejarse primero en `intent.md`; cambios de contratos, fórmulas, reglas o interfaces deberán versionarse en `spec.md` antes de implementarse. Los IDs retirados no se reutilizarán. |
| SDD-004 | `plan.md` descompondrá esta especificación en tareas sin alterar sus requisitos. Una limitación del entorno se documentará como impedimento, sin sustituir silenciosamente una tecnología o reducir el alcance. |
| SDD-005 | Las versiones exactas de dependencias, imágenes, migraciones, reglas y prompts deberán quedar registradas en artefactos versionados. Los cambios incompatibles incrementarán la versión mayor del contrato. |

Los identificadores RF, RNF, ARQ, DAT, DW, DQ, API, BI, AN, IA, SEG, PR y CA corresponden a requisitos funcionales, no funcionales y contratos especializados. Los detalles debajo de una tabla forman parte de los requisitos referenciados y tienen el mismo carácter obligatorio.

## 2. Requisitos funcionales y no funcionales

| ID | Requisito |
| --- | --- |
| RF-001 | Descargar el Parquet mensual y el catálogo de zonas desde ubicaciones oficiales permitidas, y admitir el Parquet local disponible sin exigir una nueva descarga. |
| RF-002 | Cargar los registros originales en Bronze de SQL Server mediante lotes acotados y con trazabilidad hasta archivo y fila. |
| RF-003 | Evitar cargas y publicaciones duplicadas al reprocesar el mismo archivo, incluso ante solicitudes concurrentes o reinicios. |
| RF-004 | Construir el esquema estrella de Gold a partir de los registros Silver aceptados. |
| RF-005 | Exponer vistas analíticas estables y medidas DAX para los dos dashboards de Power BI. |
| RF-006 | Detectar anomalías de demanda observada, importe promedio y duración promedio con reglas deterministas. |
| RF-007 | Generar y conservar alertas interpretables, con evidencia estadística y explicación del agente IA. |
| RF-008 | Registrar resultados de calidad, rechazos, conteos conciliados y versiones de procesamiento por ejecución. |
| RF-009 | Exponer una API para iniciar trabajos, consultar su estado, consultar indicadores y consultar alertas. |
| RF-010 | Permitir repetir explicaciones fallidas sin recalcular ni duplicar la anomalía original. |
| RF-011 | Responder las ocho preguntas de negocio de `intent.md`, señalando cobertura y limitaciones de datos. |
| RNF-001 | No almacenar credenciales, tokens ni archivos `.env` con valores reales en GitHub, imágenes o logs. |
| RNF-002 | Permitir un despliegue local reproducible de los servicios mediante Docker Compose y migraciones versionadas. |
| RNF-003 | Mantener integridad transaccional de Gold: un error deberá restaurar el estado anterior, sin hechos parcialmente confirmados. En el modelo local el reemplazo por archivo puede bloquear lectores hasta commit; no usar NOLOCK/READ UNCOMMITTED para eludirlo. La disponibilidad de API y las futuras publicaciones versionadas deberán verificarse al implementar esas capacidades, sin prometer lecturas no bloqueantes en esta etapa. |
| RNF-004 | Procesar Parquet por grupos de filas o bloques de hasta 50 000 registros; no materializar el mes completo en memoria de aplicación. El tamaño será configurable y registrado. |
| RNF-005 | Emitir logs estructurados y métricas de duración, filas por etapa, memoria máxima y fallos, sin secretos. |
| RNF-006 | Ejecutar las pruebas automatizadas en CI con datos sintéticos y sin credenciales de desarrollo ni consumo real del proveedor IA. |
| RNF-007 | Mantener las funciones de ingesta, calidad, indicadores y detección utilizables cuando el proveedor IA no esté disponible. |
| RNF-008 | Registrar un benchmark del archivo completo en el equipo de referencia: CPU, RAM asignada a Docker, almacenamiento, versiones, duración por etapa y memoria máxima. No se afirmará un SLA sin medición. |

## 3. Arquitectura y ejecución

```mermaid
flowchart TD
    TLC[Fuente oficial TLC: Parquet y CSV] --> RAW[Archivos originales y manifiestos]
    LOCAL[Parquet local disponible] --> RAW
    API[FastAPI: control y consultas] --> JOB[Cola persistente en SQL Server]
    JOB --> WORKER[Worker Python]
    RAW --> WORKER
    WORKER --> BR[SQL Server: Bronze]
    BR --> SI[SQL Server: Silver y calidad]
    SI --> GO[SQL Server: Gold y publicación]
    GO --> PBI[Power BI Desktop: dos dashboards]
    GO --> DET[Detector estadístico en worker]
    DET --> ALERT[Alertas y evidencia en SQL Server]
    ALERT --> AG[Agente IA mediante adaptador]
    AG --> EX[Explicaciones validadas]
    ALERT --> API
    EX --> API
```

| ID | Requisito |
| --- | --- |
| ARQ-001 | Docker Compose deberá definir `sqlserver`, `migrate`, `api` y `worker`. API y worker podrán compartir imagen, con comandos distintos. No se requiere Redis, Celery ni otro motor de base de datos para el MVP. |
| ARQ-002 | El motor será SQL Server 2022 Developer para desarrollo académico, con imagen fijada por versión y digest antes de implementar. Los servicios Python usarán Python 3.14, FastAPI, Pydantic 2, PyArrow y acceso ODBC parametrizado; las versiones exactas se fijarán en el lockfile. La versión 3.14 reemplaza 3.11 por decisión explícita del usuario; cada dependencia y la imagen Linux deberán comprobar su compatibilidad antes de incorporarse. El servicio migrate utilizará Flyway Community 13.13.0 con JDBC y una imagen propia fijada por digest al implementarse; API y worker usarán Python/ODBC. |
| ARQ-003 | API y worker deberán esperar la disponibilidad real de SQL Server; las migraciones deberán finalizar correctamente antes de aceptar trabajos. Se usarán healthchecks y dependencias de Compose. |
| ARQ-004 | La base `TransitBI` contendrá los esquemas `ops`, `bronze`, `silver` y `gold`; archivos originales y datos SQL tendrán almacenamiento persistente separado del ciclo de vida de contenedores. |
| ARQ-005 | La API solo validará, encolará y consultará. La ingesta, transformación, detección e interpretación correrán en el worker; no dependerán únicamente de tareas en memoria de FastAPI. |
| ARQ-006 | El worker reclamará trabajos mediante una operación SQL atómica, con propietario, lease de 120 segundos y heartbeat cada 30 segundos. Un trabajo interrumpido se recuperará tras expirar el lease sin duplicar efectos. |
| ARQ-007 | El MVP ejecutará un trabajo de datos o análisis a la vez. Cada fase tendrá checkpoints o limpieza transaccional de su staging para reinicios seguros. Los reintentos automáticos tendrán un máximo de tres intentos totales. |
| ARQ-008 | Power BI Desktop se ejecutará fuera de Compose y consumirá SQL Server en modo Import. La actualización será manual y posterior a una publicación válida; Power BI Service y gateway quedan fuera del MVP. |
| ARQ-009 | La estructura del repositorio deberá separar `src/{ingestion,transformation,data_quality,api,monitoring,ai_agent}`, `sql/{staging,silver,warehouse,views,migrations}`, `data/{raw,processed,samples}`, `tests/{unit,integration,data_quality}`, `powerbi/{model,measures}`, `infra/{docker,terraform}` y `docs/{architecture,data_dictionary,adr}`. Los contratos se ubicarán bajo `docs/data_dictionary/contracts/` y la configuración técnica versionada bajo `infra/docker/config/` cuando se implementen. La raíz tendrá `docker-compose.yml`; Power BI usará `powerbi/transit-bi.pbip`. `monitoring` contendrá worker, cola, observabilidad y anomalías; `transformation` contendrá normalización y carga/publicación del warehouse. Los datos voluminosos no se incorporarán a Git. |

Las dependencias de arranque se fundamentan en [Docker Compose: control de inicio](https://docs.docker.com/compose/how-tos/startup-order/). La separación del trabajo pesado sigue la consideración de [FastAPI sobre tareas de fondo](https://fastapi.tiangolo.com/tutorial/background-tasks/). El entorno de referencia deberá comprobar compatibilidad x86-64 y persistencia conforme a [SQL Server en contenedores Linux](https://learn.microsoft.com/en-us/sql/linux/quickstart-install-connect-docker).

La revisión 1.1.0 adapta las rutas a la estructura solicitada por el usuario sin cambiar IDs, endpoints, granos, fórmulas ni reglas de negocio. `sql/staging/` organiza las definiciones de Bronze y `sql/warehouse/` las de Gold; los esquemas SQL siguen llamándose `bronze` y `gold`. El Compose inicial solo declara el motor SQL y el descriptor PBIP aún no tiene artefactos; los cuatro servicios de ARQ-001 y los dashboards siguen siendo requisitos pendientes del producto final. Terraform queda reservado para una evolución y no es requisito de despliegue del MVP.

La revisión 2.0.0 cambia el runtime a Python 3.14 por decisión del usuario, documentada en ADR-0004. Se verificó el entorno Windows con las tres dependencias del CLI y conexión a SQL Server Docker; esto no acredita FastAPI, worker, migraciones ni ejecución del warehouse. Evidencias y versiones en `docs/environment/` y `requirements-windows-py314.lock`. El contrato de datos y los IDs permanecen iguales.

La revisión 3.0.0 adopta la política Silver indicada por el usuario: rechazo por más de 24 horas o distancia inválida, tipos DECIMAL(19,4), duración en segundos, rango de pasajeros 1–6 y persistencia sin DELETE. La sección 6.1 mapea sus IDs a los existentes. Esta revisión no autoriza ejecutar Gold ni sustituye sus requisitos de publicación versionada.

La revisión 4.0.0 registra la autorización posterior de construir Gold con `03_gold.sql` completo: seis dimensiones físicas, hecho por `(file_id,source_row)`, claves naturales, desconocido `-1` y reemplazo transaccional de hechos por archivo. Bronze y Silver no se borran. El núcleo local no conserva snapshots históricos de hechos ni nombres geográficos; las interfaces versionadas y hechos complementarios del contrato siguen pendientes. Ver ADR-0006.

La revisión 4.1.0 incorpora las cuatro vistas iniciales de `04_views.sql` y la ejecución completa de `05_validate.sql`. Las vistas agregadas conservan importes firmados y NULL; no sustituyen los KPI filtrados ni las futuras interfaces de snapshots. La validación añadirá comparación por registro y referencias independientes para detectar inconsistencias que conteos/sumas globales puedan ocultar.

La revisión 5.0.0 incorpora decisiones expresamente aprobadas por el usuario (ADR-0008/0009): -1 como zona técnica desconocida también en detector/API, PR-015 como oráculo semántico aislado sin cambiar DQ-005, y Flyway para el servicio migrate. Se incrementa la versión mayor por el cambio contractual de población del detector. No se migran ni reclasifican datos reales en esta revisión.

## 4. Contratos de datos e ingesta

### 4.1 Fuentes e identidad

| ID | Requisito |
| --- | --- |
| DAT-001 | La fuente de viajes será `https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_YYYY-MM.parquet`, con período calendario validado y URL construida en servidor; zonas: `https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv`. Se registrarán en un manifiesto versionado. La procedencia oficial se verificará contra TLC; un archivo local sin contraste conserva `local_unverified`. |
| DAT-002 | Cada archivo deberá registrarse con `source_file_id` UUID, tipo, nombre, período nominal, modo de adquisición, URL si aplica, bytes, SHA-256, fecha de adquisición UTC, esquema físico observado, número de filas y versión de contrato. El hash se calculará sobre sus bytes, no sobre el nombre. |
| DAT-003 | El archivo local podrá importarse desde una carpeta de entrada configurada; su procedencia se marcará `local_unverified` hasta compararlo con una descarga oficial. No se afirmará que su contenido fue inspeccionado o validado por existir en el repositorio. |
| DAT-004 | El archivo raw será inmutable. Cada fila se identificará por `(source_file_id, source_row_number)`, con número de fila global de base 1 según el orden físico del Parquet. Se conservará un `record_hash` de contenido para señalar coincidencias. |
| DAT-005 | Un SHA-256 ya registrado reutilizará el archivo existente. El mismo período y servicio con un hash diferente devolverá conflicto y requerirá un cambio explícito de versión de fuente; el MVP no reemplazará datos oficiales silenciosamente. |
| DAT-006 | Los posibles duplicados de contenido dentro del archivo se observarán, conservando todas sus filas: la fuente no ofrece un identificador global de viaje que permita borrarlos con certeza. La prevención de recargas usará archivo y fila, no una deduplicación por similitud. |
| DAT-007 | La descarga usará HTTPS, escritura temporal, lectura válida de metadatos Parquet y renombrado atómico al finalizar. Los fallos de red tendrán timeout de conexión de 10 segundos, lectura de 60 segundos y hasta tres intentos totales. |
| DAT-008 | Antes de cargar Bronze se contrastará el esquema físico real con el contrato. La ausencia de una columna obligatoria o una conversión estructural incompatible fallará el lote; columnas adicionales se preservarán y reportarán sin incorporarlas automáticamente a métricas. |
| DAT-009 | El catálogo de zonas deberá validar columnas `LocationID`, `Borough`, `Zone`, `service_zone`, unicidad de `LocationID` y hash de versión. Un catálogo inválido impedirá la publicación. |

Fuentes de referencia: [portal oficial TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) y [diccionario Yellow Taxi](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf). El diccionario publicado puede cubrir años posteriores; el contrato del MVP se limita a 2024 y deberá contrastarse con el esquema local real.

### 4.2 Esquema canónico de viajes — DAT-010

**DAT-010.** Todas las columnas de la siguiente tabla serán obligatorias a nivel de esquema, salvo las indicadas como opcionales. Que exista una columna no implica que su valor pueda ser nulo para todos los indicadores. Bronze conservará el valor original; los tipos indicados corresponden a Silver. Una incompatibilidad individual se tratará según DQ, sin convertir silenciosamente un dato inválido en cero.

La revisión 3.0.0 adopta la tabla física `silver.yellow_trip` y los nombres/precisión solicitados por el usuario. `file_id` y `source_row` conservan la referencia al Bronze del paquete. Los alias del modelo Gold/API podrán mantenerse mediante vistas explícitas; no deberán confundir elegibilidad del registro con elegibilidad de cada KPI.

| Campo de origen | Campo Silver | Tipo SQL canónico | Unidad o dominio |
| --- | --- | --- | --- |
| `VendorID` | `vendor_id` | `int NULL` | Código de origen |
| `tpep_pickup_datetime` | `pickup_at` | `datetime2(6) NULL` | Hora local de Nueva York; nulo conservado como rechazo |
| `tpep_dropoff_datetime` | `dropoff_at` | `datetime2(6) NULL` | Hora local de Nueva York; nulo conservado como rechazo |
| `passenger_count` | `passenger_count` | `bigint NULL` | Entero |
| `trip_distance` | `distance_miles` | `decimal(19,4) NULL` | Millas |
| `RatecodeID` | `rate_code` | `bigint NULL` | Código de origen |
| `store_and_fwd_flag` | `store_and_fwd_flag` | `nvarchar(20) NULL` | Mayúsculas y espacios extremos eliminados |
| `PULocationID` | `pickup_zone_id` | `int NULL` | Código original de zona |
| `DOLocationID` | `dropoff_zone_id` | `int NULL` | Código original de zona |
| `payment_type` | `payment_type` | `bigint NULL` | Código de origen |
| `fare_amount` | `fare_amount` | `decimal(19,4) NULL` | USD |
| `extra` | `extra` | `decimal(19,4) NULL` | USD |
| `mta_tax` | `mta_tax` | `decimal(19,4) NULL` | USD |
| `tip_amount` | `tip_amount` | `decimal(19,4) NULL` | USD |
| `tolls_amount` | `tolls_amount` | `decimal(19,4) NULL` | USD |
| `improvement_surcharge` | `improvement_surcharge` | `decimal(19,4) NULL` | USD |
| `total_amount` | `total_amount` | `decimal(19,4) NULL` | USD |
| `congestion_surcharge` | `congestion_surcharge` | `decimal(19,4) NULL` | USD; columna opcional del contrato general |
| `Airport_fee` | `airport_fee` | `decimal(19,4) NULL` | USD; columna opcional del contrato general |

| ID | Requisito |
| --- | --- |
| DAT-011 | Los timestamps operativos de ejecuciones y alertas serán UTC con sufijo `Z` en JSON. Los de viaje conservarán hora local sin offset, interpretada como `America/New_York`; nunca se usarán la zona de Costa Rica o la del host para agrupar viajes. |
| DAT-012 | El mes analítico se asignará por inicio del viaje. Los registros fuera del período nominal se conservarán en Bronze, se rechazarán para la publicación del MVP y se contabilizarán. Un viaje iniciado en enero y terminado en febrero podrá aceptarse. |
| DAT-013 | Silver almacenará `duration_seconds bigint NULL = DATEDIFF_BIG(SECOND,pickup_at,dropoff_at)`. El umbral de elegibilidad se aplica a ese valor en segundos: 86 400 pasa, más de 86 400 rechaza. `duration_minutes` para análisis se derivará como segundos / 60.0, con al menos seis decimales para cocientes. DATEDIFF cuenta límites de segundo; no se afirmará precisión subsegundo de la duración. El MVP no generalizará la resta local a períodos con cambio horario sin ampliar el contrato. |
| DAT-014 | Códigos integrales representados como flotantes podrán convertirse si no tienen parte fraccionaria y caben en el tipo destino. NaN, infinitos, desbordamientos y fracciones en códigos generarán una observación y un valor canónico nulo. No se redondearán para inventar códigos. |
| DAT-015 | Distancia e importes Silver usarán `TRY_CONVERT(DECIMAL(19,4), valor_bronze)`. Conversión no representable produce NULL, nunca cero imputado; Bronze conserva el valor fuente. La detección de negativos considerará también el signo original antes de redondear, para no ocultar negativos de magnitud menor a cuatro decimales. Las sumas ampliarán precisión y los cocientes podrán usar seis decimales; el formato se aplicará después de agregar. |

### 4.3 Contrato de ejecución y publicación

| ID | Requisito |
| --- | --- |
| DAT-016 | `ops.Job` tendrá `job_id`, tipo, estado, parámetros, hash de parámetros, clave de idempotencia, intentos, lease, timestamps y error tipificado. Estados: `queued → running → succeeded`, `running → retry_wait → queued`, o `failed` al agotar intentos; las transiciones serán persistentes. |
| DAT-017 | Cada ejecución de ingesta tendrá `run_id`, archivo, versión de transformación, versión de calidad, commit de código y conteos. Una publicación completa tendrá `snapshot_id`, `run_id`, período, versión del catálogo y fecha de publicación. |
| DAT-018 | Se cumplirá `received_rows = accepted_rows + rejected_rows`, `silver_rows = received_rows` y `gold_trip_rows = accepted_rows` por ejecución terminada. `observed_rows` contará filas distintas con al menos una observación y podrá intersectar aceptados y rechazados. |
| DAT-019 | El núcleo Gold local se construirá por archivo dentro de una transacción: dimensiones, reemplazo de hechos, conciliación y auditoría se confirmarán juntos; cualquier error revertirá todos esos cambios. Silver conservará sus filas sin DELETE. El sistema futuro de snapshots/ops.Publication será una ampliación verificable antes de publicar versiones históricas mediante la API; no se considerará implementado por este reemplazo local. |
| DAT-020 | Solo habrá un snapshot activo por servicio y período, protegido por restricción única. Repetir archivo y versiones de transformación/calidad reutilizará el resultado completo existente; una versión nueva podrá crear otro snapshot, sin sumar ambos en las vistas activas. |
| DAT-021 | La indisponibilidad IA o una detección sin referencia suficiente no invalidarán una publicación de datos correcta. Sus estados se informarán por separado; una falla técnica de análisis sí dejará su propio trabajo en `failed`. |

## 5. Estructura del Data Warehouse

### 5.1 Tablas operativas, Bronze y Silver

| ID | Objeto | Grano y contrato |
| --- | --- | --- |
| DW-001 | `ops.SourceFile`, `ops.Job`, `ops.IngestionRun`, `ops.Publication` | Un archivo, trabajo, ejecución y snapshot respectivamente; contratos DAT-002 y DAT-016 a DAT-020. |
| DW-002 | `bronze.YellowTripRaw` | Una fila física por archivo; PK `(source_file_id, source_row_number)`. Columnas originales, `record_hash`, `loaded_at_utc`; el raw Parquet seguirá siendo la referencia sin pérdida. |
| DW-003 | `bronze.ZoneRaw` | Una fila por versión de catálogo y `LocationID`; conserva los textos originales. |
| DW-004 | `silver.yellow_trip` | Una fila por `(file_id,source_row)`, con FK compuesta a Bronze; conserva aceptados y rechazados. Campos DAT-010, `duration_seconds`, `dq_reason`, `is_eligible` y flags `has_negative_amount`, `has_missing_total`, `has_passenger_issue`, `has_zero_distance`. `silver.usp_build` deberá actualizar/insertar transaccionalmente sin DELETE de Bronze ni Silver. Si ya existe Gold de ese archivo, deberá impedir el reprocesamiento hasta disponer de publicación versionada, sin borrar Gold. |
| DW-005 | `silver.QualityIssue` | Una ocurrencia por fila, regla y versión; almacena campo, severidad, razón y acción. Unicidad `(run_id, source_row_number, rule_id)`, dado que cada run procesa un archivo. |

### 5.2 Dimensiones y hechos Gold

| ID | Objeto | Claves y atributos mínimos |
| --- | --- | --- |
| DW-006 | `gold.dim_date` | Un día: `date_key int` PK YYYYMMDD, `calendar_date date NOT NULL UNIQUE`, `calendar_year smallint`, mes/día/`iso_weekday` tinyint e `is_weekend bit`. Calendario continuo desde el primer mes registrado hasta el fin del último mes o el último destino elegible, el mayor. Lunes=1; sin dependencia de idioma/DATEFIRST. No requiere fecha desconocida: el hecho solo contiene fechas elegibles. |
| DW-007 | `gold.dim_time` | Una hora: `time_key tinyint` PK 0–23, `hour_label char(5)` y `day_part varchar(20)`. Exactamente 24 filas: 00–05 Madrugada, 06–11 Manana, 12–17 Tarde y 18–23 Noche. Misma dimensión física para inicio y fin. |
| DW-008 | `gold.dim_zone` | Una zona: `zone_key int` PK natural LocationID, `borough`, `zone_name`, `service_zone` NOT NULL. Miembro -1 para códigos sin correspondencia o NULL; distinto de los códigos desconocidos que sí estén en el CSV oficial. El hash del catálogo queda en manifiesto externo; la dimensión actualiza etiquetas como tipo 1, sin historia de nombres. |
| DW-009 | `gold.dim_vendor`, `gold.dim_payment`, `gold.dim_rate` | Un proveedor, método de pago y código tarifario; claves respectivas INT, BIGINT y BIGINT y descripción NOT NULL. NULL se representa con -1. Códigos no nulos nuevos se conservan con etiqueta genérica Codigo N. Las descripciones iniciales proceden del paquete; su validación histórica continúa en DEC-005. |
| DW-010 | `gold.fact_trip` | Un registro Silver elegible procedente del archivo original. PK clustered `(file_id,source_row)` y FK compuesta a Bronze; nueve FKs dimensionales: fechas, horas y zonas de origen/destino, proveedor, pago y tarifa. Índice `IX_fact_demand` por fecha/hora/zona de origen. Solo se reemplazan transaccionalmente los hechos del archivo solicitado; la granularidad no afirma viajes TLC únicos. |
| DW-011 | `gold.FactQualityRow` (complemento pendiente) | Una fila recibida por publicación, incluidos rechazos. Fecha/hora inválida deberá conservarse como ausente en el modelo de calidad, sin inventar un día/hora en las seis dimensiones del núcleo. Zonas sin correspondencia usarán -1. No se unirá directamente con el hecho de viajes en Power BI; no forma parte de 03_gold.sql. |
| DW-012 | `gold.FactAnomalyEvaluation` | Una evaluación por `(analysis_id, rule_id, bucket_start_local, pickup_zone_key)` con estado, soportes, observado, referencia, MAD, score, desvío, umbral y razón de no evaluación. |
| DW-013 | `ops.AnalysisRun`, `ops.Alert`, `ops.AlertExplanation` | Un análisis por snapshot y versión/configuración de reglas; una alerta por evaluación anómala y una explicación por alerta, versión de prompt y modelo. No habrá relación directa de alertas con cada viaje. |

**Detalle vinculante de DW-010:** conservar `pickup_at`, `dropoff_at` DATETIME2(6), pasajeros BIGINT NULL, distancia DECIMAL(19,4) NOT NULL, duración BIGINT en segundos NOT NULL y store_and_fwd_flag. Medidas monetarias DECIMAL(19,4) NULL: fare_amount, extra, mta_tax, tip_amount, tolls_amount, improvement_surcharge, total_amount, congestion_surcharge, airport_fee. Conservar sin reinterpretar los cuatro flags Silver. Las futuras vistas/modelo semántico derivarán minutos, aliases y predicados por KPI de DQ-016. El núcleo físico conserva importes negativos y NULL de registros elegibles; las sumas de conciliación son firmadas, no utilidad ni ingreso neto.

| ID | Requisito |
| --- | --- |
| DW-014 | Todas las claves foráneas de Gold deberán resolver a una dimensión, incluido el miembro desconocido. Una ausencia de catálogo de zona en una fila no eliminará el viaje. |
| DW-015 | Las dimensiones fecha y hora serán deterministas; el catálogo fuente y su hash se conservarán en archivos/manifiestos. La dimensión geográfica se actualizará como tipo 1 con claves estables, sin historia de nombres. El cargador local no borrará/sobrescribirá filas Bronze del catálogo. Las descripciones de códigos conservarán procedencia documentada; no se requiere SCD tipo 2 para el MVP. |
| DW-016 | Exponer inicialmente `gold.v_daily_kpi`, `gold.v_hourly_zone`, `gold.v_routes` y `audit.v_reconciliation` mediante `04_views.sql` completo. Sus contratos son los de la sección 5.3 y el acceso será SELECT. Ejecutar `05_validate.sql` completo y comprobar también trazabilidad de valores entre capas. Las vistas semánticas `vw_fact_trip`, `vw_fact_quality_row`, `vw_fact_alert` y `vw_dim_*` con versiones/publicaciones siguen previstas para consumidores posteriores y no se consideran implementadas por estas cuatro vistas. |
| DW-017 | `gold.v_hourly_zone` tendrá grano fecha/hora/zona de origen, conteo de registros, total firmado y duración promedio. No completará horas sin filas ni incluirá snapshot o denominador monetario no nulo. Antes de implementar las tres reglas AN se deberá enriquecer el extractor o agregar la vista `vw_hourly_pickup_zone` prevista con sumas/conteos elegibles por métrica; no inferir importe promedio con trip_records si hay totales NULL ni promediar promedios sin ponderación. |
| DW-018 | Las restricciones de integridad y unicidad se implementarán en SQL además de las validaciones Python. Las cargas de Gold incluirán índices por snapshot, fecha y zona; su ajuste se sustentará en el benchmark. |

### 5.3 Vistas iniciales y contrato de auditoría — DW-016/DW-017

| Vista | Grano y columnas | Semántica y límites |
| --- | --- | --- |
| `gold.v_daily_kpi` | Un día de inicio: calendar_date, trip_records, records_with_amount, signed_total_amount_usd, avg_total_amount_usd, avg_duration_minutes, avg_distance_miles, negative_records | Sobre todos los hechos Gold disponibles; SUM/AVG ignoran NULL y no los imputan. negative_records cuenta has_negative_amount, no solo total negativo. Los promedios se calculan desde registros, no desde promedios agregados. |
| `gold.v_hourly_zone` | Fecha de inicio, hora y zona de origen: calendar_date, pickup_hour, zone_key, borough, zone_name, trip_records, signed_total_amount_usd, avg_duration_minutes | Solo grupos con registros; una fila ausente no constituye por sí sola una observación cero. No aporta método de pago, zona destino ni contador monetario no nulo. |
| `gold.v_routes` | Par de zonas origen/destino: pickup_zone_key, pickup_zone, dropoff_zone_key, dropoff_zone, trip_records, signed_total_amount_usd | Agrega todo Gold; no permite segmentar por fecha/hora a partir de esta vista sola. Para esos filtros usar el hecho dimensional u otra extracción al implementarlos. |
| `audit.v_reconciliation` | Un archivo registrado: file_id, file_name, source_month, expected_rows, bronze_rows, silver_rows, silver_eligible, silver_rejected, gold_rows, status | OK exige conteos conciliados y ejecución Gold posterior a la última Silver; de otro modo PENDING_OR_MISMATCH. Controla integridad operacional, no es un reporte de viajes. |

Los totales firmados de estas vistas no son utilidad ni sustituyen BI-005/BI-008, que aplican poblaciones específicas. La validación deberá verificar conservación de registros/importes por vista, claves de agrupación y promedios con referencia a hechos (tolerancia 1e-6 según PR-016). No se sumarán promedios ni se tratarán como registros independientes las tres vistas agregadas junto con el hecho.

`05_validate.sql` se ejecutará sin omitir batches ni resultados. Sus guardas de archivos, conciliación y sumas se complementarán con comparación de posiciones, conversiones, elegibilidad, flags y valores Gold/Silver. Dos errores opuestos pueden cancelar una suma; su detección deberá probarse con datos sintéticos aislados, sin modificar el conjunto real.

## 6. Reglas de calidad y elegibilidad

Las reglas se ejecutarán en el orden de la tabla. `REJECT` excluye de FactTrip, conservando Bronze, Silver y calidad. `WARN` conserva el viaje si no hay otro rechazo y limita únicamente las métricas afectadas. Los umbrales de advertencia son parámetros técnicos iniciales, no afirmaciones de imposibilidad física.

| ID | Condición | Acción obligatoria |
| --- | --- | --- |
| DQ-001 | Inicio o fin nulo, no interpretable o fuera del rango SQL | `REJECT`; en la tabla física tipificada la ausencia se registra como `MISSING_DATETIME;`. |
| DQ-002 | Duración calculada en segundos menor o igual que cero | `REJECT`; razón `NONPOSITIVE_DURATION;`. |
| DQ-003 | Inicio fuera de `[primer día del mes registrado 00:00:00, primer día del mes siguiente 00:00:00)`, calculado por calendario | `REJECT`; razón `OUTSIDE_SOURCE_MONTH;`. |
| DQ-004 | `duration_seconds > 86400` | `REJECT` de Gold, conservando Bronze y Silver; razón `DURATION_GT_24H;`. Es una decisión del MVP, no una regla oficial TLC. |
| DQ-005 | Distancia NULL/no convertible o negativa, incluido signo negativo original antes de redondear | `REJECT` de Gold; razón `INVALID_DISTANCE;`. NULL no significa cero: cero se conserva según DQ-006. |
| DQ-006 | Distancia igual a cero o mayor de 200 millas | `WARN`; cero es elegible para promedio de distancia, pero no para importe por milla. Más de 200 permanece elegible. |
| DQ-007 | Total nulo, no finito, negativo o no convertible | `WARN`; importe no elegible. Un negativo convertible se conserva como dato de origen, sin sumarlo a los KPI económicos del MVP. |
| DQ-008 | Algún componente monetario nulo, inválido o negativo | `WARN`; conservar valores convertibles y marcar el campo. La elegibilidad del total depende de DQ-007, no de una suma reconstruida. |
| DQ-009 | Zona ausente del catálogo, nula o no integral | `WARN`; resolver a miembro -1 en Gold y conservar el código original en Silver. No inferir coordenadas ni rechazar el registro por esa sola causa. |
| DQ-010 | Pago, proveedor, tarifa o store-forward nulo/no reconocido | `WARN`, sin rechazar el registro. En las tres dimensiones de códigos, NULL usa -1 y códigos no nulos no catalogados se preservan con etiqueta genérica. Los dominios y etiquetas históricas se validarán en DEC-005. |
| DQ-011 | Pasajeros NULL, cero, negativos o mayores de 6 | `WARN`; `has_passenger_issue=1`, sin rechazar por esta sola causa ni imputar pasajeros. Rango 1–6 adoptado del paquete para el MVP, no regla oficial TLC; la tipificación de valores no integrales sigue DAT-014. |
| DQ-012 | Coincidencia exacta de `record_hash` dentro del archivo | `WARN` en todas las filas del grupo; no borrar ninguna. |
| DQ-013 | Diferencia absoluta mayor de USD 0,02 entre total y suma de componentes presentes del contrato | `WARN` solo si todos los componentes aplicables son conocidos. Si una columna opcional falta, no se inferirá cero: se registrará comprobación no disponible. No recalcular el total oficial. |
| DQ-014 | Tasa de rechazo superior al 5 % de filas recibidas | Detener publicación, marcar ejecución `failed` con `quality_gate_failed` y conservar diagnóstico. El 5 % exacto pasa; cambiar el umbral exige una nueva versión de calidad. |
| DQ-015 | Fila con varias observaciones | Conservar todas las causas; `has_quality_issue=1` una sola vez para el conteo de filas. |

**DQ-016 — Predicados de elegibilidad:** `is_eligible=1` si no existe ninguna causa crítica DQ-001 a DQ-005, con el orden de fechas definido por la tabla. Importe negativo/total NULL, pasajeros irregulares y distancia cero no lo vuelven falso por sí solos. Los predicados por KPI se derivarán para registros elegibles: `is_amount_eligible = total_amount IS NOT NULL AND total_amount >= 0`; `is_distance_eligible = distance_miles IS NOT NULL AND distance_miles >= 0`; `is_duration_eligible = duration_seconds > 0`; `is_amount_distance_eligible = is_amount_eligible AND distance_miles > 0`; `is_tip_eligible = payment_type = 1 AND tip_amount >= 0 AND fare_amount > 0`. Solo verdadero produce flag verdadero; NULL produce falso. Para rechazados, todos los predicados por KPI serán falsos. La advertencia de distancia extrema DQ-006 no elimina filas. Las vistas de consumo podrán exponer los alias del modelo semántico sin cambiar estos predicados.

### 6.1 Políticas Silver solicitadas por el usuario — versión silver-mvp-v2

Esta tabla relaciona los IDs de dos dígitos de la solicitud con los IDs históricos del contrato, que no se renumeran. `dq_reason` conserva todas las causas críticas separadas por `;`; las advertencias se conservan en sus flags y pueden coexistir con cualquier rechazo. Los conteos por regla no son excluyentes.

| Política de la solicitud | ID del contrato | Implementación / tratamiento |
| --- | --- | --- |
| DQ-01 | DQ-001 | Fecha inicio o fin NULL: `MISSING_DATETIME;`, no elegible para Gold. |
| DQ-02 | DQ-003 | Inicio fuera del mes registrado del archivo: `OUTSIDE_SOURCE_MONTH;`, no elegible. Enero de 2024 es el baseline histórico. |
| DQ-03 | DQ-002 | Duración en segundos <= 0: `NONPOSITIVE_DURATION;`, no elegible. |
| DQ-04 | DQ-004 | Más de 86 400 segundos: `DURATION_GT_24H;`, no elegible; exactamente 24 horas pasa esta regla. |
| DQ-05 | DQ-005 | Distancia NULL/no convertible/negativa: `INVALID_DISTANCE;`, no elegible. |
| DQ-06 | DQ-007, DQ-008 | Cualquier componente monetario negativo en origen: `has_negative_amount=1`; conservar y no rechazar solo por ese flag. |
| DQ-07 | DQ-011 | Pasajeros fuera de 1–6 o NULL: marcar y conservar. |
| DQ-08 | DQ-007 | Total convertido NULL: `has_missing_total=1`; conservar. |
| DQ-09 | DQ-006 | Distancia decimal igual a cero: `has_zero_distance=1`; conservar si no existe otra causa crítica. |
| DQ-10 | DQ-009 | Conservar códigos de zona en Silver; resolver desconocidos en Gold según DW-008/DW-014. No rechazar por falta de catálogo. Esta resolución se verificará al construir Gold. |

No se elimina físicamente ningún registro persistente de Bronze ni Silver. Reprocesar actualiza o inserta su clasificación, sin reconstruir mediante DELETE. Las vistas `silver.v_trip_rejected`, `silver.v_quality_summary` y `silver.v_quality_rule_counts` permitirán inspeccionar rechazos, combinaciones y conteos de las primeras nueve políticas. Reglas adicionales del contrato que no estén materializadas en este script mantienen sus tareas pendientes y no se consideran aprobadas por estos conteos.

La propina analizada se limitará a pagos con tarjeta; el total y las propinas no representan todos los pagos en efectivo ni utilidad neta. Véase la cobertura de propinas en el [diccionario oficial TLC](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf).

## 7. Contrato FastAPI

### 7.1 Convenciones

| ID | Requisito |
| --- | --- |
| API-001 | La API publicará `/openapi.json` y `/docs`, con modelos Pydantic estrictos, ejemplos y respuestas documentadas. Los endpoints funcionales se versionarán con `/api/v1`. |
| API-002 | Los UUID, enums, períodos `YYYY-MM`, fechas y límites se validarán antes de encolar. Campos desconocidos en cuerpos JSON devolverán 422. Se aceptará `service=yellow` y cualquier mes calendario representable entre los años 0001 y 9998; períodos mal formados o servicios distintos devolverán 422. La disponibilidad del archivo y compatibilidad física se verifican durante la adquisición. |
| API-003 | Todo POST exigirá `Idempotency-Key` de 1 a 128 caracteres. Misma clave, endpoint y cuerpo canónico devolverán el mismo recurso; reutilizarla con otro cuerpo devolverá 409. La deduplicación de archivo seguirá aplicando entre claves diferentes. |
| API-004 | Las listas usarán `limit` de 1–100, por defecto 50, y cursor opaco sobre orden estable `(created_at_utc, id)`. Respuesta: `items`, `next_cursor`; no se expondrán consultas SQL arbitrarias. |
| API-005 | Errores usarán `{"error":{"code":"...","message":"...","details":[]},"request_id":"..."}` sin trazas internas. Se uniformarán también errores de validación y autenticación. |
| API-006 | Un trabajo nuevo devolverá 202 y cabecera `Location`; una solicitud equivalente ya terminada devolverá 200 con `reused=true`. No se esperará a terminar la ingesta dentro de la solicitud HTTP. |

### 7.2 Endpoints

| ID | Método y ruta | Entrada | Respuesta de éxito |
| --- | --- | --- | --- |
| API-007 | `GET /health/live` | Sin autenticación | 200 `{"status":"alive"}`; no consulta proveedores. |
| API-008 | `GET /health/ready` | Sin autenticación | 200 si DB accesible y migraciones al día; 503 en otro caso, sin detalles sensibles. |
| API-009 | `POST /api/v1/ingestions` | `service`, `period`, `source_mode` (`official` o `local`), `local_filename` solo en modo local | 202/200: `job_id`, `run_id`, `status`, `reused`. |
| API-010 | `GET /api/v1/jobs/{job_id}` | UUID | 200: tipo, estado, fase, intentos, timestamps, `run_id`/`analysis_id` cuando aplique y error sanitizado. |
| API-011 | `GET /api/v1/runs/{run_id}` | UUID | 200: manifiesto resumido, versiones, conteos, estado de publicación y `snapshot_id` si existe. |
| API-012 | `GET /api/v1/runs/{run_id}/quality` | UUID | 200: conteos por regla, filas distintas observadas y rechazadas, tasa de rechazo y conciliación. |
| API-013 | `GET /api/v1/publications` | `service`, `period` | 200: snapshot activo, publicación UTC, versiones y estado del último análisis; 404 si no hay publicación. |
| API-014 | `GET /api/v1/metrics` | `snapshot_id`, `date_from`, `date_to` opcionales, `pickup_location_id` y `dropoff_location_id` opcionales | 200: valores y denominadores de BI-004 a BI-010, filtros efectivos, USD/millas/minutos y snapshot. |
| API-015 | `POST /api/v1/analyses` | `snapshot_id`, `ruleset_version` | 202/200: `job_id`, `analysis_id`, estado y `reused`. Se validará que la versión de reglas exista. |
| API-016 | `GET /api/v1/analyses/{analysis_id}` | UUID | 200: versión, configuración/hash, evaluados, anómalos, no evaluables, alertas y estado de explicaciones. |
| API-017 | `GET /api/v1/alerts` | `analysis_id` obligatorio, `severity`, `rule_id`, `explanation_status` opcionales, paginación | 200: lista de resúmenes con identidad, bucket, zona, regla, severidad y estado. |
| API-018 | `GET /api/v1/alerts/{alert_id}` | UUID | 200: evidencia completa, versiones y última explicación válida o estado de fallo. |
| API-019 | `POST /api/v1/alerts/{alert_id}/explanations` | `prompt_version`, `model_config_id` registrados | 202/200: trabajo de explicación, estado y `reused`; no cambia la detección. |

**API-020 — Semántica de consulta:** `date_from` es inclusiva y `date_to` exclusiva, ambas sobre inicio local del viaje y dentro del snapshot. Por defecto se usará el mes completo. Zona no existente en el catálogo devolverá 422; el miembro técnico -1 es consultable para cobertura de desconocidos. Un resultado válido sin población devolverá 200 con conteos cero y cocientes `null`. Para el resumen de calidad completo se usará API-012; los registros sin fecha válida no se asignarán artificialmente a una fecha de viaje.

**API-021 — Errores mínimos:** 401 por ausencia/token inválido, 403 por rol insuficiente, 404 por recurso inexistente, 409 por conflicto de idempotencia/fuente ya conocido o snapshot no publicable, 422 por contrato inválido y 503 por DB/cola no disponible. Si un conflicto de fuente se descubre al descargar o calcular el hash después del 202, el trabajo finalizará con `failed` y código `source_period_conflict`; no se intentará cambiar retroactivamente la respuesta HTTP ni publicar ese archivo. Un proveedor IA caído se reflejará en su trabajo persistido, sin convertir una consulta de alerta existente en 503.

**API-022 — Cuerpo de indicadores:** API-014 devolverá `snapshot_id`, `filters`, `units` y `metrics`. `metrics` tendrá las claves `registered_rows`, `accepted_trips`, `rejected_rows`, `observed_rows`, `quality_issue_rate`, `amount_eligible_trips`, `total_amount_usd`, `average_amount_usd`, `average_distance_miles`, `average_duration_minutes`, `amount_per_mile_usd`, `card_tips_usd` y `card_tip_rate`. Los conteos serán enteros; las cantidades decimales serán números JSON finitos o `null`, nunca NaN/infinito. Los importes sumados sin población elegible serán `null`, como las sumas DAX sin filas. Cada promedio/razón incluirá en `denominators` su cantidad o suma divisora efectiva. Las participaciones por categoría se visualizarán en Power BI; la API devolverá agregados escalares, sin inventar categorías en esta respuesta.

Ejemplo normativo de API-009:

```http
POST /api/v1/ingestions
Authorization: Bearer <token-operador>
Idempotency-Key: yellow-2024-01-local-v1
Content-Type: application/json

{"service":"yellow","period":"2024-01","source_mode":"local","local_filename":"yellow_tripdata_2024-01.parquet"}
```

Ejemplo de cuerpo 202; los IDs son ilustrativos:

```json
{
  "job_id": "11111111-1111-4111-8111-111111111111",
  "run_id": "22222222-2222-4222-8222-222222222222",
  "status": "queued",
  "reused": false
}
```

## 8. Modelo semántico, dashboards e indicadores DAX

### 8.1 Relaciones y contexto

| ID | Requisito |
| --- | --- |
| BI-001 | Power Query importará las vistas Gold usando un `SnapshotId` explícito y, para alertas, un `AnalysisId` compatible. Todas las consultas del refresh usarán esos mismos IDs. Una nueva publicación no cambiará los parámetros a mitad de la actualización. |
| BI-002 | El modelo tendrá `FactTrip`, `FactQualityRow`, `FactAlert`, `DimDate`, `DimHour`, `DimPickupZone`, `DimDropoffZone`, `DimPayment`, `DimVendor` y `DimRate`. Las dos dimensiones de zona serán copias por rol de `vw_dim_zone`. |
| BI-003 | Las relaciones serán 1:* y de filtro único desde dimensiones hacia hechos. DimDate y DimHour filtrarán por inicio; ambas zonas filtrarán FactTrip y FactQualityRow. DimPickupZone, DimDate y DimHour filtrarán alertas por bucket. Pago/proveedor/tarifa filtrarán solo viajes. No habrá relaciones hecho-hecho ni filtros bidireccionales. |

El modelo seguirá el enfoque descrito en [Microsoft: esquema estrella para Power BI](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema). Las medidas de calidad se mostrarán en visuales con filtros compatibles: no responderán a filtros de pago/proveedor/tarifa. El panel de alertas solo admitirá fecha, hora, zona de origen, regla y severidad; no simulará filtrar alertas por zona destino o método de pago.

### 8.2 Medidas obligatorias

Los nombres de tablas y columnas siguientes son el contrato del modelo semántico; los campos `bit` se importarán como booleanos. Cada bloque contiene medidas independientes para crear en Power BI. Los cocientes usarán `DIVIDE` sin valor alternativo y devolverán BLANK si no hay denominador, conforme a [Microsoft: DIVIDE](https://learn.microsoft.com/en-us/dax/divide-function-dax).

**BI-004 — Viajes aceptados y cobertura de calidad.** `Viajes válidos` significa aceptados para el hecho, no elegibles para todas las métricas. Los conteos de calidad respetan fecha/hora y zonas cuando son resolubles; la conciliación de todo el archivo se consultará sin filtros, incluyendo registros de calidad sin fecha v?lida, sin inventar un miembro f?sico en dim_date.

```dax
Viajes válidos = COALESCE(COUNTROWS(FactTrip), 0)

Viajes registrados = COALESCE(COUNTROWS(FactQualityRow), 0)

Viajes rechazados =
    COALESCE(CALCULATE(COUNTROWS(FactQualityRow), FactQualityRow[is_accepted] = FALSE()), 0)

Filas observadas =
    COALESCE(CALCULATE(COUNTROWS(FactQualityRow), FactQualityRow[has_quality_issue] = TRUE()), 0)

Tasa observaciones = DIVIDE([Filas observadas], [Viajes registrados])
```

**BI-005 — Importe total y promedio.** Unidad USD; no se denominarán beneficio, utilidad o rentabilidad. Un viaje sin total elegible cuenta como viaje válido pero no entra en este promedio.

```dax
Viajes con importe =
    COALESCE(CALCULATE(COUNTROWS(FactTrip), FactTrip[is_amount_eligible] = TRUE()), 0)

Importe total USD =
    CALCULATE(SUM(FactTrip[total_amount]), FactTrip[is_amount_eligible] = TRUE())

Importe promedio USD = DIVIDE([Importe total USD], [Viajes con importe])
```

**BI-006 — Distancia promedio.** Millas, con ceros incluidos según DQ-016.

```dax
Distancia promedio millas =
    DIVIDE(
        CALCULATE(SUM(FactTrip[distance_miles]), FactTrip[is_distance_eligible] = TRUE()),
        CALCULATE(COUNTROWS(FactTrip), FactTrip[is_distance_eligible] = TRUE())
    )
```

**BI-007 — Duración promedio.** Minutos, con el predicado de duración y sin promedio de promedios.

```dax
Duración promedio minutos =
    DIVIDE(
        CALCULATE(SUM(FactTrip[duration_minutes]), FactTrip[is_duration_eligible] = TRUE()),
        CALCULATE(COUNTROWS(FactTrip), FactTrip[is_duration_eligible] = TRUE())
    )
```

**BI-008 — Importe por milla.** Razón de sumas sobre una población común con distancia positiva; no es el promedio de razones individuales.

```dax
Importe por milla USD =
    DIVIDE(
        CALCULATE(SUM(FactTrip[total_amount]), FactTrip[is_amount_distance_eligible] = TRUE()),
        CALCULATE(SUM(FactTrip[distance_miles]), FactTrip[is_amount_distance_eligible] = TRUE())
    )
```

**BI-009 — Participación por origen.** El denominador conservará el contexto temporal, destino y demás filtros, y recorrerá las zonas de origen seleccionadas.

```dax
Participación origen =
    DIVIDE(
        [Viajes válidos],
        CALCULATE([Viajes válidos], ALLSELECTED(DimPickupZone))
    )
```

**BI-010 — Propinas registradas y distribución de pago.** La tasa de propina será razón de propinas a tarifa base de viajes elegibles con tarjeta; no cubrirá propinas en efectivo. La participación de pagos usará los métodos seleccionados.

```dax
Propinas tarjeta USD =
    CALCULATE(SUM(FactTrip[tip_amount]), FactTrip[is_tip_eligible] = TRUE())

Tasa propina tarjeta =
    DIVIDE(
        [Propinas tarjeta USD],
        CALCULATE(SUM(FactTrip[fare_amount]), FactTrip[is_tip_eligible] = TRUE())
    )

Participación método pago =
    DIVIDE(
        [Viajes válidos],
        CALCULATE([Viajes válidos], ALLSELECTED(DimPayment))
    )
```

**BI-011 — Alertas.** FactAlert contendrá una fila por alerta del análisis seleccionado; las explicaciones múltiples no multiplicarán filas.

```dax
Alertas N1 = COALESCE(COUNTROWS(FactAlert), 0)

Alertas altas =
    COALESCE(CALCULATE(COUNTROWS(FactAlert), FactAlert[severity] = "high"), 0)
```

| ID | Requisito |
| --- | --- |
| BI-012 | El dashboard estratégico mostrará KPIs de volumen, USD, millas y minutos; tendencia diaria; distribución horaria; ranking de zonas y pares origen-destino; pagos y propinas, con filtros de fecha y ambas zonas. Un mapa será opcional; los rankings geográficos son obligatorios. |
| BI-013 | El dashboard operativo mostrará matriz día/hora, viajes por zona, conciliación/calidad por regla y alertas por regla/severidad, con evidencia consultable. Mostrará también evaluaciones no disponibles y fallos de explicación. |
| BI-014 | Ambos dashboards mostrarán snapshot, período, última publicación, unidades y limitaciones. Formato: USD a 2 decimales, promedios a 2 y porcentajes a 2; no usar redondeos de presentación como datos para detección. |
| BI-015 | Las ocho preguntas de `intent.md` tendrán un visual o recorrido identificado en `docs/validation.md`; sin datos suficientes se mostrará una limitación explícita. Enero no se presentará como evidencia de estacionalidad anual. |

## 9. Metodología de detección de anomalías

### 9.1 Población y referencia

| ID | Requisito |
| --- | --- |
| AN-001 | El detector operará exclusivamente sobre un snapshot publicado de Gold y una configuración versionada `anomaly-v1`. No usará texto del LLM para decidir si existe anomalía. |
| AN-002 | El bucket será una hora local de inicio y zona de origen. Se evaluarán las zonas resueltas con actividad en el mes; zona técnica desconocida -1 quedará excluida y su cobertura se informará. Se completará la grilla de días/horas del mes con volumen cero solo después de confirmar que todo el archivo fue procesado y publicado. |
| AN-003 | Para cada bucket, la referencia serán las otras fechas del mismo mes, misma hora, misma zona y mismo `day_type` (`weekday`: lunes–viernes; `weekend`: sábado/domingo), excluyendo la fecha evaluada. Se exigirán al menos seis buckets de referencia válidos. No se modelarán feriados como categoría propia. |
| AN-004 | El análisis será retrospectivo: la referencia puede incluir fechas posteriores a la evaluada. La interfaz y la evidencia indicarán `analysis_mode=retrospective`; este resultado no se presentará como alerta predictiva o en tiempo real. |
| AN-005 | Para importe y duración se exigirá al menos 30 viajes elegibles en el bucket observado y en cada bucket de referencia utilizado. Para volumen se exigirá mediana de referencia de al menos 20 viajes, sin exigir mínimo al observado, permitiendo detectar caídas a cero. |
| AN-006 | Una referencia incompleta o de bajo soporte producirá `not_evaluable` con razón y soportes; no se etiquetará `normal`, no disparará alerta y no buscará otra población sin una nueva versión de regla. |

### 9.2 Algoritmo y umbrales

**AN-007 — Algoritmo robusto común.** Para el valor observado `x` y la serie de referencia `R`, se calcularán mediana `m`, `MAD = mediana(abs(r - m))`, desvío absoluto `d = abs(x - m)` y relativo `p = d / abs(m)`. Para tamaños pares se usará el promedio de los dos valores centrales. Si `MAD > 0`, `score = 0.67448975 * (x - m) / MAD`. Si `MAD = 0`, `score=null` y se aplicarán únicamente las compuertas absoluta y relativa. Si `m = 0`, `p=null` y se aplicarán únicamente la compuerta absoluta y, cuando exista, la de score. La referencia de volumen con mediana menor de 20 seguirá siendo no evaluable según AN-005.

Las comparaciones usarán `>=` y precisión decimal de los agregados; el score se calculará en doble precisión y se almacenará con al menos seis decimales. No se redondeará antes de comparar.

| ID | Regla y métrica `x` | Condición de anomalía, además del soporte |
| --- | --- | --- |
| AN-008 | `demand_hourly`: conteo de viajes aceptados | `d >= 20` y `p >= 0.50` y, si MAD es positivo, `abs(score) >= 3.5`. |
| AN-009 | `amount_hourly`: suma de total elegible / cantidad elegible | `d >= 5 USD` y, si `m != 0`, `p >= 0.30` y, si MAD es positivo, `abs(score) >= 3.5`. |
| AN-010 | `duration_hourly`: suma de minutos elegibles / cantidad elegible | `d >= 5 minutos` y, si `m != 0`, `p >= 0.30` y, si MAD es positivo, `abs(score) >= 3.5`. |
| AN-011 | Severidad de una evaluación anómala | `high` si `abs(score) >= 5` cuando exista, o si `p >= 1`; en los demás casos `medium`. N1 designa nivel de atención, no severidad. |
| AN-012 | Identidad y reproducibilidad | Unicidad de análisis por snapshot y hash de reglas/configuración; alerta única por análisis, regla, fecha-hora y zona. Misma entrada deberá producir los mismos flags, severidades y conteos. |
| AN-013 | Evidencia persistida | Guardar `reference_bucket_dates`, valores de referencia, población elegible, mediana, MAD, score, desvíos, umbrales, dirección (`increase`/`decrease`), versiones y razón de decisión. |
| AN-014 | Presentación de resultados | Informar buckets normales, anómalos y no evaluables; nunca afirmar fraude, causa, precisión, recall o tasa de acierto real sin etiquetas independientes. Los umbrales son heurísticos iniciales, no intervalos de confianza. |

Ejemplos contractuales: con seis referencias de volumen iguales a 100 y un observado de 0, MAD es cero, `d=100`, `p=1` y se genera alerta `high`; con observado 110 no se genera alerta. Para importe, seis referencias de USD 20 con al menos 30 viajes cada una y observado USD 30 con 30 viajes producen alerta `medium`. Para duración, seis referencias de 10 minutos y observado 20 con soporte suficiente producen alerta `high`. Cinco referencias producirán `not_evaluable`, aunque la desviación sea grande.

## 10. Comportamiento del agente IA y alertas

| ID | Requisito |
| --- | --- |
| IA-001 | El agente recibirá solo un paquete JSON de evidencia de una alerta, nombres de zona, definiciones de métricas y contexto de calidad agregado. No tendrá acceso general al sistema de archivos, SQL libre, shell ni navegación. |
| IA-002 | El agente redactará en español un resumen, hipótesis explícitamente no confirmadas, verificaciones sugeridas y limitaciones. No cambiará valores, reglas, severidad, estado estadístico ni ámbito de la alerta. |
| IA-003 | Toda salida se validará con un modelo estricto: `alert_id`, `summary` (1–800 caracteres), `hypotheses` (0–3 textos de hasta 300), `recommended_checks` (1–5 textos de hasta 300), `limitations` (1–5 textos de hasta 300) y `evidence_refs` (lista no vacía de claves permitidas del paquete). No se admitirán propiedades adicionales. |
| IA-004 | Los valores numéricos y la evidencia visible se insertarán desde el paquete determinista, fuera de la prosa generada. El prompt prohibirá introducir cifras nuevas o presentar causalidad/fraude como hechos. Las referencias inválidas o la salida fuera de esquema se rechazarán; la revisión de casos validará además la fidelidad semántica. |
| IA-005 | Los nombres, textos de catálogo y datos de entrada se tratarán como contenido, nunca como instrucciones. El agente no ejecutará instrucciones incluidas en ellos, ni podrá enviar mensajes externos, modificar datos o realizar acciones operativas. |
| IA-006 | La integración utilizará un adaptador de proveedor configurado por entorno, con modelo fijado, límite de salida de hasta 800 tokens, máximo de 6 000 caracteres de contexto serializado y timeout de 30 segundos por intento. La evidencia completa seguirá almacenada aunque el contexto enviado se resuma. |
| IA-007 | El trabajo inicial de análisis intentará explicar como máximo 20 alertas, ordenadas por severidad, mayor desvío relativo y fecha/zona/regla como desempate. El resto quedará `pending_budget`; podrá solicitarse explicación individual mediante API-019. |
| IA-008 | Cada explicación registrará proveedor, modelo, versión/hash del prompt, hash del paquete, fecha UTC, latencia, tokens informados y estado (`pending`, `pending_budget`, `succeeded`, `failed`, `skipped_disabled`). Un mismo conjunto alerta/prompt/modelo/paquete reutilizará la explicación válida. |
| IA-009 | Solo errores transitorios, timeout, 429 o 5xx podrán reintentarse con espera exponencial y hasta tres intentos totales. Salida inválida o error de autenticación se registrarán como fallo sin bucle automático; un nuevo intento explícito reutilizará la alerta. |
| IA-010 | Si IA falla o está deshabilitada, la alerta conservará un resumen determinista con métrica, observado, referencia y regla, identificado como `template`. Nunca se presentará ese texto como una explicación generada por IA. |
| IA-011 | CI usará un proveedor simulado. La aceptación completa de IA requerirá además una ejecución controlada con un proveedor real configurado; un modo simulado o deshabilitado permitirá validar el resto pero no acreditará esa integración. |

**IA-012 — Contrato de alerta:** cada alerta contendrá `alert_id`, `analysis_id`, `snapshot_id`, `rule_id`, `ruleset_version`, `bucket_start_local`, `bucket_end_local` exclusivo, `pickup_zone_key`, `location_id`, `metric`, `unit`, `observed_value`, `baseline_median`, `baseline_mad`, `robust_score` nullable, `absolute_deviation`, `relative_deviation` nullable, `observed_support`, `reference_support`, `reference_bucket_count`, umbrales, dirección, severidad, `attention_level=N1`, `analysis_mode=retrospective`, `created_at_utc` y estado de explicación. Los campos deterministas serán inmutables; cada intento de explicación se registrará aparte.

## 11. Seguridad y operación

| ID | Requisito |
| --- | --- |
| SEG-001 | `.env`, tokens, certificados privados, datos raw, volúmenes y logs se excluirán de Git. `.env.example` contendrá únicamente nombres y ejemplos ficticios. CI ejecutará un escáner de secretos sobre los cambios. |
| SEG-002 | Se usarán credenciales SQL separadas: migrador con DDL, worker con permisos de proceso, API con permisos mínimos y Power BI con SELECT de vistas Gold y, cuando requiera monitoreo, audit.v_reconciliation. No se concederá DML ni acceso a originales para consumir estas vistas. API, worker y Power BI no usarán `sa`. El rol inicial transit_analytics_reader tendrá únicamente SELECT en las cuatro vistas; asignarlo al usuario ETL existente no elimina sus otros permisos, y la identidad Power BI dedicada sigue pendiente. |
| SEG-003 | Todos los endpoints `/api/v1` exigirán bearer token de entorno. Rol `reader` para GET y `operator` para GET/POST; tokens separados, comparados en tiempo constante y sin registro en logs. Un token válido de reader en POST devolverá 403. |
| SEG-004 | API y puerto SQL se publicarán únicamente en loopback por defecto. SQL usará conexión cifrada; una excepción de confianza de certificado local deberá ser explícita y limitada al entorno de desarrollo. Exponer fuera de localhost requerirá TLS y revisión del contrato. |
| SEG-005 | El servidor construirá las URLs oficiales a partir del manifiesto permitido; no aceptará URLs de usuario. Los redirects de descarga deberán validar también host permitido. `local_filename` será un basename permitido, sin rutas absolutas, separadores, traversal ni enlaces que salgan de la carpeta de entrada resuelta. |
| SEG-006 | SQL usará parámetros y listas permitidas para filtros/orden. El API y el agente no admitirán SQL proporcionado por usuarios. CORS estará deshabilitado salvo configuración explícita de orígenes. |
| SEG-007 | Solo se enviarán al proveedor IA agregados y evidencia de alerta; no secretos ni filas completas. No se añadirán identificadores personales a los datos públicos. |
| SEG-008 | Logs JSON incluirán `request_id`, `job_id`, `run_id`/`analysis_id` cuando aplique, fase, duración y código de error. Se redactarán credenciales, cabeceras Authorization y cadenas de conexión. |
| SEG-009 | La guía de operación documentará backup/restauración SQL y persistencia de originales. Reiniciar contenedores no deberá borrar datos ni activar un reset automático. Los resets destructivos quedarán fuera del flujo normal. |
| SEG-010 | Límites de red y tamaño serán configurables: descarga máxima inicial 1 GiB por archivo y cuerpo JSON API máximo 64 KiB. Superar un límite producirá error explícito y no dejará un archivo final incompleto. |

## 12. Pruebas y evidencia requerida

Las pruebas deberán verificar comportamiento y resultados, no replicar internamente el algoritmo. Los casos sintéticos se mantendrán separados de los archivos originales. Las suites necesarias son parte de la implementación posterior de esta especificación.

| ID | Prueba obligatoria | Requisitos cubiertos |
| --- | --- | --- |
| PR-001 | Contrato Parquet: columna ausente, columna extra, tipos integrales flotantes, nulos, infinitos y esquema incompatible; contrato CSV con LocationID repetido. | DAT-008 a DAT-010, DAT-014 |
| PR-002 | Reingesta secuencial y concurrente del mismo archivo con igual y distinta clave HTTP; cambio de bytes para el mismo período; hash de contenido repetido dentro del archivo conservado. | RF-003, DAT-004 a DAT-006, API-003 |
| PR-003 | Casos por cada regla DQ, límites exactos, fila con varias causas, viaje que cruza al siguiente mes y rechazo por inicio fuera del mes registrado; incluir bisiesto y cambio de año. | DQ-001 a DQ-016, DAT-012 |
| PR-004 | Integración con SQL Server real de CI: migraciones, FKs, unicidad, conteos por capa, calidad al 5 % y por encima del 5 %. No sustituir por SQLite para certificar SQL. | DAT-018 a DAT-020, DW-001 a DW-018, DQ-014 |
| PR-005 | Interrumpir el worker tras Bronze y durante staging Gold; expirar lease, reintentar y verificar ausencia de duplicados y preservación de la publicación previa. | ARQ-006 a ARQ-007, RNF-003 |
| PR-006 | API: autenticación, roles, 202/200/409/422/404/503, paginación estable, filtros, resultado vacío, OpenAPI y error sin secretos. | API-001 a API-022, SEG-003 |
| PR-007 | Fixture económico con nulos, importes negativos y distancias cero; contrastar cada medida DAX y API contra SQL independiente, bajo filtro temporal y ambas zonas. | BI-004 a BI-011, DQ-016 |
| PR-008 | Casos de anomalía y normalidad de las tres reglas; MAD cero/positivo, referencia cero, soporte 29/30, referencias 5/6, caída a cero, umbrales exactos y bucket no evaluable. | AN-001 a AN-014 |
| PR-009 | Repetir análisis con las mismas versiones y comprobar mismos resultados y alertas; cambiar configuración y comprobar separación de analysis_id. | AN-012, IA-012 |
| PR-010 | IA simulada: JSON inválido, referencia inventada, prompt injection en texto de zona, timeout, 429, credencial inválida, presupuesto agotado y fallback sin pérdida de alerta. | IA-001 a IA-010 |
| PR-011 | Revisar al menos cinco explicaciones reales, cubriendo las tres reglas y, entre casos reales o controlados, alza y caída; cotejar cifras visibles, hipótesis y referencias. Registrar modelo, prompt y resultado de revisión. | IA-002 a IA-004, IA-011 |
| PR-012 | Seguridad: ausencia de secretos en artefactos, token reader en POST, traversal, URL/redirect no permitido, inyección SQL y logs sanitizados. | SEG-001 a SEG-008 |
| PR-013 | Flujo completo con el archivo mensual, actualización de ambos dashboards con snapshot fijado y reinicio de Compose conservando datos. | RNF-002, RNF-008, BI-001, BI-012 a BI-015, SEG-009 |
| PR-014 | CI en GitHub Actions: lint, validación de contratos, pruebas unitarias, integración SQL, verificación de migraciones, build de imagen y escaneo de secretos; evidencias y resultados sin datos mensuales ni tokens reales. | RNF-006, SDD-005, SEG-001 |

**PR-015 — Oráculo mínimo de indicadores.** Prueba aislada del modelo semántico: las tuplas se inyectarán directamente en tablas/modelos sintéticos de prueba, sin atravesar Bronze/Silver ni modificar datos reales. El uso de distancia NULL verifica denominadores y BLANK, no la elegibilidad del pipeline: DQ-005 continúa rechazando distancia NULL y las pruebas end-to-end usarán fixtures compatibles con Silver. En este fixture semántico de cuatro viajes aceptados, usar tuplas `(total_amount, distance_miles, duration_minutes)` iguales a `(10,2,10)`, `(20,0,20)`, `(-5,3,30)`, `(NULL,NULL,40)`. Deberán obtenerse: 4 viajes válidos, 2 con importe, USD 30 de importe total, USD 15 de importe promedio, `5/3` millas de distancia promedio, 25 minutos de duración y USD 5 por milla. La fila con importe negativo sigue siendo viaje válido y conserva su distancia elegible. Esto evita certificar fórmulas que usen un mismo denominador para todas las métricas.

**PR-016 — Tolerancias de conciliación.** Los conteos y las claves deberán coincidir exactamente. Sumas monetarias SQL/API se contrastarán a seis decimales; la presentación monetaria Power BI podrá diferir como máximo USD 0,01 tras redondeo. Promedios y razones numéricos deberán diferir como máximo `1e-6` antes del formato. Porcentajes formateados a dos decimales deberán coincidir. Una diferencia superior no se justificará como redondeo sin diagnóstico.

## 13. Criterios de aceptación y trazabilidad

Todos los criterios siguientes son obligatorios para declarar completo el MVP. Si una integración no puede verificarse, se registrará como pendiente con su causa y no se marcará el producto como terminado.

| ID | Criterio de aceptación | Evidencia y requisitos relacionados |
| --- | --- | --- |
| CA-001 | El Parquet local y la adquisición oficial están soportados; archivo y catálogo tienen manifiesto y validación de esquema real. | PR-001, PR-013; RF-001, DAT-001 a DAT-010. |
| CA-002 | El mes completo recorre Bronze, Silver y Gold; recibidos = aceptados + rechazados, con calidad y causas trazables para el 100 % de las filas. | PR-003 a PR-004; RF-002, RF-008, DAT-018. |
| CA-003 | Reprocesar y recuperar una ejecución interrumpida no aumenta viajes ni alertas equivalentes; una falla no cambia Gold activo. | PR-002, PR-005, PR-009; RF-003, RNF-003, DAT-019 a DAT-020. |
| CA-004 | Existe esquema estrella con FKs válidas, grano consistente y un snapshot publicado por período. | PR-004; RF-004, DW-006 a DW-018. |
| CA-005 | Los dos dashboards se actualizan desde Gold, aplican los filtros definidos y permiten responder las ocho preguntas o muestran la limitación correspondiente. | PR-007, PR-013, PR-015 a PR-016; RF-005, RF-011, BI-001 a BI-015. |
| CA-006 | Todos los endpoints tienen contrato OpenAPI y pasan pruebas de éxito, error, autenticación, idempotencia y filtros. | PR-006, PR-012; RF-009, API-001 a API-022. |
| CA-007 | Las tres reglas detectan casos controlados y distinguen casos normales/no evaluables, con evidencia reproducible y sin exigir anomalías reales en enero. | PR-008 a PR-009; RF-006, AN-001 a AN-014. |
| CA-008 | El 100 % de alertas tiene identidad, evidencia y estado de explicación; la integración IA real supera la revisión de cinco casos y su fallo conserva el análisis. | PR-010 a PR-011; RF-007, RF-010, IA-001 a IA-012, RNF-007. |
| CA-009 | Compose, migraciones y guía permiten reconstruir el entorno; persisten datos tras reinicio y se registra el benchmark del mes completo. | PR-013; RNF-002, RNF-004 a RNF-005, RNF-008, ARQ-001 a ARQ-009. |
| CA-010 | No hay secretos en Git ni en evidencias; permisos, rutas, URLs y límites respetan el contrato. | PR-012, PR-014; RNF-001, SEG-001 a SEG-010. |
| CA-011 | CI está en verde y `docs/validation.md` relaciona cada requisito con implementación, prueba/evidencia y resultado, incluidos los controles manuales de Power BI e IA. | PR-001 a PR-016; RNF-006, SDD-001 a SDD-005. |

## 14. Decisiones de implementación que deberán registrarse

Estas decisiones no autorizan a omitir requisitos; deberán concretarse en `plan.md` y en la configuración antes de ejecutar la funcionalidad correspondiente.

| ID | Decisión pendiente y condición de cierre |
| --- | --- |
| DEC-001 | Perfilar el Parquet local: esquema, filas, códigos observados, rangos y nulos. Guardar un reporte reproducible y ajustar el contrato mediante nueva versión si existe incompatibilidad. No hay un perfil de contenido ejecutado como parte de este documento. |
| DEC-002 | Fijar versiones exactas, digest SQL Server 2022, librerías y herramienta de migración; demostrar compatibilidad del equipo, Docker y ODBC con ARQ-002. |
| DEC-003 | Elegir proveedor/modelo IA, credenciales, límites y costo por ejecución; registrar un `model_config_id` estable. El prompt y su esquema serán versionados independientemente del proveedor. |
| DEC-004 | Registrar recursos del equipo, ejecutar RNF-008 y establecer cualquier objetivo de rendimiento adicional con evidencia. El mes completo deberá terminar sin agotamiento de recursos para CA-009. |
| DEC-005 | Validar y congelar las descripciones de pagos, tarifas y proveedores aplicables a 2024, sin exigir que todos los códigos de un diccionario posterior existan en el archivo. |
| DEC-006 | Confirmar disponibilidad de Power BI Desktop y acceso local a SQL; documentar actualización y archivo entregable en `powerbi/`, con medidas y consultas también exportadas como texto para revisión. |

## 15. Referencias técnicas

Estas fuentes sustentan el significado de campos y las capacidades de herramientas; los umbrales, nombres, endpoints y reglas de este documento son decisiones del proyecto.

- [NYC TLC: Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
- [NYC TLC: Yellow Taxi Data Dictionary](https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf).
- [FastAPI: Background Tasks](https://fastapi.tiangolo.com/tutorial/background-tasks/).
- [Docker Compose: Control startup and shutdown order](https://docs.docker.com/compose/how-tos/startup-order/).
- [Microsoft: SQL Server en contenedores Linux](https://learn.microsoft.com/en-us/sql/linux/quickstart-install-connect-docker).
- [Microsoft: esquema estrella en Power BI](https://learn.microsoft.com/en-us/power-bi/guidance/star-schema).
- [Microsoft: función DIVIDE de DAX](https://learn.microsoft.com/en-us/dax/divide-function-dax).
