# TRANSIT BI — Manual de usuario y runbook de soporte

**Entregable E7, anexo del documento técnico E4.** Corte: 8 de diciembre de 2026. Contrato 5.3.0. T-088 / OB-005 y OB-008. Esta guía describe el entorno local implementado y separa los procedimientos actuales de los objetivos de soporte futuros. No contiene contraseñas ni claves.

# Parte A — Guía breve para usuarios finales

## A.1 Qué permite hacer

Transit BI permite explorar viajes históricos Yellow Taxi de Nueva York, consultar indicadores, revisar calidad y alertas, y preguntar a un asistente Azure sobre hechos del mes seleccionado. Existen dos vistas: **Estratégico** y **Operativo**. Enero y febrero de 2024 están publicados; cada uno mantiene su snapshot.

Los datos representan viajes reportados, no personas, demanda no atendida, ocupación de flota ni rentabilidad. Las alertas son señales retrospectivas para revisión humana; no confirman fraude o causas.

## A.2 Entrar a la aplicación

1. Abre **http://127.0.0.1:8000/** en el equipo donde se ejecuta Docker. En otro dispositivo, 127.0.0.1 apuntaría a ese otro dispositivo y no al servidor.
2. Si acabas de actualizar la solución, recarga con **Ctrl+F5**.
3. Pulsa **Conectar** y utiliza el token reader entregado por el responsable. En el equipo de desarrollo corresponde a `API_READER_TOKEN` de `.env`; no es la contraseña SQL ni la clave Azure.
4. El campo se vacía y el token queda únicamente en memoria del navegador. No lo proyectes, lo pegues en NotebookLM ni lo adjuntes a una incidencia.
5. Comprueba el estado **Warehouse conectado** y los datos de la selección. Al cerrar/recargar la sesión puede ser necesario conectar de nuevo.

Si no abre la página, no reinstales ni borres datos: aplica A.8 o contacta soporte con hora y mensaje del error.

## A.3 Elegir el alcance correcto

Selecciona **mes publicado**, fecha **Desde**, fecha **Hasta (exclusivo)** y, si corresponde, zona de origen/destino. Pulsa **Aplicar filtros**. Ejemplo: Desde 2024-01-15 y Hasta 2024-01-16 incluye solo el 15 de enero. Para todo enero: 2024-01-01 a 2024-02-01.

Las cifras y el chat usan los filtros del último resultado cargado. Cambiar un campo sin aplicar aún no modifica ese resultado. Un mes nuevo aparece después de publicar y recargar para descubrir publicaciones; copiar un archivo por sí solo no lo carga. No se mezclan automáticamente meses ni se comparan en el chat.

## A.4 Vista Estratégico

Revisa primero las tarjetas de viajes, importes, distancia y duración; después tendencia diaria, distribución horaria, zonas principales, rutas, pagos y propinas. Los rankings describen la selección actual. Los importes están en USD; distancia en millas; duración en minutos.

Preguntas sugeridas: «¿Qué día concentra más viajes?», «¿Qué orígenes predominan?» y «¿Cómo cambian volumen e importe al seleccionar una zona?». El promedio de importe usa viajes con total elegible; no todos los recibidos. La tasa de propina corresponde a tarjeta y no describe pagos en efectivo.

## A.5 Vista Operativo

La matriz día × hora muestra concentraciones. **Salud del archivo** concilia recibidos, aceptados, rechazados y observados; la calidad por archivo no responde a todos los filtros de los gráficos. Una fila puede tener varias causas de calidad, por lo que sumar causas puede superar la cantidad de filas afectadas.

Filtra alertas por regla, severidad o estado de explicación. Abre una fila para ver valor observado, referencia, regla, severidad, hipótesis y comprobaciones. **IA** identifica una explicación persistida del proveedor; **plantilla** identifica un texto determinista. Leer explicaciones guardadas no hace una nueva llamada Azure.

Las alertas responden a fecha y origen, **no** a destino/pago. Si un mes no tiene análisis completado, el mensaje no significa «sin anomalías». En la evidencia actual, febrero fue cargado sin solicitar su análisis real.

## A.6 Asistente IA

Pulsa **Asistente IA ↓**, escribe una pregunta breve y pulsa **Preguntar a Azure**. Cobertura: indicadores existentes, día/hora de mayor o menor volumen, cinco zonas principales, tres rutas principales, pagos, conciliación del archivo y conteo/estado de alertas. Ejemplos:

- «¿Cuántos viajes aceptados hubo?»
- «¿Qué día tuvo mayor actividad?»
- «¿Cuáles son las zonas principales de origen?»
- «¿Qué calidad tiene el archivo?»
- «¿Hay un análisis de anomalías completado?»

La respuesta muestra mes, fechas, zonas y snapshot, junto a fuentes desplegables. Conserva ese alcance aunque cambies los filtros después. Cada pregunta es independiente; no hay memoria de conversación enviada al modelo. Para otra fecha/zona, cambia y aplica filtros antes de preguntar. La IA selecciona evidencia y el servidor presenta sus valores originales; no ejecuta SQL generado ni modifica los datos.

Cada pregunta nueva puede consumir Azure. Límite compartido: **20 preguntas nuevas por día UTC**, incluyendo reservas fallidas. El HTML reutiliza el trabajo de la última pregunta idéntica con los mismos filtros en esa sesión. **Limpiar conversación** borra lo visible en la página, no los registros persistidos en SQL ni el presupuesto consumido. No incluyas información personal, tokens o claves.

Si la pregunta excede la cobertura, recibirás un límite en lugar de un valor inventado. Ante cuota/fallo/interrupción, los dashboards continúan disponibles. Una respuesta guardada como «no disponible» no se transforma en éxito del proveedor porque el trabajo haya terminado. No insistas con preguntas nuevas para superar un bloqueo; cada una puede reservar presupuesto.

## A.7 Exportar y compartir

El botón de exportación descarga agregados diarios de la selección en CSV con snapshot; no exporta los viajes originales. Verifica filtros y unidades antes de compartir. Conserva el identificador de publicación y fecha de extracción. No adjuntes `.env`, tokens ni backups. La POC no está publicada como servicio de Internet; un enlace localhost no es accesible al profesor desde otra máquina. Para E5 pueden entregarse las capturas verificadas.

## A.8 Problemas frecuentes para el usuario

| Síntoma | Qué hacer | Cuándo escalar |
| --- | --- | --- |
| Página no abre | Confirmar que estás en el equipo servidor y usar la URL correcta | Si persiste, indicar hora y URL sin token |
| Token inválido / 401 | Conectar de nuevo con token reader vigente | Pedir al custodio revisar credencial; no enviarla por chat |
| No hay datos | Revisar mes, rango exclusivo y zonas; volver a aplicar | Si todo el mes publicado está vacío |
| Número distinto de otra captura | Comparar filtros, snapshot, unidad y población elegible | Si coinciden todos y persiste diferencia |
| No hay alertas | Leer estado de análisis y filtros compatibles | Si un análisis completado conocido no se muestra |
| Chat no disponible | Seguir usando gráficos y registrar código | Soporte revisa configuración/cuota; no cambiar claves |
| Límite diario | Esperar al siguiente día UTC o usar dashboards | No intentar evadirlo |

Al reportar: fecha/hora y zona horaria, pantalla/pasos, período, filtros, snapshot/job si se muestra, mensaje/código y captura sin secretos. No adjuntar registros individuales de viajes salvo procedimiento autorizado.

# Parte B — Runbook operativo para soporte

## B.1 Alcance y responsabilidades

N1 clasifica y comprueba uso/conectividad; N2 atiende contenedores, SQL, cargas y recuperación; N3 corrige código, contratos y configuración del proveedor. Estos son roles propuestos para soporte; una alerta analítica N1 no equivale automáticamente a una incidencia del servicio. Asignar nombres y canal de atención antes de una operación institucional.

Identidades: API y worker tienen usuarios SQL separados; Power BI consume lectura; migrador cambia esquema. Solo tareas administrativas de bootstrap/backup requieren una identidad DBA autorizada. Nunca conectar API/worker/Power BI como `sa` ni resolver un permiso concediendo db_owner a la aplicación.

## B.2 Lista de revisión al abrir la jornada o una incidencia

Desde la raíz del repositorio, en PowerShell:

```powershell
docker compose --profile application ps -a
Invoke-RestMethod http://127.0.0.1:8000/health/live
Invoke-RestMethod http://127.0.0.1:8000/health/ready
docker compose logs --tail 50 api worker
```

Esperado: SQL saludable, API/worker en ejecución, migrador terminado correctamente; live indica alive y ready indica ready. Ready valida acceso SQL y **20 migraciones**, no disponibilidad de Azure. Revisar el último job/run si hay incidencia y conciliar publicación. Los logs se inspeccionan localmente; no compartir salidas sin revisar.

