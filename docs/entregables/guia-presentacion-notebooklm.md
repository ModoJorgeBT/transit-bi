# TRANSIT BI — Fuente para una presentación ejecutiva en NotebookLM

**Corte:** 8 de diciembre de 2026. **Curso:** Técnicas Avanzadas de Visualización de Datos, Cenfotec. **Contrato:** 5.3.0. **Uso:** este archivo contiene el documento técnico de cinco fases y el manual/runbook completos; puede importarse como una sola fuente sin depender de que NotebookLM abra los archivos locales del repositorio.

## Propósito de la presentación

Preparar un pitch de **15 minutos**, con demostración incluida, y **5 minutos adicionales de preguntas**, según la consigna del profesor. Audiencia: comité directivo y evaluador académico. Idea central: convertir millones de registros históricos en decisiones con cifras trazables, visualización y revisión humana apoyada por IA.

La organización del caso es un laboratorio académico basado en datos abiertos, no una implantación oficial en NYC TLC. La POC funciona localmente. Los planes de tres años, presupuesto y SLA son propuestas. Las secciones posteriores constituyen la fuente factual; el guion siguiente es una propuesta editorial, no evidencia de que ya se impartió la presentación.

## Reglas editoriales para mantener fidelidad

- Mostrar SDD y TDD como prácticas complementarias; explicar los límites de evidencia sobre el orden test-first de todo el repositorio.
- Explicar MLOps/LLMOps como versionado, evaluación, despliegue y monitoreo del detector/IA; no afirmar entrenamiento propio ni predicción productiva.
- Identificar las dos vistas HTML como entrega visual principal. El modelo/M/DAX de Power BI se conserva; no hay reporte PBIP visual terminado.
- Diferenciar datos reales, pruebas sintéticas y propuestas. Los 374 tests no significan 374 pruebas sobre todo el mes real.
- No afirmar tres fuentes independientes, actualización diaria automática, SSO/RLS, UAT externa ni SLA cumplido: son brechas o evolución.
- Mantener 2.963.720 aceptados en enero y 3.006.696 en febrero. El total combinado es documental, no una función intermensual de la aplicación.
- No llamar utilidad a los importes ni fraude a las anomalías. No_evaluable no significa normal.
- No incluir `.env`, tokens, claves, viajes individuales ni capturas con secretos.
- Las diapositivas pueden citar secciones de esta fuente. No presentar enlaces localhost como un sitio público accesible al comité.

## Guion de 12 diapositivas — 15 minutos

| Diapositiva | Mensaje y visual sugerido | Tiempo |
| --- | --- | --- |
| 1. Problema y propósito | Registros dispersos y denominadores inconsistentes; promesa de evidencia trazable | 1:00 |
| 2. Usuarios y decisiones | Dirección, analista y operaciones; tres preguntas concretas | 1:00 |
| 3. Fuentes y calidad | Parquet + zonas CSV; conservar originales; brecha de tercera fuente | 1:15 |
| 4. Arquitectura y Docker | Flujo completo; cuatro servicios y separación API/worker | 1:30 |
| 5. SQL y capa semántica | Estrella, hechos/dimensiones, snapshots y KPI elegible | 1:00 |
| 6. Cómo se construyó | Cadena SDD y ciclo TDD; pruebas antes de declarar una capacidad | 1:00 |
| 7. Detector, MLOps y Azure | Reglas deterministas; explicaciones/chat con evidencia; sin entrenamiento propio | 1:00 |
| 8. Demostración de dos dashboards y chat | Elegir mes, aplicar filtros, abrir alerta guardada y mostrar respuesta chat validada | 3:00 |
| 9. Resultados POC | Conciliación de enero/febrero; normales/anómalas/no evaluables de enero | 1:00 |
| 10. Pruebas y límites de desempeño | Unitarias, SQL, Edge, DAX, recuperación; 1,308 s es medición puntual | 0:45 |
| 11. Operación a tres años | N1–N3, gobierno, RACI y TCO supuesto de USD 16.100 | 1:00 |
| 12. Lecciones y próximos pasos | Tercera fuente, refresco desatendido y UAT; transición responsable a producción | 0:30 |

Total: 15:00. Reservar 5:00 posteriores para preguntas. Priorizar un mensaje por diapositiva y dos o tres cifras centrales; las tablas técnicas extensas son respaldo, no deben proyectarse completas.

## Demostración segura sugerida

Conectar antes de proyectar. Mostrar mes y filtros; contrastar un KPI y su denominador; abrir Operativo y una explicación real guardada. Para el chat, mostrar la respuesta real ya validada de enero desde la evidencia o reutilizar su trabajo de prueba; una pregunta nueva puede consumir Azure. Si se pretende hacer una nueva consulta durante la exposición, acordar previamente presupuesto y autorización. Tener capturas de respaldo por si el equipo/proveedor no está disponible.

## Preguntas del comité y respuestas base

| Pregunta | Respuesta sustentada |
| --- | --- |
| ¿Por qué Docker? | Reproduce dependencias y separa SQL, migración, API y worker; no ofrece alta disponibilidad por sí solo. |
| ¿La IA calcula o detecta? | SQL/Python calculan y detectan. Azure explica o selecciona hechos; cifras y severidad permanecen deterministas. |
| ¿Qué tiene de MLOps si no entrenan? | Versionado/evaluación/operación del detector y LLMOps del proveedor; no se vende como un ciclo de entrenamiento supervisado. |
| ¿Se aplicó TDD en todo? | Hay casos controlados y regresiones; no existe una bitácora completa que certifique test-first en cada tarea. |
| ¿Cumple todos los mínimos académicos? | La POC acredita dos fuentes, volumen, modelo, vistas, KPIs, roles y soporte; tercera fuente general y refresco desatendido conservan brecha. |
| ¿Es rentable el taxi? | No puede inferirse utilidad sin costos y fuentes adicionales. |
| ¿El rendimiento está garantizado? | No; hay mediciones puntuales y pruebas locales, sin SLA productivo. |
| ¿Qué falta para una organización real? | Identidad, licencias, respaldo externo, scheduler, UAT, responsables, capacidad y monitoreo de uso/costo. |

## Contenido integral

El generador documental incorpora debajo el documento técnico y el manual E7 completos, sin depender de rutas externas para entender el proyecto. Los enlaces a evidencias sirven para trazabilidad del repositorio; sus resultados principales ya están explicados en el texto.

---

# TRANSIT BI — Documento técnico final

## Control documental

**Entrega:** E4; E7 se integra como anexo operativo en la versión Word/PDF. **Curso:** Técnicas Avanzadas de Visualización de Datos, Cenfotec. **Corte:** 8 de diciembre de 2026. **Contrato funcional:** 5.3.0. **Trazabilidad documental:** T-088, OB-005 y OB-008; antecedentes T-001–T-087. **Caso:** modalidad C, datos abiertos. **Equipo:** equipo académico Transit BI; los responsables se identifican por rol porque no se dispone de una nómina nominal validada.

Se revisó la consigna «Proyecto Final Visualización Cenfotec (3).docx» suministrada por el usuario. Sus cinco fases organizan este documento; los procedimientos de software se contrastaron con código y evidencias del repositorio. No se realizaron nuevas cargas, entrenamientos ni llamadas Azure para elaborar esta entrega.

Convenciones: **implementado/verificado** describe capacidad con evidencia; **propuesto** describe un plan para la operación futura; **pendiente** identifica una brecha. Un plan escrito no acredita un servicio desplegado, un SLA cumplido ni una prueba UAT ejecutada por usuarios finales.

## Resumen ejecutivo

