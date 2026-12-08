# Plan — Transit BI

**Versión:** 5.3.0 (ampliación del chat Azure sobre la entrega HTML).
**Fecha:** 2026-12-08.
**Contrato base:** [spec.md](spec.md), versión 5.2.0.
**Intención de negocio:** [intent.md](intent.md).  
**Estado:** cierre técnico conciliado mediante evidencias por tarea y acta. Ver [aceptación](docs/acceptance.md), [desglose](docs/task-reconciliation.md) y [matriz](docs/validation.md). HTML es la entrega visual principal; no se afirma un reporte PBIP nativo.

**Baseline de entrega 5.1, 2026-12-02:** 330 unitarias en CI y SQL Server real con dieciocho migraciones; diecisiete medidas DAX nativas; dashboards HTML/SQL y explicaciones reales persistidas revisados; backup/restore y reinicio sin pérdida. No hubo llamadas pagadas nuevas. La clave Azure no fue rotada por decisión expresa, registrada como riesgo aceptado. Evidencia vigente: [cierre](docs/evidence/final/README.md).

## 1. Propósito y reglas de ejecución

Este documento convierte la especificación en unidades de trabajo ejecutables y verificables, manteniendo la cadena:

**Objetivo de negocio → Requisito → Tarea → Código o artefacto → Prueba → Evidencia.**

- Cada tarea se iniciará cuando sus dependencias estén terminadas. La numeración permite un orden secuencial válido; no representa fechas ni implica ejecución concurrente de agentes.
- Cada fila define el cambio esperado, los requisitos que implementa, sus archivos previstos y una comprobación de salida. Los rangos de requisitos son inclusivos y mantienen el prefijo: `DQ-001 a DQ-004` comprende las cuatro reglas.
- Las rutas previstas se expresan desde la raíz del repositorio. Podrán ajustarse antes de implementar si se conserva la separación de responsabilidades de ARQ-009 y se actualiza la trazabilidad. Los nombres SQL, endpoints, fórmulas y reglas de `spec.md` siguen siendo obligatorios.
- Los casos sintéticos se usarán en desarrollo y CI; los archivos originales permanecerán inmutables y fuera de Git. El archivo local disponible permite comenzar sin descargar nuevamente el Parquet.
- Un impedimento de entorno, datos, licencia o proveedor se registrará con causa y requisito afectado. No habilita a sustituir tecnologías, bajar umbrales de calidad o declarar una tarea terminada.
- No se exige aprobación entre tareas rutinarias. Los cambios de alcance o contrato se resolverán conforme a SDD-003 antes de implementar el comportamiento distinto.
- Los estados admitidos serán `pendiente`, `en_curso`, `bloqueada` y `terminada`. Cada cambio se registrará en `docs/task-status.csv` al comenzar la implementación, con responsable, fecha, causa de bloqueo si aplica y evidencia de cierre.

La revisión 1.1.0 adopta la estructura de repositorio solicitada por el usuario: módulos bajo `src/`, Compose raíz `docker-compose.yml` y descriptor `powerbi/transit-bi.pbip`. Los directorios y archivos base ya creados son insumos para las tareas, no acreditan su cierre. Los directorios auxiliares de contratos, configuración, fixtures, consultas Power Query y evidencias se crearán dentro de la estructura conforme se implementen sus tareas. Los nombres de carpetas SQL no cambian los esquemas `bronze`, `silver` y `gold` del contrato.

La revisión 2.0.0 adopta Python 3.14 según ADR-0004. La preparación parcial del entorno y Docker se realizó por solicitud directa del usuario, antes de completar todas las dependencias documentales del orden original. Sus resultados no sustituyen esas dependencias ni permiten cerrar tareas: consultar `docs/environment/README.md` y `docs/task-status.csv`.

La revisión 3.0.0 incorpora las políticas Silver solicitadas: DECIMAL(19,4), duración en segundos, rechazo superior a 24 horas o distancia NULL/negativa, pasajeros 1–6 y persistencia sin DELETE. Los IDs históricos de tareas y requisitos se conservan. La implementación SQL del paquete adaptado y sus pruebas podrán aportar evidencia a las tareas de Silver sin declarar completas las capacidades adicionales de plataforma todavía pendientes.

La revisión 4.0.0 adopta el núcleo estrella solicitado en `03_gold.sql`: seis dimensiones físicas, hecho por archivo/fila y reemplazo transaccional del archivo. Catálogo Bronze se carga sin borrar registros existentes. Las pruebas deberán verificar rollback e idempotencia, así como claves, calendario y valores Silver/Gold. Los snapshots históricos, vistas de consumo, Power BI y demás componentes mantienen su alcance pendiente.

La revisión 4.1.0 incorpora las cuatro vistas iniciales y la auditoría completa 05. Sus verificaciones incluirán grupos/rollups, promedios ponderados por registros y controles negativos aislados. Las vistas con snapshots y métricas adicionales para IA mantienen tareas posteriores; no se declara Power BI, API o agente implementados por exponer consultas SQL.

La revisión documental 4.1.1 concilia evidencia de entorno, catálogo, capas, vistas, Power BI y perfiles de desarrollo. Amplía `docs/task-status.csv` con alcance verificado, faltante, tipo de evidencia, dependencias y criterio de salida; el desglose legible está en `docs/task-reconciliation.md`. Mantiene las 85 tareas y sus dependencias. Los avances locales previos fueron autorizados por el usuario antes del cierre de sus dependencias documentales; no se consideran autorización para saltarlas en la plataforma. La instrucción actual autoriza esta conciliación de T-001 y la revisión parcial de T-085, no una aceptación anticipada del MVP. Evidencia reproducible en `docs/evidence/reconciliation/`.

La revisión 5.0.0 aplica ADR-0008/0009 aprobados por el usuario: unifica zona desconocida -1, aclara el oráculo semántico PR-015 y selecciona Flyway 13.13.0 para migrate. Los ejemplos numéricos de nombres de migración se adaptarán a la convención Flyway al implementar T-011; no se duplicarán definiciones. T-001/T-002 se cierran solo con sus evidencias; T-003/T-004 separan preparación y comprobaciones pendientes de instalación/entorno.

La revisión documental 5.0.1 registra la autorización posterior de instalación, los locks con hashes y el wheel probado en un entorno limpio anidado en .venv; T-003/T-004/T-005 se verifican mediante EV-T-003/004/005. La aprobación de fixtures valida los generadores, no las suites PR completas ni los componentes futuros. El lint global anterior tiene deuda inventariada para T-006; no se ocultan incidencias ni se modifican los artefactos históricos para aparentar CI verde.

La revisión documental 5.0.2 registra T-006 en curso: workflow y escáner configurados, lint legacy corregido con prueba de equivalencia AST y 95 unitarias locales aprobadas. Se mantienen evidencias históricas y se vinculan hashes anteriores/nuevos; no se reejecutaron SQL ni cargas. El cierre requiere ejecución verde real en GitHub tras publicar una rama autorizada con los cambios y sus dependencias aún no confirmadas.

La revisión documental 5.0.3 registra la publicación autorizada de ci/t006-20261201, el run verde real (701aeb5) tras corregir la creación de temporales en checkout limpio, y los entregables T-007/T-008. El perfil no cambia el origen ni verifica procedencia oficial; los nuevos contratos no se conectan silenciosamente al CLI legado. Los IDs, dependencias y reglas de spec.md 5.0.0 se conservan.

## 2. Identificadores de los objetivos de negocio

Los IDs OB son alias de los ocho objetivos específicos ya enumerados en `intent.md`, sección 3. No añaden objetivos ni modifican su contenido. Permiten referenciarlos sin cambiar el documento de intención.