No imprimir `.env` ni `docker compose config` completo: podría mostrar credenciales. Para validar Compose, usar `docker compose --profile application config --quiet`.

## B.3 Arranque y actualización segura

En un equipo ya configurado, conservar imágenes, credenciales, datos y volúmenes:

```powershell
docker compose --profile application up -d sqlserver
docker compose --profile application up -d api worker
```

Si el migrador falla, diagnosticar antes de repetir. Para una versión nueva, N2/N3 debe verificar commit/artefactos, respaldo, permisos y plan de reversión; renderizar migraciones canónicas, construir la imagen Flyway y la aplicación, aplicar `migrate`, ejecutar `validate`, fijar imágenes y arrancar API/worker. Pasos detallados de instalación inicial: `docs/runbook.md` y `docs/operations.md`; sus apartados históricos deben contrastarse con el contrato actual, no asumir sus cuentas antiguas de migraciones.

```powershell
.\.venv\Scripts\python.exe infra/docker/migrate.py render
docker build -f infra/docker/Flyway.Dockerfile -t transit-bi-migrate:13.13.0 .cache/flyway
.\.venv\Scripts\python.exe infra/docker/migrate.py migrate
.\.venv\Scripts\python.exe infra/docker/migrate.py validate
```

Verificar que `.env` apunta a la imagen construida antes de usarla. El bootstrap de credenciales se realiza explícitamente por el custodio; no recrearlas durante una incidencia. No usar `down -v`, Flyway clean/repair, borrado de raw/Bronze/Silver ni restauración sobre TransitBI para «probar». Revertir una imagen no revierte automáticamente el esquema; comprobar compatibilidad y migrar hacia adelante si procede.

## B.4 Incorporar un mes y comprobarlo

1. Conservar el Parquet original compatible en `data/raw/` sin sobrescribir archivos; o elegir adquisición oficial permitida. No usar URLs arbitrarias.
2. En la documentación local `http://127.0.0.1:8000/docs`, autenticar con el token operator sin proyectarlo.
3. Enviar POST `/api/v1/ingestions` con `Idempotency-Key` nueva para una operación nueva y un cuerpo como el siguiente, sustituyendo YYYY-MM por un mes válido:

```json
{"service":"yellow","period":"YYYY-MM","source_mode":"local","local_filename":"yellow_tripdata_YYYY-MM.parquet"}
```

Para modo oficial, usar `source_mode=official` y omitir local_filename. La aplicación construye la URL autorizada. Consultar GET `/api/v1/jobs/{job_id}`; después la ejecución/calidad y GET `/api/v1/publications?period=YYYY-MM`. Esperado: `succeeded`, conteos conciliados y snapshot del mes. Recargar HTML y verificar una cifra contra control.

La carga no implica detección ni explicaciones. Para análisis, enviar POST `/api/v1/analyses` con el snapshot y `ruleset_version=anomaly-v1`; es otra operación trazable. No iniciar explicaciones nuevas o pruebas pagadas como efecto de validar una carga.

## B.5 Reintentos, cola y mensajes

| Estado / código | Diagnóstico | Acción segura |
| --- | --- | --- |
| queued / running | Worker o trabajo en curso | Consultar job y heartbeat; no crear otra clave de inmediato |
| retry_wait | Recuperación automática acotada | Esperar y observar; lease 120 s, heartbeat 30 s, hasta tres reclamaciones |
| quality_gate_failed | Contrato/calidad impide publicación | Revisar causas y fuente; no relajar reglas ni borrar filas para forzar éxito |
| source_period_conflict | Archivo/período incompatible | Corregir solicitud a partir de evidencia; conservar publicación anterior |
| 409 idempotency_conflict | Misma clave con cuerpo distinto | Reutilizar cuerpo original o definir operación nueva consciente |
| 422 | Entrada, fecha o zona inválida | Corregir la solicitud, sin modificar SQL |
| 503 / ready no disponible | SQL, migraciones o configuración | Verificar servicio, permisos y versión; escalar N2 |
| Fallo de explicación | Alerta existe, IA no la explica | Conservar evidencia; usar plantilla y diagnosticar proveedor |

No manipular estados de cola manualmente sin intervención N3 y guardas documentadas. Las herramientas de prueba que reanudan un caso sintético no son procedimientos generales para producción.

## B.6 Operar Azure y limitar gasto