Transit BI transforma registros históricos de taxis amarillos de Nueva York en indicadores trazables, dos dashboards y señales de revisión. La organización del caso es un laboratorio académico de analítica de movilidad basado en datos públicos; no se afirma pertenencia, aval ni despliegue institucional en la NYC TLC.

La POC ejecuta ingesta por lotes, conservación Bronze, calidad Silver, modelo dimensional Gold, API autenticada y worker sobre SQL Server en Docker. La entrega visual principal son dos vistas HTML: estratégica y operativa. Power BI conserva modelo, consultas M y 17 medidas DAX verificadas en su motor; el descriptor PBIP no equivale a un reporte visual terminado. Esta diferencia está autorizada y documentada en ADR-0013.

Enero y febrero de 2024 suman 5.972.150 registros recibidos, 5.970.416 aceptados y 1.734 rechazados de Gold. Son totales documentales de dos ejecuciones; la interfaz consulta cada snapshot por separado y no implementa análisis intermensual. Enero produjo 1.793 alertas mediante tres reglas deterministas. Azure GPT-4.1-mini explica alertas existentes y selecciona evidencia para un chat de preguntas acotadas. La IA no calcula las cifras ni decide la severidad.

La evidencia reciente acredita 374 pruebas unitarias, 26 controles SQL del chat y 11 controles Edge, además de pruebas históricas específicas de ingesta, calidad, modelo, DAX, detección y recuperación. No se deben sumar controles de suites distintas como si fueran pruebas independientes de una sola ejecución.

La POC demuestra viabilidad técnica local. El cumplimiento académico completo conserva brechas: tercera fuente de datos independiente; actualización y refresco desatendidos; UAT con usuarios reales; validación de SLA/RTO/RPO; revisión de licenciamiento para producción. El modelo de soporte a tres años y el TCO de este documento son propuestas, no servicios contratados.

## Matriz de lectura de la consigna

| Solicitud del profesor | Ubicación y respuesta | Estado |
| --- | --- | --- |
| Fases 1 y 2: necesidades, fuentes, KPIs, arquitectura, comparación y wireframes | Fases 1–2 | Documentadas; arquitectura y datos implementados |
| Fases 3 y 4: despliegue, cronograma, RACI, TCO, integración, seguridad y pruebas | Fases 3–4 | Implementación local y planes diferenciados |
| Fase 5: gobierno, soporte y evolución a tres años | Fase 5 y anexo E7 | Procedimientos actuales; SLA y modelo futuro propuestos |
| Al menos tres fuentes distintas para el caso | Inventario de fuentes | Dos familias automatizadas; tercera independiente pendiente |
| Doce meses o 50.000 registros | Resultados POC | Cumple por volumen; no por doce meses |
| POC: ingesta automatizada de dos fuentes | Parquet de viajes y catálogo CSV | Implementada por scripts/pipeline; disparo explícito |
| Dos dashboards con refresco automático | Vistas HTML y API | Dos vistas funcionales; consulta al conectar/filtrar; refresco desatendido pendiente |
| Tres o más KPIs | Catálogo y resultados | Implementado |
| Muestra de integración | Autenticación reader/operator y roles SQL | Implementada; SSO/RLS no implementados |
| Muestra de soporte | Bitácora, calidad, trabajos y conciliación | Implementada |
| Tres a cinco criterios medibles previos y resultado final | Criterios de POC vinculados al contrato previo | Cinco criterios sintetizados; no se inventan pruebas retrospectivas |
| E4 en PDF y E7 como anexo | Documento técnico con anexo manual/runbook | Generado desde fuentes Markdown y Word |
| E6: pitch 15 minutos + preguntas 5 minutos, demo en vivo | Fuente NotebookLM y guion propuesto | Material de preparación; presentación final a producir/revisar |

# Fase 1 — Planificación y análisis

## 1.1 Problema, propósito y alcance

Los archivos de viajes por sí solos no ofrecen definiciones uniformes de volumen, importes, duración o calidad. Un valor negativo, una duración incoherente o una zona desconocida puede cambiar denominadores y conclusiones. Transit BI conserva el origen, explicita la elegibilidad de cada KPI y permite rastrear el resultado hasta archivo, ejecución y publicación.

Objetivo general: demostrar un flujo reproducible desde datos de taxis hasta visualizaciones, controles y alertas interpretables. Los objetivos específicos OB-001–OB-008 cubren ingesta, calidad, dimensionalidad, indicadores, visualización, detección, explicación IA y trazabilidad. Se estudia **demanda observada**, es decir, viajes registrados; no solicitudes no atendidas ni ocupación de la flota.

Alcance ejecutado: viajes Yellow Taxi 2024-01 y 2024-02, catálogo de zonas, contratos compatibles por mes, procesamiento local, dos dashboards, reglas retrospectivas, explicaciones persistidas y chat de evidencia. Nuevos meses compatibles pueden incorporarse; nuevos esquemas necesitan revisión contractual. Se excluyen GPS en vivo, despacho, predicción desplegada, causalidad, confirmación de fraude y acciones correctivas autónomas.

## 1.2 Stakeholders y perfiles

| Perfil | Necesidad y decisión | Frecuencia propuesta | Nivel técnico |
| --- | --- | --- | --- |
| Dirección o patrocinador académico | Revisar volumen, importes y prioridades de evolución | Mensual / comité | Bajo |
| Analista de movilidad | Identificar zonas, horarios y rutas con mayor actividad | Semanal y por nuevo mes | Medio |
| Analista de negocio | Interpretar importes, pagos y propinas elegibles | Semanal | Medio |
| Responsable operativo | Revisar alertas y calidad antes de escalar un hallazgo | Por publicación/análisis | Medio |
| Responsable de datos y soporte | Conciliar cargas, investigar fallos y recuperar servicio | Por ejecución / incidencia | Alto |
| Evaluador académico | Verificar requisitos, evidencia, límites y demostración | Por entrega | Medio/alto |

Estas frecuencias son un diseño de uso; no se dispone de telemetría que acredite adopción institucional. El comité propuesto revisaría una vez al mes indicadores, calidad, alertas no resueltas y solicitudes de cambio.

## 1.3 Preguntas de negocio

1. ¿Cómo se distribuyen los viajes por día, día de semana y hora?
2. ¿Qué zonas concentran origen/destino y qué rutas son frecuentes?
3. ¿Cómo varían distancia y duración en la selección?
4. ¿Cuál es el importe registrado y cuánto representa por viaje/distancia?
5. ¿Cómo se distribuyen pagos y propinas dentro de la cobertura disponible?
6. ¿Qué segmentos presentan variaciones atípicas frente a referencias comparables?
7. ¿Qué problemas de calidad afectan el análisis?
8. ¿Qué alertas requieren revisión y qué evidencia y comprobaciones las sustentan?

## 1.4 Catálogo de KPIs

Frecuencia implementada: recálculo/publicación por lote mensual y consulta del snapshot; no actualización diaria automática. Fuente de negocio: hechos y vistas Gold, con calidad derivada de Silver/ops. Responsable propuesto: dueño de movilidad para volumen/geografía, dueño de negocio para importes, responsable de datos para calidad y operativo para alertas.