| ID | Referencia en intent.md | Resultado de negocio esperado |
| --- | --- | --- |
| OB-001 | Objetivo específico 1 | Ingesta por lotes identificable y reproducible. |
| OB-002 | Objetivo específico 2 | Datos originales conservados, limpieza y calidad trazables. |
| OB-003 | Objetivo específico 3 | Modelo dimensional para explorar movilidad por tiempo y zonas. |
| OB-004 | Objetivo específico 4 | Indicadores económicos y operativos definidos de forma consistente. |
| OB-005 | Objetivo específico 5 | Dashboards estratégicos y operativos conectados a Gold. |
| OB-006 | Objetivo específico 6 | Detección reproducible de comportamientos atípicos. |
| OB-007 | Objetivo específico 7 | Alertas N1 explicadas por IA y sustentadas en evidencia. |
| OB-008 | Objetivo específico 8 | Trazabilidad SDD, versionamiento y validación de la entrega. |

## 3. Definición de tarea terminada y evidencias

Una tarea estará **terminada** cuando exista el artefacto indicado, su verificación haya pasado y la matriz de trazabilidad registre los resultados. Tener código escrito o un dashboard dibujado no basta para cerrarla.

Para cada tarea T-NNN se reservará la evidencia **EV-T-NNN**, con manifiesto en `docs/evidence/T-NNN/evidence.md`. Ese manifiesto deberá contener:

1. Objetivo OB, requisitos de `spec.md`, tarea y criterio de aceptación relacionado cuando corresponda.
2. Archivos implementados y commit o versión de artefacto que se revisó; si aún no hay commit, identificador inequívoco del árbol/artefacto probado y su hash.
3. Prueba PR aplicable, comando reproducible o pasos manuales, entrada/fixture, resultado esperado y resultado obtenido.
4. Fecha UTC, entorno y versiones; `run_id`, `snapshot_id`, `analysis_id` o hash de archivo cuando aplique.
5. Enlaces a reportes, consultas, capturas o artefactos de CI, con secretos redactados y sin incluir el Parquet mensual.

Los reportes grandes podrán permanecer como artefactos de CI o archivos locales excluidos de Git; el manifiesto conservará su ubicación, hash y datos de retención. Si se pierde un artefacto necesario, la verificación deberá repetirse. Las capturas servirán para revisar visuales; las conciliaciones numéricas deberán incluir consultas o exportaciones comprobables.

`docs/validation.md` será la matriz consolidada. Se abrirá en T-001 y se actualizará al cerrar cada tarea; T-085 revisará su integridad. Tendrá una fila por relación requisito–tarea–prueba, permitiendo varias tareas por requisito.

| Objetivo | Requisito | Tarea | Código/artefacto | Prueba | Evidencia | Estado |
| --- | --- | --- | --- | --- | --- | --- |
| OB-004 | BI-008 | T-072 | `powerbi/measures/ratios.dax` | PR-007, PR-015, PR-016 | EV-T-072 y conciliación EV-T-076 | pendiente |
| OB-006 | AN-008 | T-056 | `src/monitoring/anomalies/demand.py` | PR-008 | EV-T-056 | verificado; ver EV-T-056 |

Estos ejemplos indican relaciones planeadas. Solo una evidencia obtenida permitirá cambiar el estado a terminado.

## 4. Catálogo de tareas

### Fase A. Base SDD, repositorio y contratos

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-001 | OB-008 | SDD-001 a SDD-005 | Crear la matriz de trazabilidad, registro de tareas y plantilla de evidencias, tomando como baseline los tres documentos SDD. | Ninguna | `docs/validation.md`, `docs/task-status.csv`, `docs/evidence/template.md` | Inventario de requisitos sin IDs desconocidos; cada objetivo tiene tareas; EV-T-001 registra versiones de documentos. |
| T-002 | OB-008 | ARQ-009, RNF-001, SEG-001 | Inicializar o verificar Git, crear estructura de carpetas, exclusiones y plantilla de PR con IDs. Registrar destino/visibilidad del repositorio GitHub y configurar su remoto cuando esté disponible. | T-001 | `.gitignore`, `.dockerignore`, `.github/pull_request_template.md`, `docs/repository.md` | Git excluye raw, secretos, volúmenes y logs; remoto documentado sin tokens en su URL; archivo original intacto. |
| T-003 | OB-008 | ARQ-002, SDD-005, DEC-002 | Configurar Python 3.14, empaquetado, dependencias exactas, lockfile y herramientas de lint/pruebas. | T-002 | `pyproject.toml`, archivo lock, `src/ingestion/__init__.py` | Entorno limpio instala desde lockfile y ejecuta importación, lint y una prueba mínima. |
| T-004 | OB-008 | RNF-002, ARQ-002, DEC-002, DEC-004 | Inventariar CPU, RAM, disco, Docker, compatibilidad x86-64 y ODBC; fijar digest SQL Server 2022 y herramienta de migraciones. | T-003 | `docs/environment.md`, `infra/docker/config/runtime-versions.json` | Versiones, recursos y digest verificables; incompatibilidades registradas, sin afirmar un benchmark aún. |
| T-005 | OB-002, OB-004, OB-006 | PR-001 a PR-003, PR-007 a PR-010, PR-015 | Crear generadores de fixtures: esquemas válidos/inválidos, filas de calidad, oráculo de cuatro viajes y series de anomalías. | T-003 | `tests/fixtures/builders.py`, `tests/fixtures/README.md` | Fixtures pequeños y deterministas; oráculo semántico aislado contiene las cuatro tuplas de PR-015, sin pasar por Silver; ningún caso modifica el archivo original. |
| T-006 | OB-008 | RNF-006, PR-014, SEG-001 | Crear CI inicial con instalación bloqueada, lint, pruebas disponibles y escaneo de secretos. | T-002, T-003, T-005 | `.github/workflows/ci.yml`, configuración de escaneo | Ejecución inicial verde con fixtures; no usa datos mensuales ni credenciales reales. Se ampliará en T-080. |
| T-007 | OB-001, OB-002 | DAT-003, DAT-008, DAT-010, DEC-001 | Implementar y ejecutar el perfil del Parquet local: metadatos, filas, tipos, códigos, rangos y nulos por bloques. | T-003, T-004 | `src/ingestion/profile.py`, `docs/data-profile.md` | Reporte reproducible con SHA-256 y esquema real; procedencia local no verificada explícita; sin cargar el archivo completo en memoria. |
| T-008 | OB-001, OB-002 | DAT-001 a DAT-002, DAT-008 a DAT-010, API-002 | Materializar contratos versionados de fuentes, manifiesto y esquema de viajes usando el perfil real. Resolver incompatibilidades mediante SDD. | T-007 | `docs/data_dictionary/contracts/source-manifest.schema.json`, `docs/data_dictionary/contracts/yellow-2024.schema.json`, `infra/docker/config/sources.json` | PR-001 pasa para columnas obligatorias/opcionales y extras; fuentes y versión de esquema explícitas. |
| T-009 | OB-002, OB-003 | DAT-001, DAT-007, DAT-009, DW-003, SEG-005 | Adquirir el catálogo oficial de zonas, calcular su hash y validar columnas y unicidad; preparar su contrato de lectura. | T-008 | `src/ingestion/zones.py`, `docs/data_dictionary/contracts/zones.schema.json`, manifiesto del catálogo | CSV válido aceptado; LocationID duplicado o esquema inválido impiden uso/publicación; URL permitida registrada. |
| T-010 | OB-002, OB-003 | DQ-010, DW-009, DW-015, DEC-005 | Contrastar los códigos observados de 2024 y congelar catálogos de pago, proveedor y tarifa con sus fuentes. | T-007, T-008 | `infra/docker/config/catalogs/`, `docs/catalog-decisions.md` | Los códigos tienen significado validado o estado desconocido; no se importan interpretaciones posteriores sin justificación. |

