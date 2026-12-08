# Intent — Transit BI

**Estado:** entrega académica verificada; visualización principal HTML autorizada y modelo/DAX conservados.
**Metodología:** Spec-Driven Development (SDD).  
**Referencia:** `docs/architecture/Arquitectura Proyecto.jpeg`.  
**Fuente inicial disponible:** `data/raw/yellow_tripdata_2024-01.parquet`.

La entrega visual principal son dos dashboards HTML sobre Gold/API, por decisión del usuario; Power BI mantiene el modelo, consultas M y DAX. El reporte PBIP nativo no forma parte de esta entrega visual. Decisión: [ADR-0013](docs/adr/0013-html-primary-bi.md).

Ampliación T-086 autorizada: incorporar cualquier período mensual válido con esquema Yellow Taxi compatible, conservando snapshots e historial. Enero sigue como baseline y febrero como validación inicial; no se limita la implementación a esos meses.

Ampliación T-087 autorizada (2026-12-08): añadir al HTML un asistente Azure para preguntas independientes sobre los indicadores, rankings, calidad y alertas del snapshot y filtros seleccionados. Sus respuestas citarán hechos calculados por el servidor. No ejecutará SQL generado, modificará datos ni confirmará causalidad. El chat tendrá activación y presupuesto separados de las explicaciones de alertas existentes.

## 1. Contexto y justificación del proyecto

Transit BI es una plataforma analítica para estudiar el comportamiento del transporte de taxis de Nueva York mediante datos de viajes de la NYC Taxi & Limousine Commission (TLC). Su finalidad es identificar patrones de movilidad, evaluar indicadores económicos y operativos, detectar comportamientos atípicos y generar alertas explicadas por un agente de inteligencia artificial.

El proyecto responde a la necesidad de transformar registros de viajes en información consistente, trazable y comprensible para apoyar decisiones. Como proyecto final académico, permitirá demostrar un flujo completo desde la ingesta hasta la visualización y la interpretación asistida por IA.

La arquitectura de referencia contempla:

- Desarrollo en Visual Studio Code con asistencia de GitHub Copilot Agents y metodología SDD.
- Versionamiento y automatización de verificaciones mediante GitHub y GitHub Actions.
- Ingesta de archivos Parquet y CSV con Python y una API basada en FastAPI.
- Servicios de procesamiento y almacenamiento ejecutados con Docker Compose.
- Una capa **Bronze** en SQL Server para conservar los datos de origen y su trazabilidad.
- Una capa **Silver** para validación, limpieza y estandarización.
- Una capa **Gold** con hechos, dimensiones y vistas analíticas.
- Dashboards estratégicos y operativos en Power BI.
- Un agente de IA para explicar anomalías, apoyar el monitoreo y emitir alertas de nivel 1 (N1).

En SDD, este documento establece el propósito, los resultados esperados y los límites del producto. Las especificaciones posteriores deberán convertir esta intención en requisitos verificables; el plan definirá las tareas de implementación. Las decisiones técnicas detalladas y los contratos de datos se resolverán en esas etapas.

## 2. Problema de negocio

Los registros de viajes, por sí solos, no permiten responder de manera inmediata y confiable cómo cambia la demanda observada, qué zonas concentran actividad, cómo evolucionan los importes cobrados o qué comportamientos requieren revisión.

Sin una plataforma integrada, el análisis depende de tareas manuales, criterios de limpieza dispersos y cálculos que pueden variar entre consultas o reportes. Esto dificulta comparar resultados, reconocer problemas de calidad y distinguir variaciones habituales de posibles anomalías.

El problema que aborda Transit BI es la falta de un proceso reproducible que convierta los datos disponibles en indicadores compartidos, visualizaciones útiles y alertas con evidencia suficiente para orientar la revisión de un analista.

Se entiende por **demanda observada** el volumen de viajes registrados. No equivale a la demanda total de transporte ni permite medir solicitudes no atendidas.

## 3. Objetivo general y objetivos específicos

### Objetivo general

Construir una plataforma analítica reproducible que integre, transforme y presente datos de taxis de Nueva York para analizar patrones de movilidad, evaluar el desempeño económico y operativo observable y detectar anomalías mediante indicadores, dashboards y un agente de IA que genere alertas explicables.

### Objetivos específicos