| KPI | Definición y fórmula | Elegibilidad, unidad y responsable |
| --- | --- | --- |
| Registros recibidos | Conteo de filas de entrada conciliadas | Archivo completo o población filtrada explícita; datos |
| Viajes aceptados | COUNT de filas elegibles para Gold | Registros, no identificadores TLC únicos; movilidad |
| Rechazos | Recibidos − aceptados en el universo conciliado | No implica borrar filas de origen; datos |
| Importe total elegible | SUM(total_amount) de totales no negativos y no nulos | USD; negocio |
| Importe promedio | Importe elegible / número de filas con importe elegible | USD/viaje; no dividir por todos los recibidos; negocio |
| Distancia promedio | SUM(distancia válida) / COUNT(distancia válida) | Millas; movilidad |
| Duración promedio | SUM(segundos válidos) / COUNT / 60 | Minutos; movilidad |
| Importe por milla | SUM(importe elegible en población común) / SUM(distancia positiva de esa población) | USD/milla; no promedio simple de cocientes; negocio |
| Participación de zona | Viajes del segmento / viajes de la selección | Proporción; movilidad |
| Tasa de observaciones | Filas distintas con al menos una observación / filas recibidas de la población | No sumar causas como personas/filas; datos |
| Tasa de propina en tarjeta | SUM(tip_amount) / SUM(fare_amount) de pagos tarjeta elegibles | Propina no negativa y tarifa positiva; no cubre efectivo; negocio |
| Alertas por regla/severidad | COUNT de alertas del análisis y ámbito compatibles | N1 de detección; no incidente de soporte confirmado; operaciones |

Si el denominador no existe o es cero se informa ausencia de dato; no se sustituye por cero. Los totales firmados de auditoría y los importes elegibles de negocio responden a poblaciones diferentes. Un importe no es utilidad ni ingreso neto del conductor.

## 1.5 Fuentes, licencia y calidad

| Fuente | Formato / grano | Actualización y adquisición | Control y estado |
| --- | --- | --- | --- |
| Viajes Yellow Taxi | Parquet; una fila de registro reportado | Mensual; descarga oficial permitida o archivo local | Hash SHA-256, esquema, período, fila original y manifiesto; automatizada |
| Catálogo de zonas TLC | CSV; una fila por LocationID | Reutilizado por hash; renovación cuando cambie | 265 zonas, unicidad y referencias; automatizada |
| Diccionarios TLC / metadatos 2024 | Documentación y catálogos de códigos versionados | Consultados para interpretar códigos y congelar configuraciones | Fuente de referencia; no se acredita como tercera ingesta independiente de negocio |