### Fase B. Infraestructura y migraciones SQL

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-011 | OB-003, OB-008 | ARQ-004, SDD-005, RNF-002 | Preparar ejecutor y primera migración para crear `TransitBI` y esquemas `ops`, `bronze`, `silver`, `gold`. | T-004 | `sql/migrations/V001__schemas.sql`, ejecutor de migraciones | El ejecutor enumera versiones/checksums y detecta migraciones inconsistentes en pruebas de control. La aplicación real se verificará en T-012. |
| T-012 | OB-008 | ARQ-001 a ARQ-004, SEG-004, SEG-009 | Definir SQL Server en Compose con digest fijado, volumen, puerto loopback y healthcheck; aplicar la migración inicial. | T-004, T-011 | `docker-compose.yml` — servicio `sqlserver` | SQL responde cifrado; migrar desde vacío y repetir no duplica objetos; versión registrada y datos persistentes tras reinicio; puerto solo loopback. |
| T-013 | OB-008 | ARQ-001 a ARQ-003, RNF-001, SEG-001 | Construir imagen Python para API y worker con ODBC/lockfile y preparar imagen Flyway 13.13.0 para migrate, ambas sin datos/secretos. | T-003, T-004, T-012 | `infra/docker/Dockerfile`, `.dockerignore` | Imagen Python se construye, importa dependencias y conecta por ODBC al SQL de prueba; migrador Flyway usa JDBC y valida su versión/digest, sin credenciales embebidas. |
| T-014 | OB-008 | SEG-002, SEG-004, SEG-006 | Crear roles y permisos separados para migración, worker, API y Power BI, parametrizando credenciales. | T-011, T-012 | `sql/migrations/V002__roles.sql`, `docs/sql-permissions.md` | Cada identidad ejecuta solo operaciones necesarias; usuario Power BI no puede modificar tablas; ningún servicio usa `sa`. |
| T-015 | OB-001, OB-008 | DAT-002, DAT-016 a DAT-017, DAT-020, DW-001, DW-018 | Crear tablas operativas, restricciones de archivo/hash, idempotencia, ejecución, lease y publicación activa única. | T-011, T-008 | `sql/migrations/V003__ops.sql` | SQL rechaza hash duplicado, clave incompatible y dos publicaciones activas para igual servicio/período. |
| T-016 | OB-001, OB-002 | DAT-004, DW-002 a DW-003 | Crear Bronze de viajes y zonas, con claves de archivo/fila, contenido original y metadatos. | T-015, T-008, T-009 | `sql/migrations/V004__bronze.sql` | Viajes y catálogo se insertan con trazabilidad; insertar la misma clave falla sin duplicar filas. |
| T-017 | OB-002 | DAT-010 a DAT-015, DW-004 a DW-005 | Crear Silver canónico y tabla de incidencias con grano, tipos decimales y unicidad definidos. | T-016 | `sql/migrations/V005__silver.sql` | Tipos, nulabilidad y constraints contrastados contra DAT-010; múltiples causas no duplican una misma regla por fila. |
| T-018 | OB-003 | DW-006 a DW-007, DW-015 | Crear dim_date y dim_time con calendario continuo y 24 franjas; reutilizar por rol origen/destino. | T-011 | `sql/migrations/V006__dimensional_core.sql` incluye `sql/03_gold.sql` | Día ISO independiente de DATEFIRST/idioma; horas 0–23; fechas de destino que crucen a febrero incluidas; no inventar fecha/hora desconocida para el hecho elegible. |
| T-019 | OB-003 | DW-008 a DW-009, DW-014 a DW-015 | Crear dimensiones de zona, proveedor, pago y tarifa, conservando claves naturales y miembro -1. | T-009, T-010, T-011 | `sql/migrations/V006__dimensional_core.sql`, `V007__catalogs.sql`, manifiesto del catálogo | Catálogo sin pérdidas, códigos nuevos conservados, NULL/zonas sin correspondencia resuelven a -1; procedencia de etiquetas documentada. |
| T-020 | OB-003, OB-004 | DW-010 a DW-011, DW-014, DW-018 | Crear FactTrip y FactQualityRow con medidas, flags, snapshots, FKs e índices iniciales. | T-015, T-017, T-018, T-019 | `sql/migrations/V008__facts.sql` | Granos únicos y referencias inválidas rechazadas; calidad admite filas rechazadas con fecha/zona desconocida. |
| T-021 | OB-006, OB-007 | DW-012 a DW-013, AN-012 a AN-013, IA-008, IA-012 | Crear tablas de análisis, evaluaciones, alertas e intentos de explicación. | T-015, T-018, T-019 | `sql/migrations/V009__alerts.sql` | Restricciones impiden alertas equivalentes y mantienen explicaciones separadas de la evidencia inmutable. |
| T-022 | OB-008 | ARQ-001, ARQ-003 a ARQ-005, RNF-002 | Declarar servicios migrador, API y worker en Compose, sus comandos, dependencias por salud y volúmenes separados. | T-012 a T-021 | `docker-compose.yml`, configuración de entrypoints | Validar `docker compose config` y ejecutar SQL/migrador con todas las migraciones. El arranque de API y worker se comprobará en T-025 y T-029, cuando exista su código. |

### Fase C. Servicios base y cola persistente

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-023 | OB-008 | RNF-001, SEG-001, SEG-004, SEG-010 | Implementar settings tipados, secretos por entorno, límites de red/tamaño y plantilla de configuración. | T-008, T-013 | `src/api/settings.py`, `.env.example` | Configuración inválida falla explícitamente; plantilla sin secretos; límites de 1 GiB y 64 KiB configurables. |
| T-024 | OB-008 | RNF-005, SEG-008 | Añadir logging JSON, request/job/run IDs, tiempos, filas y captura de memoria máxima por etapa. | T-023 | `src/monitoring/observability.py`, `tests/unit/test_logging.py` | Logs correlacionables; pruebas detectan y redactan tokens, Authorization y cadenas de conexión. |
| T-025 | OB-008 | API-007 a API-008, ARQ-003 | Implementar aplicación FastAPI y endpoints live/ready con comprobación SQL y de migraciones. | T-022, T-023, T-024 | `src/api/app.py`, `api/routes/health.py` | API arranca en Compose tras migrar; live no llama a proveedores; ready devuelve 503 sin DB o con migraciones pendientes y 200 al recuperarse. |
| T-026 | OB-008 | SEG-003, SEG-006, API-021 | Implementar bearer tokens reader/operator y CORS deshabilitado por defecto. | T-025 | `src/api/security.py` | GET protegido devuelve 401 sin token; reader obtiene 403 en POST; operador accede; comparación en tiempo constante. |
| T-027 | OB-008 | API-001 a API-006, API-020 a API-021, SEG-010 | Definir esquemas estrictos, errores uniformes, paginación estable y tratamiento de Idempotency-Key y límites HTTP. | T-008, T-025, T-026 | `src/api/schemas.py`, `api/errors.py`, `api/pagination.py` | UUID/enums/campos extra inválidos producen 422 uniforme; límites/cursor validados; errores no exponen trazas. |
| T-028 | OB-001, OB-008 | RF-003, ARQ-006, DAT-016, API-003, DW-018 | Implementar repositorio de trabajos: encolado idempotente, reclamación atómica, lease y heartbeat. | T-015, T-023, T-024 | `src/monitoring/jobs.py` | Dos consumidores no reclaman el mismo trabajo; misma clave/cuerpo reutiliza y cuerpo diferente produce conflicto. |
| T-029 | OB-001, OB-008 | ARQ-005 a ARQ-007, DAT-016, RNF-003 | Implementar bucle del worker, despacho por tipo, estados, reintentos y recuperación tras lease expirado. | T-022, T-028, T-025 | `src/monitoring/worker.py` | API y worker arrancan con migraciones completas; el fallo de migrador bloquea su arranque. Lease 120 s, heartbeat 30 s y máximo tres intentos verificados con reloj controlado. |