1. Implementar una ingesta por lotes con identificación de la fuente, el período y el resultado de cada ejecución.
2. Conservar los datos originales y aplicar reglas documentadas de calidad, limpieza y estandarización.
3. Construir un modelo dimensional que permita analizar los viajes por tiempo, zona de origen y destino y otras categorías disponibles y validadas.
4. Definir indicadores económicos y operativos con fórmulas, unidades, filtros y tratamientos de excepciones comunes.
5. Crear dashboards estratégicos y operativos en Power BI conectados a la capa Gold.
6. Detectar comportamientos atípicos mediante reglas y comparaciones estadísticas reproducibles.
7. Incorporar un agente de IA que explique los hallazgos y genere alertas N1 sustentadas en los resultados calculados.
8. Mantener trazabilidad entre intención, especificaciones, implementación y evidencia de validación mediante SDD y control de versiones.

## 4. Usuarios de la solución

| Usuario | Necesidad principal | Uso esperado |
| --- | --- | --- |
| Analista de movilidad | Identificar concentraciones y variaciones de viajes | Explorar períodos, zonas y recorridos origen-destino |
| Analista de negocio | Examinar indicadores económicos y operativos | Comparar volúmenes, importes, distancias y duraciones |
| Responsable de operaciones | Priorizar comportamientos que merecen revisión | Consultar el dashboard operativo y las alertas N1 |
| Responsable de datos | Verificar integridad y actualización | Revisar ejecuciones, reglas de calidad y registros excluidos |
| Equipo académico y evaluador | Comprobar el cumplimiento del proyecto | Revisar especificaciones, demostración y resultados reproducibles |

Estos perfiles representan usuarios objetivo; no implican que exista una organización operadora o un despliegue productivo comprometido.

## 5. Alcance y exclusiones

### Alcance

- Procesamiento por lotes de datos históricos de viajes de taxis amarillos, comenzando con enero de 2024, según el archivo disponible en el proyecto.
- Incorporación del catálogo de zonas necesario para interpretar los identificadores geográficos, con fuente y versión documentadas.
- Ingesta inicial de Parquet y uso de CSV para catálogos auxiliares cuando corresponda.
- Almacenamiento y transformación en las capas Bronze, Silver y Gold de SQL Server.
- Controles de campos obligatorios, fechas, coherencia de duración y distancia, importes, referencias geográficas y posibles duplicados, según el esquema efectivamente encontrado.
- Registro de datos aceptados, observados y rechazados, con causas de tratamiento. Los valores atípicos no se eliminarán automáticamente por ser inusuales.
- Análisis temporal, geográfico, económico y operativo de los viajes válidos para cada indicador.
- Dos dashboards de Power BI: uno estratégico y otro operativo.
- Detección de anomalías en agregaciones temporales y geográficas y generación de alertas N1 después del procesamiento.
- Documentación y verificaciones automatizadas de los componentes desarrollados.

### Exclusiones

- Captura de ubicación GPS, despacho de taxis o seguimiento de vehículos en tiempo real.
- Optimización automática de rutas, asignación de conductores o modificación de tarifas.
- Cálculo de utilidad neta, rentabilidad real o costos operativos sin fuentes adicionales que los sustenten.
- Medición de ocupación de la flota, tiempos sin pasajeros o demanda no atendida sin datos suficientes.
- Identificación de pasajeros o conductores y análisis de información personal.
- Confirmación automática de fraude o de causas de una anomalía.
- Acciones correctivas autónomas, envío de mensajes externos o integraciones con sistemas operativos de terceros.
- Predicción avanzada, análisis causal y entrenamiento de modelos propios de lenguaje.
- Cobertura inicial de otros servicios de taxi, períodos extensos o datos externos de clima y eventos.
- Infraestructura productiva de alta disponibilidad y operación continua con acuerdos de servicio.

## 6. Preguntas de negocio

1. ¿Cómo se distribuye el volumen de viajes registrados por día, día de la semana y hora?
2. ¿Qué zonas concentran más inicios y finales de viaje y cuáles son los pares origen-destino más frecuentes?
3. ¿Cómo varían la distancia y la duración de los viajes según el período y la zona?
4. ¿Cuál es el importe total registrado y cómo cambian el importe promedio por viaje y el importe por unidad de distancia?
5. ¿Cómo se distribuyen los métodos de pago y las propinas registradas, cuando los campos disponibles permiten un análisis comparable?
6. ¿Qué segmentos presentan variaciones atípicas en volumen, importes, distancia o duración frente a una referencia comparable?
7. ¿Qué proporción de los datos presenta problemas de calidad y cómo afecta la interpretación de los indicadores?
8. ¿Qué alertas requieren revisión, qué evidencia las sustenta y qué comprobaciones propone el agente?