La publicación TLC es mensual y advierte límites de exactitud. Se citan la [fuente oficial](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page) y el [catálogo CSV](https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv). El [registro AWS del conjunto](https://registry.opendata.aws/nyc-tlc-trip-records-pds/) remite como licencia a los términos de NYC; no se le atribuye una licencia Creative Commons inventada. Véanse también las [políticas de NYC Open Data](https://cityofnewyork.github.io/opendatatsm/publicpolicies.html). Referencias consultadas el 2026-12-08.

Calidad evaluada: completitud de campos; tipos físicos; consistencia fecha/período; duración y distancia; importes; pasajeros; referencias geográficas; códigos y coincidencias de contenido. La consistencia interna no permite certificar que un viaje ocurrió exactamente como se reportó. Bronze y Silver conservan filas; el rechazo impide su elegibilidad en Gold y queda explicado.

Ejemplos reales del perfil inicial: 140.162 nulos en passenger_count y determinados campos auxiliares; distancia máxima 312.722,3 millas; totales entre −900 y 5.000 USD. Estas magnitudes justifican controles, pero no autorizan corregir por intuición ni acusar fraude. El perfil inicial fue local_unverified. La comparación oficial posterior de enero conserva su propia evidencia; febrero continúa documentado como local_unverified.

**Brecha de tercera fuente:** dos meses del mismo feed no son dos fuentes independientes. Para cumplir estrictamente el mínimo general del curso se propone integrar una tercera fuente con contrato, grano, procedencia y pruebas; por ejemplo un calendario de feriados o información meteorológica. No se ha adquirido ni integrado en esta entrega documental.

## 1.6 Objetivos medibles, supuestos y restricciones

| Objetivo SMART para la POC | Medición y horizonte | Resultado |
| --- | --- | --- |
| Procesar el baseline completo antes del cierre académico | Recibidos = aceptados + rechazados; conciliación por ejecución | Verificado para enero y ampliado a febrero |
| Responder las ocho preguntas con visual y límite explícito | Recorrido de demostración y contratos BI | Implementado; UAT externa pendiente |
| Mantener reejecución sin duplicar hechos/alertas equivalentes | Idempotencia, rollback, lease y claves | Verificado en pruebas específicas |
| Sustentar alertas con tres reglas antes del cierre | Casos normales, atípicos y no evaluables | Verificado |
| Entregar trazabilidad reproducible de implementación | Requisitos, tareas, artefactos y evidencia | Verificada; corte actual 199 IDs funcionales/documentales inventariados y T-088 de documentación |

Supuestos: entorno local ya configurado; disponibilidad del conjunto público; esquemas Yellow compatibles; equipo de referencia con 12 CPU lógicas y 31,64 GiB de RAM física al medir. Restricciones: sin alta disponibilidad, sin contrato productivo, sin etiquetas de fraude, sin medición de adopción, sin entrenamiento de un modelo propio. La disponibilidad y tarifa futura de Azure no están garantizadas por una prueba histórica.

# Fase 2 — Diseño de la solución

## 2.1 Arquitectura integral

![Arquitectura actual de Transit BI](arquitectura-transit-bi.svg)

```mermaid
flowchart LR
    P[Viajes Parquet TLC] --> R[Raw y manifiesto SHA-256]
    Z[Catálogo CSV TLC] --> R
    U[Usuario / navegador] --> A[FastAPI + HTML]
    A --> Q[Cola persistente ops.Job]
    Q --> W[Worker con heartbeat y lease]
    R --> W
    W --> B[Bronze: origen y trazabilidad]
    B --> S[Silver: calidad y elegibilidad]
    S --> G[Gold: estrella + snapshots]
    G --> A
    G --> D[Detector determinista]
    D --> E[Alertas y evidencia SQL]
    E --> W
    W --> AZ[Azure GPT-4.1-mini]
    AZ --> V[Validación de respuesta]
    V --> SQL[Explicaciones / ChatQuestion]
    SQL --> A
    M[Flyway migrate] --> DB[(SQL Server)]
    G --> PB[Modelo Power BI / M / DAX]
    CI[GitHub Actions: CI] --> T[Pruebas y artefactos]
```

Flujo narrado: una solicitud autenticada encola trabajo; el worker adquiere y transforma; SQL publica un snapshot cuando concilian las capas; la API consulta ese snapshot y sirve el HTML. La detección es un trabajo separado de la carga. Las explicaciones y el chat se ejecutan en worker con contexto acotado. El navegador nunca recibe la clave Azure. El servicio remoto Azure es una dependencia de inferencia, no un despliegue cloud de la plataforma completa.

## 2.2 Docker y sus cuatro servicios

| Servicio | Responsabilidad | Comportamiento operativo |
| --- | --- | --- |
| sqlserver | Almacena capas, dimensiones, publicaciones, cola, auditoría, alertas y respuestas | Persistencia en volumen; puerto local 14330 en el equipo configurado |
| migrate | Aplica 20 migraciones Flyway versionadas | Trabajo finito; API/worker dependen de su terminación satisfactoria |
| api | Autenticación, validación HTTP, encolado, consultas y archivos HTML/CSS/JS | Puerto local 8000; sin procesar el mes ni llamar a Azure dentro del POST |
| worker | Adquisición, ETL, calidad, publicación, análisis y solicitudes IA | Trabajo fuera del request; heartbeat, lease, reintentos acotados |

Las imágenes se fijan por versión/digest; el runtime reciente conserva IDs exactos en evidencia. SQL y processed tienen volúmenes; raw se monta desde el host. API no recibe la clave Azure. API/worker usan identidades SQL separadas y no administrativas. Docker facilita reproducibilidad y aislamiento de dependencias; no implica alta disponibilidad ni respaldo automático.

## 2.3 SQL y modelo dimensional

SQL Server administra tipos, integridad referencial, transacciones, procedimientos y vistas. El contrato fuente y la lógica de KPIs determinan las poblaciones; no son cálculos improvisados por la interfaz. Los scripts canónicos y migraciones evitan definiciones divergentes. El cambio de esquema es aditivo; no se modifica una migración ya aplicada para ocultar diferencias.

| Objeto / capa | Grano y función |
| --- | --- |
| Bronze | Registro original con identidad de archivo/fila y metadatos de origen |
| Silver | Mismo registro normalizado, elegibilidad y observaciones multicausa |
| gold.fact_trip | Una fila Silver elegible por `(file_id, source_row)`; no una supuesta clave de viaje TLC |
| FactTripSnapshot | Hechos de viajes por publicación histórica |
| FactQualityRow | Filas recibidas por snapshot, incluidos rechazos |
| FactAnomalyEvaluation | Evaluación por análisis, regla, zona y franja |
| ops.Publication / IngestionRun | Identidad de publicación y conciliación de ejecución |
| ops.Job | Trabajo persistente, intentos, lease, heartbeat y estado |
| ops.Alert / AlertExplanation | Alerta determinista y explicación separada |
| ops.ChatQuestion | Trabajo de pregunta, reserva, resultado, modelo y tokens |

Seis dimensiones físicas: fecha, hora, zona, proveedor, método de pago y tarifa. Fecha, hora y zona tienen roles de inicio/fin en el hecho. El modelo semántico Power BI documentado tiene diez tablas y catorce relaciones; esa cuenta corresponde a consultas/hechos expuestos, no a seis dimensiones físicas nuevas. Las unidades son USD, millas y minutos de presentación; la duración se almacena en segundos y los importes normalizados usan DECIMAL(19,4).

Las ubicaciones no resueltas usan el miembro técnico −1; las ubicaciones desconocidas del catálogo conservan su código original. Un código no reconocido no se transforma automáticamente en una etiqueta histórica inventada. Los timestamps corresponden a la hora local reportada y no distinguen por sí solos las dos ocurrencias de una hora al cambiar el horario de verano.

Ejemplo de consulta de control de población aceptada, con parámetros vinculados por el cliente SQL:

```sql
SELECT COUNT_BIG(*) AS accepted_trips
FROM gold.vw_fact_trip
WHERE snapshot_id = ? AND pickup_at >= ? AND pickup_at < ?;
```

La publicación combina transacción y conciliación. Reemplazar hechos de un archivo en Gold no equivale a borrar Bronze/Silver. Si falla, se revierte la transacción; los snapshots publicados mantienen identidad. No se usa NOLOCK para presentar un estado parcial como válido.

## 2.4 Comparación ponderada de visualización

Escala de 1 a 5: mayor puntaje = mejor ajuste al laboratorio local. Matriz elaborada para esta entrega; no es un benchmark medido ni una selección histórica anterior inventada. Pesos: costo de acceso 20 %, licenciamiento 15 %, escalabilidad 15 %, aprendizaje 10 %, integración con la arquitectura 25 %, seguridad/control de publicación 15 %.

| Alternativa | Costo 20 | Licencia 15 | Escala 15 | Aprendizaje 10 | Integración 25 | Seguridad 15 | Total / 5 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HTML propio + FastAPI | 5 | 5 | 2 | 2 | 5 | 4 | 4,10 |
| Power BI | 3 | 3 | 4 | 4 | 5 | 4 | 3,90 |
| Tableau Public | 4 | 3 | 3 | 3 | 2 | 1 | 2,65 |

Power BI conserva valor para modelado y DAX; su [documentación de licencias](https://learn.microsoft.com/en-us/power-bi/consumer/end-user-license) distingue las condiciones de compartición. [Tableau Public](https://www.tableau.com/products/public) se orienta a compartir visualizaciones públicamente; por eso su ajuste a control privado local es menor. HTML no incorpora una licencia propia por visor, pero requiere desarrollo y soporte. No se cotizan suscripciones con estas puntuaciones.

Decisión actual: HTML como visual principal por autorización del usuario y ajuste de integración; Power BI como modelo/M/DAX conservado. La POC no desplegó Tableau ni publicó datos. La matriz no demuestra que HTML sea universalmente superior: al cambiar el escenario a distribución empresarial, capacidades gobernadas o SSO podrían cambiar pesos y resultado.

## 2.5 Wireframes y justificación visual

**Estratégico:** cabecera y estado → mes/fechas/zonas → tarjetas de volumen/importes/distancia/duración → línea diaria y barras horarias → barras de zonas → tabla de rutas y distribución de pagos → asistente. La línea comunica evolución temporal; las barras ordenadas comparan categorías; las tablas preservan precisión en rutas y fuentes. No se usa una torta con decenas de zonas.

**Operativo:** mismos filtros → matriz día × hora → conciliación y causas de calidad → tabla de alertas por regla/severidad/estado → detalle con evidencia/hipótesis/verificaciones → asistente. El mapa de calor facilita detectar concentraciones; la tabla permite priorizar y abrir un hallazgo sin confundirlo con diagnóstico confirmado.

Accesibilidad implementada: controles etiquetados, foco visible, texto de estado, presentación móvil, fuentes de respuesta y escape de contenido HTML. Señales de estado se acompañan de texto. No se acredita una certificación WCAG completa: faltan auditoría formal, prueba con lector de pantalla y UAT inclusiva. Se propone revisar contraste, navegación por teclado y equivalentes textuales de cada gráfico antes de producción.

Capturas de la POC: `docs/evidence/bi/strategic-desktop.png`, `operational-desktop.png`, `docs/evidence/T-086/february-strategic.png`, `docs/evidence/T-087/chat-desktop.png` y `chat-mobile.png`.

## 2.6 SDD, TDD y MLOps/LLMOps

**SDD — Spec-Driven Development.** La intención define el problema y los objetivos; la especificación establece contratos verificables; el plan descompone tareas; ADR documenta decisiones; el código y las pruebas aportan evidencia. Cadena: `intent.md → spec.md → plan.md → implementación → pruebas → evidencia/matriz`. Cambios como HTML principal, multimes y chat se registraron explícitamente. Un archivo existente no basta para declarar funcionalidad.

**TDD — Test-Driven Development.** El enfoque de pruebas define casos esperados, implementa el comportamiento y corrige/refactoriza manteniendo verificaciones: rojo → verde → refactorización. En este proyecto se usaron casos sintéticos para reglas, contratos e idempotencia, oráculos independientes y pruebas de regresión; el chat ilustra validación de entradas, rechazo de referencias inventadas y corrección de ruta de modelos. La evidencia acredita el comportamiento final; no contiene una bitácora completa que pruebe que todas las pruebas del repositorio se escribieron antes del código. Por ello se describe una práctica de desarrollo orientada a pruebas y ciclos TDD, sin certificar TDD estricto universal.

**MLOps aplicado al detector.** Se versionan parámetros, conjuntos de referencia, soporte mínimo, reglas, código y publicaciones; se evalúan casos controlados, se persisten resultados y se evita que una IA modifique su significado. El detector es estadístico determinista y no un modelo supervisado entrenado. Su referencia usa el mismo mes, hora/zona y tipo de día laborable o fin de semana, excluyendo la observación; puede usar días posteriores porque es retrospectivo, no un pronóstico.

**LLMOps aplicado a Azure.** Se registran proveedor/modelo, prompt/versiones/hashes, contexto, salida validada, tokens disponibles, estados, límites y fallback. El chat exige selección de IDs existentes y genera la respuesta desde textos del servidor. Las explicaciones de alertas distinguen hechos e hipótesis. Hay pruebas sin gasto y verificaciones reales separadas; no se instaló MLflow, un vector store, entrenamiento, fine-tuning ni un pipeline de reentrenamiento.

Monitoreo futuro propuesto: cambios de esquema; variación de distribuciones y de proporción no evaluable; selección semántica incorrecta del chat; salidas rechazadas; latencia/costo; estabilidad de prompts/modelos. Un cambio exige conjunto de evaluación, revisión humana y nueva versión. No hay métricas de precisión/recall sin etiquetas de referencia adecuadas.

# Fase 3 — Plan de implementación

## 3.1 Despliegue y organización del repositorio

Se ejecuta localmente con Docker Compose; GitHub Actions verifica código y SQL con fixtures. `src/ingestion` adquiere y carga Bronze; `transformation` normaliza/publica; `data_quality` evalúa reglas; `api` sirve contratos; `monitoring` administra cola y detector; `ai_agent` construye y valida evidencia IA. `sql/migrations` registra evolución y `tests` separa unitarias, integración y calidad.

Un cambio debe construir/verificar una imagen, aplicar migraciones aditivas, comprobar readiness y comparar publicaciones antes/después. API y worker se despliegan tras migración satisfactoria. El paso cloud empresarial, autenticación federada y alta disponibilidad no se ejecutaron por este proyecto.

## 3.2 Cronograma de referencia y dependencias

El siguiente Gantt de ocho semanas es una planificación didáctica para reproducir/industrializar la iniciativa, no una reconstrucción del tiempo efectivamente trabajado. La bitácora técnica contiene evidencias de los cierres de diciembre de 2026, no horas-persona reales.

| Bloque | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 | Dependencia / salida |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| F1: necesidades, fuentes y contratos | X | X | | | | | | | Alcance, KPI y riesgos |
| F2: arquitectura y diseño visual | | X | X | | | | | | Contratos y wireframes |
| F3: entorno, SQL e ingesta | | | X | X | | | | | Bronze reproducible |
| F4: calidad, Gold y API | | | | X | X | X | | | Publicación conciliada |
| Visualización, detector y Azure | | | | | X | X | X | | Dos vistas y evidencia |
| F5: recuperación, UAT y capacitación | | | | | | X | X | X | Operación y aceptación |
| E4/E7, demo y correcciones | | | | | | | X | X | Documento y anexos |

## 3.3 RACI propuesto

R = ejecuta; A = accountable, una autoridad; C = consultado; I = informado. Una persona puede asumir varios roles en el laboratorio, sin convertir la propuesta en una plantilla contratada.

| Actividad | Patrocinador | Dueño de datos | Ingeniería datos/BI | Soporte | Analista/usuario |
| --- | --- | --- | --- | --- | --- |
| Priorizar preguntas y aprobar KPI | A | C | C | I | R |
| Contratos y calidad | I | A | R | C | C |
| Construir/cambiar pipeline y dashboards | I | C | A/R | C | C |
| Liberar versión y recuperar servicio | I | C | R | A/R | I |
| Aceptación funcional UAT | A | C | C | I | R |
| Presupuesto, acceso y uso Azure | A | C | R | C | I |
| Clasificar incidentes y comunicar | I | C | C | A/R | I |

## 3.4 Presupuesto y TCO a tres años

Estimación académica en USD, sin impuestos, inflación ni descuento financiero; no es gasto real, cotización ni recomendación de una licencia productiva. Se usa un costo interno supuesto de USD 20/h para valorar trabajo. Los montos de infraestructura, licencias y Azure son reservas presupuestarias a validar, no tarifas de catálogo. El uso real de SQL Developer/Docker/licencias se revisará para el destino productivo.

| Concepto / supuesto | Año 1 | Año 2 | Año 3 | Total |
| --- | --- | --- | --- | --- |
| Construcción inicial: 160 h × USD 20 | 3.200 | 0 | 0 | 3.200 |
| Soporte: 8 h/mes × 12 × USD 20 | 1.920 | 1.920 | 1.920 | 5.760 |
| Evolución: 40 h/año × USD 20 en años 2–3 | 0 | 800 | 800 | 1.600 |
| Capacitación: 16 h iniciales, 8 h/año posteriores | 320 | 160 | 160 | 640 |
| Equipo / renovación local presupuestada | 1.000 | 0 | 0 | 1.000 |
| Almacenamiento, energía y respaldo: reserva USD 15/mes | 180 | 180 | 180 | 540 |
| Azure: techo presupuestario supuesto USD 10/mes | 120 | 120 | 120 | 360 |
| Reserva de licencias/despliegue: USD 25/mes | 300 | 300 | 300 | 900 |
| Subtotal | 7.040 | 3.480 | 3.480 | 14.000 |
| Contingencia 15 % | 1.056 | 522 | 522 | 2.100 |
| TCO estimado | 8.096 | 4.002 | 4.002 | 16.100 |

El techo Azure no está implementado como corte monetario: hoy se limita el número de preguntas, no USD de facturación. El costo debe recalcularse con tokens reales, modelo, región, suscripción y precios vigentes. El costo histórico registrado de explicaciones no incluye necesariamente tokens fallidos; no es un presupuesto fiable por sí solo. El TCO diferencia esfuerzo humano de desembolso incremental; en un laboratorio con equipo existente el flujo de caja sería distinto.

## 3.5 Riesgos y mitigación

Probabilidad e impacto propuestos de 1 a 5; prioridad = P × I. No son frecuencias observadas ni valoración actuarial.

| Riesgo | P | I | Prioridad | Mitigación y responsable |
| --- | --- | --- | --- | --- |
| Tercera fuente / refresco no acreditados ante consigna | 5 | 4 | 20 | Presentar brecha, acordar alcance y plan de cierre; equipo/patrocinador |
| Interpretación económica o causal incorrecta | 4 | 4 | 16 | Denominadores, glosario, fuentes y capacitación; dueño de negocio |
| Clave Azure expuesta sin rotación | 3 | 5 | 15 | Riesgo aceptado previamente, no remediado; plan de rotación y revocación por custodio |
| Pérdida del equipo o volumen SQL | 3 | 5 | 15 | Backup externo cifrado y simulacro; soporte; plan aún sin cobertura 3-2-1 acreditada |
| Cambio de esquema de una fuente | 3 | 4 | 12 | Contratos versionados y bloqueo explicable; datos |
| Falso positivo o referencia insuficiente | 4 | 3 | 12 | Soporte mínimo, no_evaluable, revisión humana; analista |
| Cuota/costo/fallo Azure | 3 | 3 | 9 | Límite, idempotencia, fallback y desactivación separada; ingeniería |
| Recursos insuficientes | 3 | 3 | 9 | Lotes acotados, índices, benchmark y monitoreo; datos/soporte |
| Accesos compartidos y falta de SSO/RLS | 3 | 4 | 12 | Localhost y roles actuales; identidad federada antes de ampliar usuarios; seguridad |

## 3.6 Cambio organizacional y capacitación

Plan propuesto: sesión de 45 minutos para usuarios (filtros, KPI, alertas y límites IA), práctica de 30 minutos con tres preguntas, y taller de 90 minutos para soporte (jobs, salud, reintentos y recuperación). Dueños validan definiciones; participantes realizan UAT, reportan errores y firman aceptación cuando proceda. Materiales: manual E7, glosario, capturas y casos reproducibles. No se afirma que esas sesiones ya ocurrieron.

Comunicación propuesta: una nota de versión por liberación y una reunión mensual de revisión. Los canales y destinatarios deben definirse por la organización; la POC no envía correos ni notificaciones externas automáticamente.

# Fase 4 — Integración

## 4.1 Integración de fuentes y procesos

Los Parquet y el CSV convergen por LocationID en dimensiones y hechos. Una API HTTP inicia trabajos y expone resultados; el modelo Power BI consume interfaces SQL de lectura. El HTML usa las mismas publicaciones e indicadores. No existe ERP/CRM real conectado; su aparición en la consigna es un ejemplo, no evidencia de integración realizada.

La unidad de actualización es un mes con esquema compatible. La adquisición puede ser oficial o local; copiar el archivo no dispara el pipeline. La carga es automática después del disparo explícito, por lotes y sin copiar/pegar filas. No se afirma CDC, incremental por transacción, streaming ni Airflow. Se propone programar la revisión de nuevos meses, encolar la ingesta y refrescar consumidores con trazabilidad cuando exista autorización y se implemente esa ampliación.

Procesos de negocio propuestos: dirección revisa el estratégico en comité mensual; analista estudia horarios/zonas semanalmente; operaciones revisa las alertas tras un análisis; soporte comprueba conciliación antes de anunciar disponibilidad. El uso actual es navegador local o Simple Browser de VS Code. Intranet, correo y publicación externa no están desplegados; la vista móvil se verificó en Edge.

## 4.2 API, seguridad y aislamiento

| Interfaz | Uso |
| --- | --- |
| GET `/health/live`, `/health/ready` | Salud del proceso y disponibilidad SQL/migraciones |
| POST `/api/v1/ingestions` | Solicitud de mes/archivo local u oficial |
| GET `/api/v1/jobs/{job_id}` | Estado, intentos y error controlado |
| GET `/api/v1/periods`, `/publications` | Meses y publicaciones disponibles |
| GET `/api/v1/metrics`, `/bi/dashboard` | Indicadores y agregados del snapshot |
| POST `/api/v1/analyses` | Detección explícita sobre snapshot |
| GET `/api/v1/alerts`, `/alerts/{alert_id}` | Alertas, evidencia y explicación guardada |
| POST `/api/v1/bi/questions` | Pregunta reader/operator, idempotente y encolada |
| GET `/api/v1/bi/questions/{job_id}` | Resultado de chat y fuentes |

Se usa bearer reader/operator en HTTP y cuentas SQL por servicio. Reader consulta; operator puede iniciar procesamiento. Excepción deliberada: reader también puede enviar preguntas al chat. Las escrituras de negocio exigen Idempotency-Key y cuerpos estrictos. Las consultas SQL vinculan parámetros. Los puertos están en loopback; el diseño actual no acredita TLS externo, SSO, MFA, OAuth ni RLS por usuario. Los filtros visuales no son una frontera de seguridad equivalente a RLS.

Privacidad: no se buscan identificadores personales ni se publican viajes originales desde el dashboard. Aun con datos abiertos, combinaciones detalladas de tiempo/ubicación requieren revisión de riesgo antes de compartir. El chat envía agregados a Azure; el usuario debe autorizar y revisar ese flujo para su organización. Las preguntas/respuestas quedan persistidas; no deben contener secretos. `.env`, claves, raw, backups y cachés se excluyen de Git. Permanece documentado el riesgo aceptado de una clave Azure no rotada; no se declara resuelto.

## 4.3 Detección y dos usos distintos de Azure

Tres reglas: demanda horaria, importe promedio horario y duración promedio horaria, por zona. Referencias: al menos seis franjas comparables; para medias, al menos 30 viajes elegibles; para demanda, mediana de referencia mínima 20. Se usan mediana y MAD; score robusto de referencia `0,67448975 × (observado − mediana) / MAD` cuando MAD no es cero. Las reglas combinan umbral absoluto, relativo y score. Con MAD cero o referencia central cero hay tratamientos explícitos; no se divide por cero ni se inventa un score infinito.

Umbrales v1: demanda, desviación absoluta 20 viajes y relativa 50 %; importe, USD 5 y 30 %; duración, 5 minutos y 30 %. Umbral de score 3,5; severidad alta si score absoluto alcanza 5 o desviación relativa alcanza 100 %, cuando esas cantidades existen. Estos umbrales son configuraciones versionadas, no garantías de precisión operacional.

**Explicaciones de alertas:** el modelo produce resumen, hipótesis, verificaciones y límites desde evidencia existente. Se conservan siete explicaciones reales revisadas, cubriendo las tres reglas en alza/caída. Las explicaciones masivas están deshabilitadas (`AI_ENABLED=false`); leer resultados guardados no consume Azure.

**Chat HTML:** `AI_CHAT_ENABLED=true`, independiente del anterior. El worker construye hasta 34 hechos del snapshot/filtros; GPT-4.1-mini selecciona IDs válidos mediante JSON estricto; el servidor arma la respuesta desde textos originales. Límite global: 20 preguntas nuevas por día UTC, incluyendo reservas fallidas. Una llamada por trabajo, sin repetición automática tras reserva. Preguntas independientes, sin memoria de conversación enviada al modelo. No acepta SQL libre, predicciones ni causas confirmadas.

Una prueba real autorizada respondió «Viajes aceptados: 2,963,720.» para enero, usando `metric.accepted_trips`; consumió 1.283 tokens de entrada y 18 de salida. El reenvío reutilizó el trabajo. Antes se corrigió una ruta de registro de modelos en Docker; aquel fallo no contactó al proveedor. Una pregunta correcta no mide precisión semántica general.

## 4.4 Plan de pruebas y evidencia

| Nivel | Propósito / resultado disponible | Límite |
| --- | --- | --- |
| Unitarias | 374 aprobadas en el cierre T-087; reglas, contratos, selector y regresiones | Casos sintéticos; no sustituyen SQL real |
| SQL Server | Capas, publicaciones, roles, rollback, concurrencia y recuperación | Bases aisladas para pruebas; evidencia por suite |
| Multimes | 39 controles SQL en T-086, febrero real conciliado | No acredita mezcla de meses ni esquema 2025 |
| Chat SQL | 26 controles T-087, incluido presupuesto concurrente | Selector sintético explícito |
| Navegador | Dos vistas y chat; 11 controles Edge del chat, escritorio/móvil | Respuesta UI sintética interceptada solo en esa prueba |
| DAX nativo | 17 medidas ejecutadas en motor nativo | No acredita un reporte PBIP visual terminado |
| Azure real | Siete explicaciones revisadas y una consulta chat real | Muestras pequeñas; no precisión/recall estadística |
| Respaldo/restauración | COPY_ONLY/CHECKSUM, restauración a base nueva y CHECKDB | Caso sintético, no desastre completo del equipo real |
| CI | Historial verde con SQL Server real y dependencias fijadas | No se atribuye CI remoto nuevo al árbol local T-087/T-088 |
| UAT propuesta | Tres preguntas por perfil, contraste KPI y evaluación de comprensión | Sin acta de usuarios externos; pendiente |

UAT sugerida: cinco participantes, al menos tres perfiles; cada uno conecta, elige mes, responde tres preguntas y explica una alerta sin afirmar causalidad. Registrar tiempo, exactitud, comprensión de filtros, accesibilidad y errores. Meta propuesta: cuatro de cinco completan sin ayuda crítica y cifras coinciden con control. Esta meta se define para la siguiente validación; no se presenta como criterio histórico ya aprobado.

# Fase 5 — Soporte y operación a largo plazo

## 5.1 Niveles de soporte y SLA propuestos

**N1 soporte** recibe incidencias, verifica conexión/filtros/estado y recopila diagnóstico sin secretos. **N2** investiga API/worker/SQL, lotes, migraciones y recuperación. **N3** corrige código/contratos y trata asuntos del proveedor/plataforma. Una alerta de anomalía «N1» del producto no es por sí sola un ticket de soporte N1: son conceptos distintos.

Ventana propuesta: lunes a viernes, 08:00–17:00 Costa Rica, sin feriados; no hay guardia 24/7 acreditada. Tiempos desde la detección/notificación dentro de la ventana; los de resolución son objetivos, sujetos a diagnóstico y dependencias.

| Prioridad | Ejemplo | Respuesta propuesta | Restauración / solución objetivo | Escalamiento |
| --- | --- | --- | --- | --- |
| P1 | Datos publicados incorrectos o pérdida de servicio sin alternativa | 30 min hábiles | Contención 4 h; corrección final según causa | N2 inmediato, N3 si datos/integridad |
| P2 | Carga fallida; snapshot anterior utilizable | 2 h hábiles | 1 día hábil | N2 |
| P3 | Azure no responde; dashboards utilizables | 4 h hábiles | 2 días hábiles o dependencia proveedor | N2/N3 |
| P4 | Consulta, mejora o nuevo KPI | 1 día hábil | Priorización en revisión mensual | Dueño de datos / backlog |

No se promete un SLA contractual ni se afirma cumplimiento observado. Primero deben asignarse responsables, presupuesto, cobertura y medición.

## 5.2 Gobierno y mantenimiento

Dueño de datos propuesto: responsable de movilidad; steward: analista de calidad; custodio técnico: soporte/DBA; dueño de métrica económica: negocio; aprobador de acceso/gasto: patrocinador. El glosario contiene demanda observada, aceptado, observado, rechazado, snapshot, no_evaluable, importe elegible y alerta. Cambiar una definición exige solicitud, impacto, versión, prueba independiente y comunicación; no alterar históricos silenciosamente.

Proceso de reportes nuevos: registrar pregunta y decisión; identificar propietario y población; evaluar fuente/licencia/privacidad; diseñar KPI y visual; priorizar; especificar pruebas; implementar en rama; UAT; liberar versión y retirar/reemplazar el reporte previo si procede. Es un procedimiento futuro propuesto, no un portal de tickets ya disponible.

Cadencias propuestas: revisión por cada carga; monitoreo operativo cada día hábil; revisión de permisos y gasto mensual; restauración de prueba trimestral; revisión de dependencias y cambios de esquema mensual; auditoría de definiciones semestral; evaluación anual de reportes sin uso. Actualizar primero en entorno aislado, ejecutar pruebas y migrar con respaldo. Las evidencias versionadas son la referencia para comparar el resultado.

## 5.3 Monitoreo y métricas de servicio

Hoy existen estados de trabajos, intentos, heartbeat, logs estructurados, bitácora de cargas, conciliación, reglas de calidad y disponibilidad live/ready. Se propone consolidar métricas de fallos, frescura de fuente/publicación, latencia p50/p95, tamaño de cola, porcentaje no_evaluable, error de proveedor, tokens y adopción de usuarios.

| Indicador de éxito | Fórmula / meta propuesta | Estado |
| --- | --- | --- |
| Conciliación por lote | Recibidos = aceptados + rechazados; 100 % | Verificado para lotes publicados |
| Éxito de cargas | Exitosas / intentadas; meta 95 % mensual | Cálculo de seguimiento propuesto |
| Usuarios activos | Usuarios con uso / habilitados; meta 70 % tras capacitación | No hay telemetría por identidad; pendiente |
| Tiempo de respuesta dashboard | p95 de consultas; meta a fijar con carga real | Existe medición puntual; no SLA |
| Decisiones apoyadas | Casos con decisión documentada por comité | Sin evidencia de adopción organizacional |
| Integridad de restauración | Pruebas satisfactorias / realizadas; meta 100 % | Prueba sintética existente; plan periódico propuesto |

## 5.4 Respaldo, continuidad y crisis

La prueba existente usa backup SQL con checksum y restauración a una base nueva, coteja inventario y ejecuta CHECKDB. El volumen Docker no es una copia externa. Propuesta: backups cifrados diarios, estrategia 3-2-1, siete diarios/cuatro semanales/doce mensuales, verificación de acceso y restauración trimestral. RPO objetivo 24 h y RTO objetivo 8 h hábiles; no se han medido ni contratado. Su viabilidad depende de tamaño, medio de respaldo y personal.

Plan de crisis: detectar y clasificar; preservar logs y último snapshot conocido; contener cargas o chat según componente; identificar alcance e integridad; comunicar responsable y estado por canal acordado; restaurar en base alternativa sin sobrescribir la fuente; conciliar y validar KPIs; aprobar retorno; documentar causa raíz y acciones preventivas. Una credencial comprometida requiere revocación/rotación por el custodio; no se considera resuelta por ocultarla en el repositorio.

## 5.5 Hoja de ruta de tres años

| Horizonte propuesto | Prioridades | Criterio de salida |
| --- | --- | --- |
| Año 1: estabilización | Tercera fuente, scheduler/refresco desatendido, UAT, rotación de credenciales, backup externo, métricas y responsables | Evidencias funcionales, restauración medida y aceptación de usuarios |
| Año 2: autoservicio y nuevas áreas | Identidad/SSO, permisos de datos, catálogo gobernado, comparaciones intermensuales y nuevos perfiles | Acceso probado, glosario/propietarios y control de costos |
| Año 3: analítica avanzada | Evaluar predicción con historia suficiente, comparación de modelos y alertas mejor calibradas | Validación temporal fuera de muestra, explicación y monitoreo antes de desplegar |

Estas prioridades no amplían automáticamente el MVP ni autorizan infraestructura cloud. Cada cambio requiere intención, contrato, tarea, decisión y evidencia, siguiendo SDD/TDD y gobierno de modelos.

# Resultados de la prueba de concepto

## R.1 Datos y conciliación

| Mes | Recibidos y conservados Bronze/Silver | Aceptados Gold | Rechazados de Gold | Filas observadas |
| --- | --- | --- | --- | --- |
| Enero 2024 | 2.964.624 | 2.963.720 | 904 | 869.209 en el archivo completo |
| Febrero 2024 | 3.007.526 | 3.006.696 | 830 | 911.091 |
| Total documental | 5.972.150 | 5.970.416 | 1.734 | No sumar como causas independientes |

Cada mes mantiene su publicación y su hash. La calidad filtrada por fecha de enero puede mostrar 2.964.606 recibidos y 886 rechazados, frente a 2.964.624/904 del archivo: 18 filas fuera del rango quedan fuera del filtro. No es una pérdida del origen. La interfaz identifica calidad por archivo y los indicadores filtrados responden a su universo.

## R.2 Indicadores de enero bajo filtros del mes

| Indicador | Resultado documentado | Interpretación |
| --- | --- | --- |
| Viajes aceptados | 2.963.720 | Población Gold |
| Viajes con importe elegible | 2.928.222 | Denominador económico |
| Importe total elegible | USD 80.304.521,64 | No utilidad |
| Importe promedio | USD 27,4243 | Total elegible / población monetaria |
| Distancia promedio | 3,6530 millas | Población elegible de distancia |
| Duración promedio | 15,6029 minutos | Población elegible de duración |
| Importe por milla | USD 7,3220 | Población común importe/distancia positiva |
| Propinas de tarjeta | USD 9.668.448,37 | Cobertura registrada de tarjeta |
| Tasa propina/tarifa tarjeta | 22,4722 % | No porcentaje de todos los pagos |

Auditoría de enero conserva total firmado USD 79.411.248,85. Su diferencia con USD 80.304.521,64 resulta de la población monetaria y tratamiento de negativos, no de una conclusión de rentabilidad ni una conciliación fallida.

## R.3 Análisis, IA y rendimiento

Enero: 580.320 evaluaciones = 65.485 normales + 1.793 anómalas + 513.042 no evaluables. Solo 67.278 fueron evaluables; «no evaluable» no significa normal. Febrero fue cargado, pero su análisis real no fue solicitado en la ampliación documentada. El chat informa esa diferencia.

Las siete explicaciones de alertas reales y la única consulta chat real son evidencias distintas; no se suman como ocho alertas explicadas. La consulta chat correcta prueba conectividad y selección de un hecho. La revisión semántica de explicaciones no equivale a validación causal por expertos de transporte.

Rendimiento documentado: refresh HTML/API del mes en 1,308 s en una medición; reproducción de flags del detector en 16,443 s, CPU 15,109 s y RSS muestreado 97,74 MiB. La persistencia histórica del análisis registró 228,191 s. Son procesos distintos: no deben compararse como la misma prueba ni sumarse. El equipo de referencia no representa un SLA para múltiples usuarios.

## R.4 Cinco criterios de éxito y balance

La siguiente síntesis agrupa criterios ya presentes en intent/spec/plan antes del cierre; no declara que un protocolo de cinco criterios con esta misma redacción haya sido firmado antes de construir.

| Criterio / antecedente | Umbral verificable | Resultado |
| --- | --- | --- |
| Ingesta y conciliación; CA-001/002 | Mes completo y 100 % de filas contabilizadas | Cumplido en evidencia de enero/febrero |
| Reejecución; CA-003/004 | Repetición sin duplicar hechos, publicación ni alertas equivalentes | Cumplido en suites de idempotencia/rollback |
| Indicadores; CA-005 y PR-015/016 | Coincidir con controles bajo mismo filtro y tolerancia definida | Cumplido en oráculo y conciliaciones; DAX nativo separado |
| Detección y explicación; CA-007/008 | Tres reglas, estados normales/no evaluables y evidencia en alertas | Cumplido en pruebas; efectividad real de detección no cuantificada |
| Operación reproducible; CA-009/011 | Servicios, persistencia, migraciones y recuperación de prueba | Cumplido en POC local; no SLA productivo ni UAT externa |

La cobertura de esos criterios no elimina las brechas de la consigna: tercera fuente, refresco automático desatendido y prueba con usuarios finales. Los ejemplos del profesor «menos de 5 s» y «tres preguntas en 2 min» no se convierten retroactivamente en metas aprobadas; solo se dispone de una medición puntual de respuesta y de un plan UAT futuro.

# Lecciones aprendidas y correcciones integradas

1. **Definir la población antes del número.** Recibidos, aceptados, observados e importe elegible deben conservar su denominador. Las sumas firmadas y las de negocio son válidas para fines distintos.
2. **No borrar para limpiar.** La elegibilidad y la incidencia trazable permiten revisar un rechazo; eliminar originales impediría auditoría y reproducción.
3. **Un mes nuevo no es un esquema nuevo.** La ampliación multimes validó calendario/bisiestos y aislamiento; columnas nuevas siguen necesitando contrato.
4. **Una referencia insuficiente es un resultado.** La alta cantidad no_evaluable evita prometer cobertura o precisión inexistentes. No debe maquillarse como normalidad.
5. **Separar detección e interpretación.** Python/SQL fijan métricas y severidad; Azure explica o selecciona evidencia bajo límites explícitos.
6. **Probar la imagen instalada, no solo el repositorio.** El primer intento chat detectó una ruta de modelos válida en desarrollo pero incorrecta dentro del contenedor; la ruta explícita y la regresión corrigieron el problema antes de la llamada real.
7. **La reejecución también tiene costo externo.** La reserva antes del proveedor y la idempotencia evitan llamadas repetidas después de una interrupción; puede quedar una respuesta pendiente que debe tratarse explícitamente.
8. **La UI necesita pruebas reales.** Edge detectó desbordamiento móvil y caracteres incorrectos durante la integración; se corrigieron antes del cierre. La inspección de código por sí sola no habría acreditado la experiencia.
9. **Documentar el cambio de herramienta.** HTML entregado y DAX probado no deben presentarse como un PBIP terminado. Mantener esa distinción mejora la defensa académica.
10. **La POC no es un servicio a tres años.** Soporte, presupuesto, licencias, identidad, respaldo externo y UAT necesitan asignación y medición. La documentación propone ese tránsito sin inventar un despliegue empresarial.
11. **Las pruebas no acreditan una cronología inexistente.** Se pueden demostrar regresiones y resultados de ciclos orientados a TDD; la cobertura total no prueba por sí sola test-first en cada tarea.
12. **La rúbrica debe contrastarse al inicio y al cierre.** El volumen supera el mínimo, pero eso no sustituye una tercera fuente independiente ni refresco desatendido. Presentar la brecha evita confundir éxito técnico con aceptación externa.

# Evidencia, referencias y anexos

## Fuentes internas verificadas

| Fuente | Qué sustenta |
| --- | --- |
| intent.md, spec.md, plan.md | Objetivos, contrato 5.3.0, tareas y límites |
| docs/adr/0001–0015 | Decisiones SQL, Docker, calidad, modelo, migraciones, HTML, multimes y chat |
| docs/evidence/final/delivery.json | Conciliación y detector de enero |
| docs/evidence/bi/refresh.json, dax.json | KPI, filtros, refresh puntual y DAX nativo |
| docs/evidence/T-086/real-month.json, validation.json | Febrero, aislamiento mensual y 350 unitarias en ese corte |
| docs/evidence/T-087/unit.json, integration.json, browser.json, runtime.json, live.json | 374 unitarias, SQL/chat, Edge, imágenes y una consulta Azure real |
| docs/evidence/final/restore.json | Restauración sintética con checksum y CHECKDB |
| docs/benchmark.md, docs/ai-review.md | Rendimiento medido y siete explicaciones reales revisadas |
| sql/03_gold.sql, sql/migrations, src | Implementación consultada, no solo planificación |
| Documento del profesor, archivo suministrado | Cinco fases, E4 PDF, E7 anexo y mínimos de la POC |

Los reportes históricos acreditan su versión/commit de origen; no se afirma que se reejecutaron todos con la versión actual. T-088 registra hashes y formatos de esta documentación. El manual E7 se adjunta íntegro en la versión final Word/PDF y se entrega también por separado. La fuente NotebookLM incluye contenido autocontenido para preparar el pitch de 15 minutos y 5 minutos de preguntas, sin credenciales ni viajes individuales.

## Anexo de brechas para la entrega académica

Antes de afirmar cumplimiento integral: acordar con el profesor el tratamiento de la tercera fuente; implementar/acreditar refresco desatendido si se exige literalmente; ejecutar UAT; validar condiciones de reutilización/licencias para el destino final; asignar responsables nominales; cotizar TCO; medir recuperación y formalizar seguridad de un despliegue compartido. No se solicita ni se ejecuta aquí ninguna de esas ampliaciones técnicas.

---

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