### Fase D. Adquisición e ingesta Bronze

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-030 | OB-001 | RF-001, DAT-003 a DAT-004, SEG-005 | Implementar entrada local por basename permitido, resolver ruta y conservar original con procedencia `local_unverified`. | T-008, T-023 | `src/ingestion/local_source.py` | Importación local funciona sin red; rutas absolutas, traversal y enlaces fuera de la carpeta resuelta se rechazan. |
| T-031 | OB-001 | RF-001, DAT-001, DAT-007, SEG-005, SEG-010 | Implementar descarga oficial de Parquet por streaming, temporales, redirects permitidos, timeouts y reintentos. | T-008, T-023 | `src/ingestion/downloader.py` | Pruebas de red simulada pasan; adquisición oficial controlada registra procedencia; un fallo no deja archivo final truncado. |
| T-032 | OB-001, OB-002 | DAT-002, DAT-005, DAT-008, API-021 | Registrar SHA-256, esquema, filas y manifiesto; resolver reutilización y conflicto de bytes distintos para igual período. | T-015, T-030, T-031 | `src/ingestion/registry.py`, `data/processed/manifests/` | Hash repetido reutiliza fuente; conflicto conocido o descubierto por worker sigue la semántica HTTP/trabajo de API-021. |
| T-033 | OB-001, OB-002 | RF-002, RNF-004, DAT-004, DW-002 a DW-003 | Cargar viajes y zonas en Bronze por bloques, numerando filas globalmente y registrando checkpoints. | T-016, T-029, T-032, T-009 | `src/ingestion/bronze_loader.py` | Tamaño máximo de bloque verificado; original coincide con Bronze; reiniciar una fase no duplica archivo/fila. |
| T-034 | OB-002 | DAT-006, DQ-012 | Calcular hash canónico de contenido y detectar grupos coincidentes conservando todas las filas. | T-033 | `src/data_quality/duplicates.py` | Dos filas iguales generan observación en ambas; total de filas no disminuye; hash independiente de su posición. |

### Fase E. Normalización y calidad Silver

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-035 | OB-002, OB-004 | DAT-010 a DAT-015 | Implementar conversión canónica de timestamps, decimales y códigos; calcular duración sin usar zona del host. | T-008, T-017, T-033 | `src/transformation/canonical.py` | Casos nulos, NaN, infinitos, fracciones y overflow verificados; mitad decimal y precisión cumplen el contrato. |
| T-036 | OB-002 | DQ-001 a DQ-004, DAT-011 a DAT-013 | Implementar validaciones temporales, rechazo fuera de mes y duración superior a 24 horas sin eliminar filas persistentes. | T-035 | `sql/02_silver.sql`, `src/data_quality/pipeline.py` | Igualdad fin/inicio y más de 86 400 segundos rechazan; 86 400 pasa; viaje iniciado en enero y terminado en febrero se evalúa por inicio y duración. |
| T-037 | OB-002, OB-004 | DQ-005 a DQ-008, DQ-011 | Rechazar analíticamente distancia NULL/negativa; marcar importes, distancia cero y pasajeros irregulares, sin imputar ni borrar filas. | T-035 | `sql/02_silver.sql`, `src/data_quality/pipeline.py` | NULL no equivale a cero; negativos pequeños no desaparecen por redondeo; pasajeros 6/7 y advertencias sin rechazo probados. |
| T-038 | OB-002, OB-003 | DQ-009 a DQ-010, DW-014 | Resolver zonas y códigos contra catálogos versionados, con desconocidos explícitos. | T-009, T-010, T-019, T-035 | `src/data_quality/pipeline.py`, `src/data_quality/catalogs.py` | Zona inexistente no elimina viaje; código original preservado; no se confunde miembro técnico -1 con LocationID desconocidos que sí existen en el catálogo. |
| T-039 | OB-002, OB-004 | DQ-013, DQ-016, DAT-015 | Implementar comprobación de componentes y predicados de elegibilidad por métrica, tratando nulos como no elegibles. | T-035, T-036, T-037, T-038 | `src/data_quality/eligibility.py`, `data_quality/amount_check.py` | Tolerancia USD 0,02 verificada; opcional ausente no se imputa a cero; negativos y distancia cero tienen flags correctos. |
| T-040 | OB-002 | RF-008, DW-004 a DW-005, DQ-015 | Orquestar reglas y persistir cada fila Silver y sus causas mediante UPDATE/INSERT, sin DELETE de Bronze/Silver; contar filas observadas distintas. | T-017, T-034, T-036 a T-039 | `sql/02_silver.sql`, `src/data_quality/pipeline.py`, `src/transformation/service.py` | PR-003: todas las filas conservadas, causas múltiples y reproceso sin pérdida; probar un trigger que impida DELETE en una base sintética. |
| T-041 | OB-002 | DAT-018, DQ-014, RF-008 | Conciliar recibidos/aceptados/rechazados y aplicar compuerta de rechazo antes de publicar. | T-040, T-015 | `src/data_quality/reconciliation.py`, `infra/docker/config/quality-v1.json` | Fixtures con 5 % pasan y con más de 5 % fallan; resultado y diagnóstico persistidos; ninguna publicación parcial. |

### Fase F. Carga dimensional, publicación e indicadores SQL

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-042 | OB-003 | RF-004, DW-006 a DW-009, DW-014 a DW-015 | Poblar dimensiones deterministas y versionadas desde fechas y catálogos validados. | T-018, T-019, T-040 | `src/transformation/warehouse/dimensions.py` | Cargas repetidas conservan claves; fecha de febrero y desconocidos disponibles; todas las referencias Silver resuelven. |
| T-043 | OB-002, OB-003 | DW-011, DAT-018 | Cargar FactQualityRow para cada fila recibida, incluidos rechazos y fechas inválidas. | T-020, T-041, T-042 | `sql/migrations/V013__pipeline_publication.sql` | Conteo igual al recibido; observados cuentan filas, no incidencias; fecha/hora inválida permanece ausente, sin crear día/hora desconocido; zonas sin correspondencia usan -1 conforme a DW-011/DW-014. |
| T-044 | OB-003, OB-004 | RF-004, DW-010, DW-014, DW-018 | Cargar gold.fact_trip solo con elegibles y trasladar medidas/flags de Silver sin reinterpretarlos. | T-020, T-041, T-042 | `sql/03_gold.sql`; módulo Python adicional si se necesita | Conteo igual a elegibles, nueve FKs dimensionales y FK a Bronze válidas, medidas/flags idénticos y PK archivo/fila sin duplicados. |
| T-045 | OB-001, OB-003 | RF-003, RNF-003, DAT-017 a DAT-021 | Verificar reemplazo transaccional por archivo y diseñar después la publicación histórica versionada pendiente. | T-043, T-044, T-015 | `sql/03_gold.sql`, pruebas de rollback; `src/transformation/warehouse/publication.py`, `V013__pipeline_publication.sql` | Reproceso no duplica hechos; un fallo posterior al DELETE restaura hechos y dimensiones anteriores. Esto no acredita snapshots históricos ni API de publicaciones. |
| T-046 | OB-003, OB-004, OB-006 | RF-005, DW-016 a DW-018 | Crear las cuatro vistas iniciales 04 y validar 05 completo; mantener pendientes las vistas semánticas, de alertas, calidad y snapshots adicionales. | T-021, T-045 | `sql/04_views.sql`, `sql/05_validate.sql`, helpers y pruebas; formalizado mediante V010 y referencias canónicas | Grupos y rollups concilian sin duplicación; promedios correctos; guardas fallan ante corrupción sintética y se detectan diferencias por registro aunque las sumas cancelen. No se promete el resto de vistas por esta fase inicial. |
| T-047 | OB-004 | BI-004 a BI-011, PR-007, PR-015 a PR-016 | Escribir consultas SQL independientes de referencia para indicadores, filtros y conciliación del oráculo. | T-005, T-046 | `tests/integration/reference/metrics.sql`, `tests/integration/test_metric_oracle.py` | Oráculo produce 4 viajes, USD 30, promedio USD 15, 5/3 millas, 25 minutos y USD 5/milla, con tolerancias PR-016. |