Las comparaciones se limitarán al período disponible. Un solo mes no permitirá establecer estacionalidad anual ni generalizar conclusiones a todo el sistema de transporte.

## 7. Indicadores de éxito

### Indicadores analíticos del producto

| Indicador | Definición de negocio inicial |
| --- | --- |
| Viajes registrados y viajes válidos | Conteos de registros recibidos y de viajes que cumplen las reglas aplicables, presentados por separado |
| Importe total registrado | Suma del importe total informado para los viajes elegibles; no representa utilidad ni ingreso neto del conductor |
| Importe promedio por viaje | Importe total registrado dividido entre el número de viajes elegibles para ese cálculo |
| Distancia promedio | Suma de distancias válidas dividida entre el número de viajes con distancia válida |
| Duración promedio | Suma de diferencias válidas entre fin e inicio dividida entre el número de viajes con duración válida |
| Importe por unidad de distancia | Suma de importes elegibles dividida entre la suma de sus distancias positivas, indicando la unidad |
| Participación por zona o período | Viajes del segmento divididos entre los viajes del universo filtrado |
| Tasa de observaciones de calidad | Registros con al menos una observación divididos entre registros recibidos, sin contar un registro varias veces |
| Alertas por categoría y severidad | Conteo de alertas emitidas según las reglas documentadas y el segmento evaluado |

Cada indicador deberá especificar su población elegible, moneda o unidad, tratamiento de nulos, ceros, valores negativos y registros observados. Las propinas registradas solo se interpretarán dentro de la cobertura que permita la fuente.

### Criterios de éxito del MVP

Las siguientes son metas de aceptación propuestas, no resultados ya alcanzados:

| Criterio | Meta verificable | Evidencia esperada |
| --- | --- | --- |
| Trazabilidad de ingesta | El 100 % de los lotes tiene fuente, período, estado y conteos registrados | Bitácora de ejecución |
| Conciliación de registros | Cada registro recibido queda contabilizado como aceptado o rechazado; las observaciones de calidad se registran aparte | Reporte de conciliación por lote |
| Reejecución segura | Reprocesar el mismo lote no duplica viajes ni alertas equivalentes | Comparación antes y después de la reejecución |
| Consistencia de indicadores | Los indicadores publicados coinciden con consultas de referencia bajo los mismos filtros, con tolerancias de redondeo documentadas | Validación entre SQL y Power BI |
| Cobertura funcional | Las ocho preguntas de negocio tienen una respuesta demostrable o una limitación de datos explícita | Recorrido de demostración |
| Detección de anomalías | Al menos tres reglas documentadas detectan casos controlados y contemplan casos normales | Casos de validación separados de los datos de origen |
| Alertas explicables | El 100 % incluye período, segmento, métrica, valor observado, referencia, regla y severidad; la explicación distingue evidencia de hipótesis | Registro de alertas y revisión de ejemplos |
| Reproducibilidad | Una ejecución desde el entorno documentado completa el flujo del período inicial y permite actualizar los dashboards | Guía de ejecución y evidencia de la demostración |

El tiempo de procesamiento y de respuesta se medirá en el equipo de referencia. Los umbrales de rendimiento se fijarán en la especificación después de caracterizar el volumen y los recursos disponibles.

## 8. Restricciones y riesgos

### Restricciones

- El alcance debe ajustarse al calendario académico, a los recursos del equipo local y al volumen del archivo inicial.
- La solución seguirá la arquitectura propuesta: Python, FastAPI, SQL Server, Docker Compose, Power BI y GitHub Actions, sujeto a compatibilidad y disponibilidad verificadas durante la especificación.
- El entorno de servicios deberá poder levantarse con Docker Compose; Power BI y las herramientas de desarrollo se ejecutarán según sus requisitos propios.
- La disponibilidad, licencia y conectividad de SQL Server, Power BI y el proveedor de IA deberán verificarse antes de depender de funcionalidades concretas.
- El agente utilizará resultados analíticos y contexto controlado; las credenciales se mantendrán fuera del repositorio.
- Las reglas de calidad, las unidades, el tratamiento horario y los umbrales de anomalía deberán quedar explícitos y versionados.
- Las alertas se producirán al ejecutar el análisis por lotes. El MVP no promete monitoreo continuo.

### Riesgos y respuesta prevista