`AI_ENABLED` controla explicaciones de alertas; `AI_CHAT_ENABLED` controla chat en API/worker. El estado actual mantiene explicaciones masivas deshabilitadas y chat habilitado. Solo worker recibe `AI_ENDPOINT`, `AI_API_KEY`, `AI_MODEL_CONFIG_ID` y `AI_MODELS_PATH=/app/infra/docker/config/models.json`. No agregar esas claves a JS ni a API.

Para contener nuevas preguntas, el custodio cambia `AI_CHAT_ENABLED=false` en `.env` y recrea API/worker. Se conservan datos y respuestas existentes. No es necesario apagar SQL ni borrar mensajes.

```powershell
docker compose --profile application up -d api worker
```

Si `chat_disabled`, revisar ambas instancias; si `chat_not_configured`, revisar presencia/ruta del registro y variables sin imprimir valores; si autenticación, intervenir con el custodio; si cuota/timeout, registrar hora y estado sin cambiar datos. `chat_attempt_interrupted` indica que hubo reserva previa y no se repitió la llamada para evitar doble gasto. `chat_daily_budget` devuelve 429: 20 reservas globales/día UTC, no un límite monetario exacto.

El reenvío idempotente puede devolver un trabajo ya terminado con respuesta no disponible. Para una nueva llamada se requiere una operación nueva y control del gasto; no modificar claves de prueba para conseguir intentos silenciosos. La prueba real de T-087 está cerrada: no reejecutar otras pruebas facturables sin autorización.

## B.7 Backup, recuperación y plan de crisis

**Procedimiento existente acreditado:** backup SQL COPY_ONLY con CHECKSUM, restauración en nombre/base nueva sin REPLACE, cotejo de conteos/snapshots y DBCC CHECKDB, sobre datos sintéticos. `tests/integration/test_restore.py` depende de fixtures y puede registrar evidencia: no es un botón genérico para respaldar la base real de producción.

**Procedimiento de soporte propuesto:** DBA autorizado toma backup con checksum hacia destino protegido; copia fuera del host con cifrado; conserva manifiestos/hash de originales; registra fecha, versión, responsable y resultado. Verificar integridad y restaurar periódicamente en base alternativa. Comparar registros, publicaciones, métricas y permisos antes de cambiar el destino de la aplicación. Nunca usar REPLACE sobre TransitBI durante una prueba.

Objetivos propuestos, no medidos: RPO 24 h, RTO 8 h hábiles; retención siete diarios, cuatro semanales y doce mensuales; estrategia 3-2-1. El volumen persistente protege frente a recrear un contenedor, pero no frente a perder el disco/equipo.

Ante crisis: clasificar P1/P2; preservar diagnóstico; contener el componente; comunicar a responsables; determinar último snapshot válido; restaurar en destino alternativo; conciliar; validar consultas con usuario; autorizar retorno; documentar causa raíz. Ante sospecha de secreto comprometido, solicitar revocación/rotación al custodio y revisar uso. La clave no rotada sigue siendo un riesgo previamente aceptado, no una medida de seguridad completada.

## B.8 Modelo de atención y mantenimiento propuesto

Ventana: lunes–viernes, 08:00–17:00 Costa Rica, sin feriados. P1 respuesta 30 minutos hábiles/contención objetivo 4 h; P2 respuesta 2 h/solución objetivo un día; P3 respuesta 4 h/solución objetivo dos días; P4 respuesta un día/priorización mensual. Son metas para asignar y financiar, no compromisos vigentes ni datos medidos.

Por cada carga: conciliación, hash, esquema y publicación. Cada mes: accesos, gasto, dependencias, almacenamiento y backlog. Cada trimestre: restauración y simulacro. Cada semestre: revisar métricas/glosario y comprensión de alertas. Cada año: evaluar usos, costos y reportes a retirar. No cambiar una fórmula sin dueño, versión y prueba de control.

## B.9 Cierre de incidencia y evidencia

Registrar identificador de ticket/job, horario, alcance, síntoma, hipótesis, comprobaciones, causa confirmada si existe, acción, versión/imagen/migración, resultado y validación del usuario. Adjuntar solo evidencia sin secretos. Una incidencia no está cerrada solo porque el contenedor corre: deben recuperarse consulta, integridad y resultado esperado.

La guía técnica completa contiene las cinco fases, RACI, TCO, riesgos y hoja de ruta de tres años. Evidencias operativas: `docs/evidence/T-087/runtime.json`, `live.json`, `integration.json`; evidencias históricas de calidad/recuperación conservan su fecha y versión. Esta guía no sustituye una capacitación práctica ni autoriza cambios fuera del alcance del MVP.