### Fase G. API de datos y verificación de contratos

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-048 | OB-001 | RF-009, API-003, API-006, API-009, API-021 | Implementar POST de ingestas y conectar el trabajo del worker al flujo Bronze–Silver–Gold. | T-027, T-029, T-032, T-033, T-040, T-045 | `src/api/routes/data.py`, `src/api/repository.py`, `src/ingestion/service.py` | Responde 202 con Location sin esperar el mes; repetición completa 200 reused; conflicto asíncrono persiste como fallo. |
| T-049 | OB-001, OB-002 | RF-008 a RF-009, API-010 a API-012 | Implementar consulta de trabajos, ejecuciones y resumen de calidad. | T-027, T-028, T-040, T-041 | `src/api/routes/data.py`, `tests/integration/api/test_data_contracts.py` | Estados, intentos y conteos coinciden con SQL; UUID inexistente devuelve 404; diagnóstico sin secretos. |
| T-050 | OB-003 | API-013, DAT-020 a DAT-021 | Implementar consulta de publicación activa y estado independiente de análisis. | T-027, T-045, T-021 | `src/api/routes/data.py` | Sin publicación devuelve 404; datos publicados no se invalidan por IA caída o referencia insuficiente. |
| T-051 | OB-004 | API-014, API-020, API-022, SEG-006 | Implementar indicadores escalares por snapshot, rango inclusivo/exclusivo y ambas zonas, con denominadores y unidades. | T-027, T-046, T-047 | `src/api/routes/data.py`, `src/api/repository.py`, `tests/integration/api/test_metric_oracle.py` | SQL y JSON coinciden; población vacía da conteos 0 y razones null; filtros inválidos 422 y sin SQL libre. |
| T-052 | OB-008 | PR-006, API-001 a API-014, API-020 a API-022 | Completar pruebas API de datos, OpenAPI, idempotencia, errores, filtros y paginación común. | T-048 a T-051, T-026, T-027 | `tests/integration/api/test_data_contracts.py`, `docs/data_dictionary/contracts/openapi.json` | Casos positivos/negativos pasan; contrato exportado no contiene rutas funcionales sin autenticación. Se ampliará con análisis/IA. |

### Fase H. Detección determinista y alertas

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-053 | OB-006 | AN-001, AN-004 a AN-005, SDD-005 | Fijar configuración `anomaly-v1`, esquema de parámetros y hash canónico de reglas. | T-008, T-005 | `infra/docker/config/anomaly-v1.json`, `docs/data_dictionary/contracts/anomaly-config.schema.json` | Umbrales y mínimos coinciden con spec; cambiar un parámetro modifica el hash; modo retrospectivo explícito. |
| T-054 | OB-006 | AN-002 a AN-006, DW-017 | Construir buckets completos por hora/zona y referencias de otras fechas con igual day_type, excluyendo la evaluada. | T-046, T-053 | `src/monitoring/anomalies/reference.py` | Caída a cero visible solo sobre mes publicado; zona -1 excluida y reportada; 5 referencias no evalúan y 6 sí. |
| T-055 | OB-006 | AN-007, AN-011, PR-008 | Implementar mediana, MAD, score robusto, desvíos y severidad como funciones puras. | T-005, T-053 | `src/monitoring/anomalies/statistics.py` | Casos pares/impares, MAD cero/positivo, referencia cero y umbrales exactos verificados sin redondear antes. |
| T-056 | OB-006 | RF-006, AN-005 a AN-008 | Implementar regla `demand_hourly`, con soporte de referencia y detección de caída a cero. | T-054, T-055 | `src/monitoring/anomalies/demand.py`, `tests/unit/test_anomalies.py` | Referencias 100 y observado 0 generan high; observado 110 normal; mediana menor de 20 no evaluable. |
| T-057 | OB-006 | RF-006, AN-005 a AN-007, AN-009 | Implementar regla `amount_hourly` sobre suma/conteo elegibles del total. | T-054, T-055 | `src/monitoring/anomalies/amount.py`, `tests/unit/test_anomalies.py` | Soporte 29 no evalúa; con 30, referencias USD 20 y observado USD 30 generan medium; negativos no contaminan la población. |
| T-058 | OB-006 | RF-006, AN-005 a AN-007, AN-010 | Implementar regla `duration_hourly` sobre minutos y soporte elegible. | T-054, T-055 | `src/monitoring/anomalies/duration.py`, `tests/unit/test_anomalies.py` | Referencias 10 y observado 20 con soporte suficiente generan high; casos normales y mínimo exacto verificados. |
| T-059 | OB-006, OB-007 | DW-012 a DW-013, AN-012 a AN-014, IA-012, PR-008 a PR-009 | Orquestar análisis, persistir todas las evaluaciones y crear alertas únicas con evidencia inmutable y resumen determinista. | T-021, T-029, T-056 a T-058 | `src/monitoring/anomalies/pipeline.py`, `tests/integration/api/test_analyses.py` | Reanálisis idéntico no duplica; configuración distinta separa análisis; normales/no evaluables visibles; alerta guarda referencias y umbrales. |
| T-060 | OB-006 | API-003, API-006, API-015 a API-016, API-021 | Implementar POST de análisis y consulta del resultado por analysis_id. | T-027, T-028, T-059 | `src/api/routes/data.py`, `tests/integration/api/test_analyses.py` | Snapshot no publicado/versiones inexistentes se rechazan; API encola y devuelve soportes/estados coherentes. |
| T-061 | OB-007 | RF-007, API-004, API-017 a API-018, IA-012 | Implementar listado y detalle de alertas con filtros, cursor y evidencia completa. | T-027, T-059 | `src/api/routes/data.py`, `tests/integration/api/test_analyses.py` | Paginación sin duplicados en conjunto estable; filtros de severidad/regla funcionan; explicaciones múltiples no multiplican alertas. |