| Riesgo | Efecto posible | Respuesta prevista |
| --- | --- | --- |
| Datos incompletos, inconsistentes o con cambios de esquema | Indicadores sesgados o fallos de procesamiento | Validar el esquema, conservar el origen y reportar calidad y exclusiones |
| Recursos locales insuficientes | Procesamientos lentos o fallos de memoria y almacenamiento | Procesar por lotes y ajustar consultas; cualquier muestra de desarrollo deberá identificarse |
| Historia insuficiente para construir referencias | Confundir fluctuaciones normales con anomalías | Comparar segmentos equivalentes, exigir soporte mínimo y declarar referencias insuficientes |
| Falsos positivos o anomalías no detectadas | Alertas poco útiles | Usar reglas transparentes, casos controlados y revisión humana; no afirmar precisión estadística sin etiquetas |
| Explicaciones incorrectas del agente | Interpretaciones o recomendaciones sin sustento | Restringir el contexto a evidencia calculada y distinguir hipótesis de hechos |
| Indisponibilidad o costo del servicio de IA | Interrupción de las explicaciones | Conservar detecciones y alertas estructuradas y registrar el fallo para reintentar |
| Interpretación errónea de importes o propinas | Conclusiones económicas inválidas | Documentar cobertura, población elegible y diferencia entre importes registrados y rentabilidad |
| Ampliación del alcance | Incumplimiento del plazo académico | Priorizar el MVP y registrar ampliaciones como trabajo posterior |

## 9. Definición del producto mínimo viable (MVP)

El MVP será una versión ejecutable que procese los viajes de taxis amarillos de enero de 2024, publique indicadores consistentes en Power BI y permita revisar anomalías mediante alertas explicadas por un agente de IA.

### Capacidades mínimas

1. **Ingesta:** cargar el archivo inicial mediante un proceso Python, con un punto de entrada en FastAPI para iniciar el procesamiento y consultar su estado, e identificar inequívocamente cada lote.
2. **Bronze:** conservar los registros de origen y los metadatos necesarios para rastrear cada carga, manteniendo el archivo original como referencia.
3. **Silver:** validar y estandarizar los datos; registrar rechazos y observaciones con sus causas, sin perder trazabilidad.
4. **Gold:** disponer de un hecho de viajes y dimensiones de fecha, hora y zona, con otras categorías únicamente cuando estén disponibles y validadas; publicar vistas para los indicadores acordados.
5. **Dashboard estratégico:** mostrar volumen, importes, distancia y duración, con tendencias dentro del mes y filtros temporales y geográficos.
6. **Dashboard operativo:** mostrar distribución horaria y geográfica, calidad de datos y resumen de anomalías y alertas.
7. **Detección:** implementar al menos tres reglas sobre volumen de viajes, importe promedio y duración promedio en segmentos comparables. La granularidad, el soporte mínimo y los umbrales se definirán en la especificación; una referencia insuficiente no se tratará como anomalía.
8. **Agente de IA:** interpretar las detecciones y generar una explicación en español con evidencia, posibles hipótesis y comprobaciones sugeridas. La detección y la severidad procederán de reglas reproducibles; el agente no inventará valores ni confirmará causas.
9. **Alertas N1:** guardar y permitir consultar alertas con identificador, ejecución, período, segmento, métrica, referencia, desviación, regla, severidad y explicación. N1 significa una primera señal para revisión humana, sin intervención automática.
10. **Entrega reproducible:** incluir configuración de servicios, instrucciones de ejecución, gestión de secretos y verificaciones automatizadas mediante GitHub Actions. Las credenciales de desarrollo no serán necesarias para verificaciones con casos controlados.

### Condición de finalización

El MVP se considerará completo cuando el período inicial recorra las tres capas, los dos dashboards puedan actualizarse desde Gold, las reglas hayan sido verificadas con casos normales y anómalos controlados, y el agente produzca alertas explicables consultables. También deberán cumplirse los criterios de éxito definidos en este documento y quedar registradas las limitaciones de datos y de operación.

La existencia de anomalías reales en enero de 2024 no será una condición de aceptación: la capacidad de detección se demostrará con casos controlados sin alterar los archivos originales.

### Evolución posterior

Después de validar el MVP podrán evaluarse múltiples meses y tipos de servicio, referencias históricas más robustas, predicción de demanda, fuentes externas, notificaciones por canales adicionales y despliegue en infraestructura remota. Cada ampliación requerirá actualizar la intención y sus especificaciones antes de implementarse.