### Fase I. Agente IA e interpretación segura

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-062 | OB-007 | IA-001, IA-003 a IA-005, SEG-007 | Construir paquete mínimo de evidencia y modelo estricto de salida, con lista de referencias permitidas. | T-059, T-008 | `src/ai_agent/evidence.py`, `ai_agent/schemas.py` | Paquete sin filas completas/secretos; límites de textos y claves extra comprobados; referencia inventada rechazada. |
| T-063 | OB-007 | IA-002 a IA-005, SDD-005 | Crear prompt español versionado y validador; separar prosa de cifras deterministas y tratar textos de datos como contenido. | T-062 | `src/ai_agent/prompts/v1.txt`, `ai_agent/validation.py` | Casos de instrucciones en nombre de zona no otorgan herramientas ni cambian severidad/evidencia; salida inválida no se publica como válida. |
| T-064 | OB-007, OB-008 | DEC-003, IA-006, SEG-001, SEG-007 | Seleccionar proveedor/modelo, registrar model_config_id, costos y límites y documentar variables secretas necesarias. | T-023, T-062 | `infra/docker/config/models.json`, `docs/ai-provider.md` | Configuración registrada sin credenciales; presupuesto y límites comprobables; si falta acceso, integración real queda bloqueada y explícita. |
| T-065 | OB-007 | IA-006, IA-008 a IA-009, RNF-007 | Implementar adaptador de proveedor y simulado, timeout, validación de respuesta, reintentos y telemetría de uso. | T-063, T-064, T-024 | `src/ai_agent/providers.py`, `tests/unit/test_ai_provider.py` | Hasta tres intentos solo para errores transitorios; 30 s de timeout, 800 tokens y 6 000 caracteres verificados; auth inválida no entra en bucle. |
| T-066 | OB-007 | IA-007 a IA-010, RNF-007, DAT-021, PR-010 | Implementar presupuesto de 20 explicaciones, orden estable, caché por versiones/paquete, estados y fallback identificado como template. | T-021, T-059, T-065 | `src/ai_agent/service.py`, `tests/integration/test_explanations.py` | Alerta 21 queda pending_budget; fallo conserva evidencia; reejecución no cobra ni persiste una explicación válida duplicada. |
| T-067 | OB-007 | RF-010, API-003, API-006, API-019, PR-006 | Implementar POST de explicación individual y completar contratos API del agente. | T-028, T-061, T-066 | `src/api/routes/explanations.py`, `tests/integration/api/test_explanations.py` | Reintenta una fallida sin crear nueva anomalía; idempotencia y permisos verificados; OpenAPI actualizado con análisis/alertas/IA. |
| T-068 | OB-007 | IA-011, PR-011, CA-008 | Ejecutar integración controlada con proveedor real y revisar cinco explicaciones de las tres reglas, incluyendo alza y caída. | T-059, T-064 a T-067 | `docs/ai-review.md`, manifiestos de explicaciones reales | Cinco casos cotejados con evidencia y checklist semántico; fixtures permitidos pero proveedor real obligatorio; registrar costo/modelo/prompt. |

### Fase J. Modelo Power BI, DAX y dashboards

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-069 | OB-005 | DEC-006, ARQ-008, SEG-002 | Confirmar Power BI Desktop, acceso al SQL local y cuenta solo lectura; registrar formato entregable y procedimiento de refresh. | T-012, T-014, T-046 | `powerbi/README.md`, `docs/powerbi-environment.md` | Prueba de conexión Gold sin DDL/DML y ubicación del archivo de proyecto acordada; licencia o ausencia de app registradas como impedimento. |
| T-070 | OB-003, OB-005 | BI-001 a BI-003, DW-016 | Crear Power Query y modelo con SnapshotId/AnalysisId fijados, zonas por rol y relaciones 1:* unidireccionales. | T-069, T-046, T-059 | `powerbi/model/model.bim`, `powerbi/queries/`, `src/api/routes/bi.py` | Inspección de relaciones y refresh HTML/API consistente (ADR-0013); todos los hechos usan el mismo snapshot y análisis compatible, sin relaciones hecho-hecho. |
| T-071 | OB-004, OB-005 | BI-004 a BI-007 | Crear medidas de volumen/calidad, importe total/promedio, distancia y duración con sus poblaciones elegibles. | T-070, T-047 | `powerbi/measures/core.dax` y medidas en el modelo | Oráculo y población vacía dan resultados del spec; importes no elegibles no cambian el conteo de viajes aceptados. |
| T-072 | OB-004, OB-005 | BI-008 a BI-010 | Crear importe por milla, participaciones y propinas tarjeta con razón de sumas y ALLSELECTED donde corresponde. | T-070, T-047 | `powerbi/measures/ratios.dax` y medidas en el modelo | Distancia cero excluida solo del cociente correspondiente; filtros seleccionados definen participaciones; no atribuir propinas en efectivo. |
| T-073 | OB-005, OB-007 | BI-003, BI-011, IA-012 | Crear medidas de alertas y consulta de explicación única por alerta. | T-070, T-061, T-066 | `powerbi/measures/alerts.dax`, consultas de FactAlert | Conteo SQL coincide pese a varios intentos IA; controles de filtros solo incluyen dimensiones compatibles con alertas. |
| T-074 | OB-005 | BI-012, BI-014 | Construir dashboard estratégico: KPIs, tendencia, hora, rankings de zonas/origen-destino, pagos y propinas. | T-071, T-072 | Página estratégica HTML y medidas/modelo conservados | Visuales responden a fecha y ambas zonas; unidades, snapshot, fecha de publicación y límites visibles; no se exige mapa. |
| T-075 | OB-005, OB-007 | BI-013 a BI-014, AN-014 | Construir dashboard operativo: matriz día/hora, zonas, calidad y alertas con estados de evaluación/explicación. | T-071, T-073 | Página operativa HTML, consultas de calidad por regla | Calidad no aparenta responder a filtros incompatibles; normales/no evaluables y fallos IA distinguibles; detalle de evidencia consultable. |
| T-076 | OB-004, OB-005 | PR-007, PR-015 a PR-016, BI-001 a BI-014 | Conciliar medidas DAX y visualización HTML con API/SQL sobre fixtures y filtros de fecha, origen y destino; exportar resultados. | T-051, T-074, T-075, T-047 | `docs/powerbi-validation.md`, exportaciones/capturas sanitizadas | Conteos exactos y tolerancias PR-016 cumplidas; sumas, denominadores y relaciones comprobados, no solo capturas de tarjetas. |

### Fase K. Integración, resiliencia, operación y aceptación

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-077 | OB-002, OB-003, OB-008 | PR-001 a PR-004, PR-006, DW-001 a DW-018 | Integrar suites de contratos y base de datos sobre SQL Server real y completar validaciones de FKs, unicidad y conciliación. | T-052, T-059, T-060, T-061, T-067 | `tests/integration/test_warehouse.py`, `tests/integration/api/`, fixtures SQL | Suites corren desde una DB vacía en SQL Server; cubren 5 %/>5 % y todos los endpoints; no certifican SQL usando SQLite. |
| T-078 | OB-001, OB-006, OB-008 | PR-002, PR-005, PR-009, RNF-003, ARQ-006 a ARQ-007 | Probar recargas concurrentes, caída del worker después de Bronze/durante Gold y reanálisis repetido. | T-048, T-060, T-077 | `tests/integration/test_recovery.py`, `tests/integration/test_idempotency.py` | Lease recuperado, máximo de intentos respetado, mismos conteos y alertas y snapshot anterior disponible ante fallo. |
| T-079 | OB-008 | PR-012, SEG-001 a SEG-010, RNF-001 | Ejecutar suite de seguridad: roles, rutas, redirects, SQL, límites, red, contexto IA y sanitización de evidencias. | T-031, T-052, T-067, T-065, T-014, T-024 | `tests/integration/security/`, `docs/security-validation.md` | Ataques de prueba rechazados y límites aplicados; ningún token/secret en Git, imagen, logs o reportes. |
| T-080 | OB-008 | RNF-006, PR-014, SDD-005 | Completar GitHub Actions con lint, contratos, unitarias, integración SQL, migraciones, build y secretos; publicar artefactos sanitizados. | T-006, T-077, T-078, T-079 | `.github/workflows/ci.yml`, scripts de CI | Pipeline completo verde en GitHub con proveedor simulado y datos sintéticos; IA real y Power BI manual no se declaran cubiertos por CI. |
| T-081 | OB-008 | RNF-002, SEG-009 | Escribir guía de arranque, migraciones, secretos, backup/restauración, fallos y reintentos; verificar restauración sobre base de prueba. | T-022, T-045, T-067 | `README.md`, `docs/runbook.md`, procedimiento/script de backup | Otra ejecución sigue pasos y restaura sin perder trazabilidad; no hay reset destructivo en arranque; originales preservados. |
| T-082 | OB-001 a OB-006, OB-008 | PR-013, RNF-004 a RNF-005, RNF-008, DEC-004 | Ejecutar ingesta/publicación y análisis del mes completo, midiendo etapas, memoria y recursos del equipo; probar también adquisición oficial controlada. | T-031, T-048 a T-051, T-059 a T-061, T-077, T-078 | `docs/benchmark.md`, reporte mensual de conciliación, manifiestos | Mes completo termina sin agotar recursos; conteos e integridad verificables; muestras no sustituyen esta ejecución; registrar hash y comparación local/oficial. |
| T-083 | OB-001 a OB-008 | PR-013, CA-001 a CA-010 | Ejecutar recorrido integral desde entorno documentado: datos, API, análisis, IA existente y actualización HTML (ADR-0013) y reinicio de Compose con persistencia. | T-068, T-076, T-078 a T-082 | `docs/end-to-end-validation.md`, evidencia del mes y de refresh | IDs consistentes entre API/SQL/Power BI; dos dashboards actualizados; alertas conservadas y servicios recuperados. Si no hay anomalías reales, usar casos controlados separados para demostrar IA. |
| T-084 | OB-005, OB-008 | RF-011, BI-015, CA-005 | Preparar demostración de las ocho preguntas y registrar para cada una visual, filtro, respuesta y limitación. | T-083 | `docs/demo.md`, sección de preguntas de `docs/validation.md` | Ocho preguntas cubiertas sin inferir rentabilidad, demanda no atendida, causalidad o estacionalidad anual. |
| T-085 | OB-008 | SDD-001 a SDD-005, CA-001 a CA-011 | Auditar trazabilidad completa, decisiones pendientes, resultados y criterios de aceptación; emitir acta de cierre o lista concreta de pendientes. | T-001, T-084 | `docs/validation.md`, `docs/acceptance.md`, `docs/task-status.csv` | Todos los requisitos tienen tarea, artefacto y evidencia válida; CI verde y validaciones manuales aprobadas. Solo declarar MVP completo con los once CA satisfechos. |

## 5. Dependencias e hitos verificables

Las dependencias de las tablas son las obligatorias. Una expresión como `T-036 a T-039` incluye las cuatro tareas. Cumplir una fase no sustituye las dependencias particulares; un bloqueo de proveedor no impide continuar tareas de datos o BI que no dependan de él.

| Hito | Entrega demostrable | Tareas que lo habilitan | Criterio de paso |
| --- | --- | --- | --- |
| H-01 | Base contractual y entorno identificados | T-001 a T-010 | Perfil real, contratos, catálogos y CI inicial disponibles; decisiones de compatibilidad registradas. |
| H-02 | Infraestructura y servicio de control | T-011 a T-029 | SQL persistente, migraciones, permisos, API base y cola/worker verificables. |
| H-03 | Mes procesable hasta Gold | T-030 a T-047 | Pipeline por bloques, calidad conciliada, esquema estrella y publicación segura demostrados con fixtures. |
| H-04 | API de datos verificable | T-048 a T-052 | Ingesta asíncrona, consultas de estado/calidad, publicación e indicadores accesibles según contrato. |
| H-05 | Anomalías y alertas reproducibles | T-053 a T-061 | Tres reglas verificadas, no evaluables explícitos y alertas idempotentes consultables. |
| H-06 | Interpretación IA validada | T-062 a T-068 | Fallos simulados cubiertos e integración real revisada con cinco casos. |
| H-07 | Dashboards consistentes | T-069 a T-076 | Dos dashboards y conciliaciones DAX/API/SQL con el mismo snapshot. |
| H-08 | MVP aceptable para entrega académica | T-077 a T-085 | Mes completo, benchmark, resiliencia, seguridad, CI, demostración y once criterios CA satisfechos. |

No se asignan fechas sin conocer la disponibilidad y el plazo académico. El avance se medirá por tareas verificadas y criterios de aceptación, no por porcentaje de archivos creados.

## 6. Cierre de decisiones pendientes de la especificación

| Decisión | Tareas responsables | Evidencia de cierre |
| --- | --- | --- |
| DEC-001 — Esquema y perfil real | T-007, T-008 | Reporte del archivo, hash, esquema contrastado y cambios de contrato si corresponden. |
| DEC-002 — Versiones y compatibilidad | T-003, T-004, T-011 a T-014, T-022 | Lockfile, digest, motor y ODBC operativos, migraciones y Compose reproducibles. |
| DEC-003 — Proveedor y modelo IA | T-064, T-065, T-068 | model_config_id, límites/costos documentados y ejecución real validada. |
| DEC-004 — Recursos y rendimiento | T-004, T-082 | Recursos iniciales y benchmark del mes completo; cualquier objetivo adicional respaldado por medición. |
| DEC-005 — Catálogos históricos | T-010, T-019, T-038 | Catálogos versionados y correspondencia comprobada con códigos de 2024. |
| DEC-006 — Power BI | T-069, T-070, T-076 | Entorno, permisos, archivo entregable y conciliación de actualización documentados. |

## 7. Matriz de aceptación de la entrega

Esta matriz define dónde obtener la evidencia de los criterios de `spec.md`. No reemplaza la matriz detallada por requisito de `docs/validation.md`.

| Criterio | Objetivos | Tareas principales | Prueba exigida | Evidencia esperada |
| --- | --- | --- | --- | --- |
| CA-001 | OB-001, OB-002 | T-007 a T-009, T-030 a T-033, T-082 | PR-001, PR-013 | EV-T-008, EV-T-009, EV-T-032, EV-T-082: manifiestos, esquema y adquisición. |
| CA-002 | OB-001, OB-002 | T-033 a T-044, T-077, T-082 | PR-003 a PR-004 | EV-T-040, EV-T-041, EV-T-077, EV-T-082: conteos y causas por lote. |
| CA-003 | OB-001, OB-006 | T-028 a T-029, T-045, T-059, T-078 | PR-002, PR-005, PR-009 | EV-T-078: antes/después de concurrencia, interrupción y reanálisis. |
| CA-004 | OB-003 | T-018 a T-020, T-042 a T-046, T-077 | PR-004 | EV-T-077: grano, FKs, unicidad y publicación activa. |
| CA-005 | OB-004, OB-005 | T-047, T-069 a T-076, T-084 | PR-007, PR-013, PR-015 a PR-016 | EV-T-076, EV-T-083, EV-T-084: conciliación y recorrido de ocho preguntas. |
| CA-006 | OB-001, OB-004, OB-006, OB-007 | T-025 a T-027, T-048 a T-052, T-060 a T-061, T-067, T-077 | PR-006, PR-012 | EV-T-052, EV-T-067, EV-T-077, EV-T-079: contratos API finales y errores. |
| CA-007 | OB-006 | T-053 a T-060, T-078 | PR-008 a PR-009 | EV-T-056 a EV-T-059, EV-T-078: casos normales, anómalos y no evaluables. |
| CA-008 | OB-007 | T-059, T-062 a T-068 | PR-010 a PR-011 | EV-T-066, EV-T-068: fallos/budget, alerta intacta y revisión de proveedor real. |
| CA-009 | OB-008 | T-003 a T-004, T-011 a T-024, T-081 a T-083 | PR-013 | EV-T-081 a EV-T-083: reproducción, restore, reinicio y benchmark completo. |
| CA-010 | OB-008 | T-002, T-014, T-023 a T-027, T-030 a T-031, T-079 a T-080 | PR-012, PR-014 | EV-T-079, EV-T-080: permisos, red, rutas, límites y secretos. |
| CA-011 | OB-008 | T-001, T-006, T-077 a T-080, T-085 | PR-001 a PR-016 | EV-T-085: matriz sin huecos, enlace al pipeline verde y evidencias manuales vigentes. |

## 8. Procedimiento de trabajo por tarea

Los perfiles de desarrollo definidos en [`.github/agents/README.md`](.github/agents/README.md) apoyan la asignación manual por especialidad. Cada perfil aplicará este procedimiento dentro de la tarea autorizada. Su configuración aporta a OB-008, SDD-001 a SDD-005 y ARQ-009 como avance documental relacionado con T-001/T-002; no ejecuta tareas, no cambia dependencias ni acredita el cierre de T-085. Validación de los perfiles en `docs/evidence/agent-profiles/`.

1. Leer los requisitos citados y comprobar que las dependencias tienen evidencia válida. Actualizar la tarea a `en_curso`.
2. Implementar únicamente la salida definida, manteniendo archivo original, contratos y versiones. Incluir el ID de tarea y requisitos en el commit o descripción del cambio.
3. Ejecutar la verificación de su fila y las pruebas PR relacionadas con el comportamiento modificado. Las pruebas de integración SQL deberán usar SQL Server real.
4. Guardar EV-T-NNN con resultados obtenidos; actualizar `docs/validation.md` y `docs/task-status.csv`. Si falla, corregir y repetir las comprobaciones afectadas.
5. Cerrar la tarea solo cuando su salida y evidencia estén completas. Si cambia un artefacto que invalidaba una evidencia previa, volver a verificar las tareas afectadas y registrar la nueva versión.

Ejemplo de vínculo en un cambio de implementación:

```text
Tarea: T-056
Objetivo: OB-006 (intent.md, objetivo específico 6)
Requisitos: RF-006, AN-005, AN-006, AN-007, AN-008
Código: src/monitoring/anomalies/demand.py
Prueba: PR-008 / tests/unit/test_demand.py
Evidencia: docs/evidence/T-056/evidence.md
Criterio de aceptación: CA-007
```

## 9. Condición de cierre del plan

La creación de este documento completa la **planificación SDD inicial**, no la implementación del producto. Para cerrar el plan de ejecución deberán cumplirse T-001 a T-085, resolverse DEC-001 a DEC-006 y satisfacerse CA-001 a CA-011 con evidencia vigente.

Una simulación de IA no cerrará su integración real; un fixture no sustituirá la ejecución del mes completo; un pipeline verde no acreditará por sí solo las validaciones manuales de Power BI. Las limitaciones previstas en `intent.md`, como el análisis retrospectivo de un solo mes, seguirán visibles en la entrega final.

### Ampliación T-086 — soporte multimes

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-086 | OB-001, OB-002, OB-003, OB-004, OB-005, OB-006, OB-008 | RF-001 a RF-003, DAT-001 a DAT-006, DQ-003, API-002, API-009, API-013, API-014, BI-001, BI-014 | Parametrizar el período en adquisición/manifiesto/calidad/publicación y selección BI; conservar enero. | T-085 | src/ingestion/periods.py, módulos de pipeline/API/BI y migración aditiva | Meses arbitrarios, bisiesto/cambio de año, idempotencia y conflicto de hash/mes probados en SQL; febrero real conciliado y enero preservado; selector funcional sin nuevas llamadas IA. |

**Cierre T-086 (contrato 5.2.0):** período mensual parametrizado, 350 unitarias, 39 controles SQL multimes, 19 migraciones y siete controles en Edge. Febrero real: 3.007.526 recibidos = 3.006.696 aceptados + 830 rechazados; enero preservado. Ver [evidencia](docs/evidence/T-086/evidence.md) y `docs/evidence/T-086/validation.json`. No se realizaron nuevas llamadas IA.

### Añadido T-087 — asistente Azure en el HTML (2026-12-08)

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-087 | OB-004, OB-007, OB-008 | CHAT-001 a CHAT-005, RNF-001, RNF-006, RNF-007, SEG-001 | Integrar preguntas sobre datos filtrados con selección Azure de evidencia, respuesta verificable, cola persistente, presupuesto e idempotencia; activación independiente de explicaciones. | T-086 | src/ai_agent/chat.py, API/worker/HTML, V020, ADR-0015 | Unitarias de grounding, autenticación y errores; SQL Server real para presupuesto/idempotencia/lease y persistencia; navegador real. Llamada Azure real separada de pruebas sin gasto. |

**Cierre T-087:** integrada y habilitada en Docker local. 374 unitarias, 26 controles en SQL Server real, 11 controles en Edge y 20 migraciones. Una única consulta Azure autorizada seleccionó el hecho correcto de enero (2.963.720 viajes aceptados), con 1.283 tokens de entrada y 18 de salida; reenvío idempotente sin nueva llamada. Snapshots de enero/febrero conservados. EV-T-087: [evidencia](docs/evidence/T-087/evidence.md). Se corrigió la ruta del registro de modelos en el worker instalado; el fallo previo ocurrió antes de contactar al proveedor. Una respuesta real no acredita calidad estadística para todas las preguntas. No se efectuaron llamadas adicionales.

### Ampliación documental T-088 — entrega según consigna Cenfotec (2026-12-08)

| Tarea | Objetivo | Requisitos | Descripción y resultado esperado | Dependencia | Código o artefacto previsto | Verificación de salida |
| --- | --- | --- | --- | --- | --- | --- |
| T-088 | OB-005, OB-008 | RF-011, RNF-002, SDD-002, SDD-003, SDD-005, CA-005, CA-009, CA-011 | Revisar consigna del profesor; integrar cinco fases, resultados POC, SDD/TDD/MLOps, arquitectura, gobierno y soporte propuesto a tres años. Crear fuente Markdown para NotebookLM, documento técnico y manual/runbook actualizados. | T-087 | docs/entregables/*.md, documentos Word/PDF y EV-T-088 | Cobertura de E4/E7 y guía E6, contraste requisito/evidencia/brecha, cifras conciliadas, enlaces/formatos válidos, ausencia de secretos y distinción entre implementado, propuesto y pendiente. |

**Cierre T-088:** se revisó la consigna Word del profesor y se integraron cinco fases, resultados POC, SDD/TDD/MLOps/LLMOps, arquitectura, comparativa ponderada, cronograma, RACI, TCO, gobierno y soporte a tres años. Fuente NotebookLM autocontenida, técnico E4 PDF (28 páginas) con anexo E7 y manual separado PDF (8 páginas), más Word/Markdown editables y diagrama. Validación documental de 22 controles; cifras, formatos, anexo, fuentes y ausencia de secretos. Se declaran brechas de tercera fuente, refresco desatendido y UAT; no se simula su implementación. Evidencia en `docs/evidence/T-088/validation.json`. Sin nuevas llamadas Azure ni despliegues funcionales.
