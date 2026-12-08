# Matriz conciliada de trazabilidad — TRANSIT BI

Corte documental: 2026-12-02. Contrato **spec.md 5.2.0**; plan **5.2.0**. Inventario: **188 requisitos/criterios/pruebas + 6 decisiones = 194 IDs**, enlazados a **85 tareas**. La cobertura de relaciones es documental; no significa que los requisitos estén implementados o aceptados.

Estado de tareas: **0 en curso, 0 pendientes, 0 bloqueada, 86 terminadas**. Once CA acreditados para contrato 5.1; CA-010 conserva un riesgo aceptado explícito. Se preservan IDs, dependencias y evidencias históricas; las decisiones contractuales aprobadas constan en ADR.

- [Desglose por las 85 tareas](task-reconciliation.md): verificado, faltante, dependencias y criterio de salida.
- [Registro estructurado](task-status.csv): una fila por tarea, con alcances y tipo de evidencia.
- [Matriz detallada](traceability.csv): una fila por relación requisito–tarea; objetivo, artefactos previstos/reales, prueba prevista, evidencia y límites.
- [Conciliación y verificaciones](evidence/reconciliation/README.md): comando, versiones, hashes y limitaciones.

Las pruebas PR de la matriz son **previstas**; su asociación no acredita su ejecución completa. La evidencia puede respaldar una parte del requisito aunque otra parte de la misma tarea siga pendiente. `parcial` nunca equivale a requisito aceptado. `sin_evidencia_funcional` permite que exista diseño o un placeholder sin considerarlo implementación.

## Estado verificable de la solución

| Componente | Evidencia disponible | Falta para el alcance contractual |
| --- | --- | --- |
| Python / SQL Docker | Python 3.14.7, ODBC, SQL Server 2022, imágenes y V001–V015 comprobados | Benchmark/restore/reinicio verificados; límites del equipo documentados |
| Bronze | 2964624 filas, UUID/manifiestos/checkpoints/hash, descarga oficial contrastada | Sin trabajo pendiente en alcance; originales conservados |
| Silver | 2964624 conservadas, 2963720 aceptadas, 904 rechazadas; DQ/incidencias y compuerta exacta verificados | HTML/DAX y aceptación 5.1 acreditados |
| Gold | Seis dimensiones, 2963720 hechos, snapshots/calidad y publicación transaccional operativos | Modelo y dos dashboards HTML verificados |
| Vistas / auditoría | 04/05 completos y oráculo SQL/JSON/filtros verificados | DAX nativo/SQL/API/HTML conciliados |
| Power BI | Cuenta SELECT y conexión nativa confirmadas por usuario | PBIP nativo fuera de entrega; HTML principal autorizado y DAX conservado |
| Agentes de desarrollo | Ocho perfiles comprobados estáticamente | Prueba de selección/comportamiento en Copilot; no son el agente analítico del producto |
| API / worker / detector / IA / CI | API autenticada/worker real, tres detectores retrospectivos y alertas deterministas con pruebas SQL | Integración real existente y presupuesto simulado acreditados; riesgo de clave aceptado; CI SQL verde |

## Correcciones documentales y límites

- El catálogo estuvo vacío al validar Bronze; después se cargaron 265 zonas y se contrastaron en Gold. La carga ya no está pendiente en la implementación local.
- Los informes iniciales de Silver/Gold no ejecutaban fases posteriores: son registros históricos, no el estado vigente. Vistas y 05 sí se ejecutaron en la fase posterior.
- Desktop ya abrió el Navegador y mostró tablas según confirmación del usuario. Esto resuelve la conectividad; no demuestra refresh, importación ni relaciones.
- La tasa observada 0,030493 % no prueba los casos exactos 5 %/>5 % de la compuerta de publicación.
- Los importes firmados de vistas/medidas iniciales no acreditan los KPI económicos filtrados ni PR-015.
- Los hashes históricos se conservan. Cuando T-006 reformatea nueve archivos o explicita imports, legacy-equivalence.json vincula hashes antes/después y AST normalizado con el commit baseline; no se afirma que esos bytes fueron revalidados sobre SQL. Las diferencias históricas de spec.md son versiones documentales distintas.

## Discrepancias resueltas por decisión humana

| Referencia | Diferencia observada | Tratamiento en esta conciliación |
| --- | --- | --- |
| T-043 frente a DW-011/DW-014 | La tarea decía miembro 0 para fecha inválida; el contrato actual exige fecha/hora ausente y zona -1 | Se corrige la tarea para reflejar el contrato vigente, sin alterar reglas ni crear miembros |
| AN-002 frente a T-054/DW-008 | AN-002 excluye zona 0; T-054 y el núcleo dimensional usan desconocida -1 | ADR-0008 aprobado: -1 técnico se excluye del detector y se puede consultar su cobertura; conservar LocationID del CSV |
| PR-015 frente a DQ-005 | Oráculo incluye una tupla aceptada con distancia NULL; Silver rechaza esa distancia | ADR-0008 aprobado: fixture semántico aislado, sin pasar por Silver; DQ-005 continúa rechazando distancia NULL |

## Catálogo de evidencias

Comandos históricos y entradas constan en los informes enlazados; no fueron ejecutados de nuevo. `R` es la validación documental de esta conciliación.

| Clave | Tipo | Alcance limitado | Resultado / comando y contexto |
| --- | --- | --- | --- |
| ENV | histórica local | Importaciones, pip check y lectura de 1024 filas; Python 3.14.7 y tres dependencias Windows | [Resultado](environment/python-validation.json); [pasos/contexto](environment/README.md) |
| SQL | histórica SQL real | Versión SQL Server Docker y conexión cifrada ODBC con transit_app; sin sysadmin | [Resultado](environment/sql-connection-validation.json); [pasos/contexto](environment/README.md) |
| B | histórica SQL real | 18 controles; 2964624 filas, PK/FK, fuente/hash y 8 posiciones por 19 campos; reingesta secuencial sin nuevas filas | [Resultado](evidence/bronze/validation.json); [pasos/contexto](evidence/bronze/README.md) |
| S | histórica SQL real | 19 controles; 2964624 filas = 2963720 elegibles + 904 rechazadas; conversiones, flags y trazabilidad sin diferencias | [Resultado](evidence/silver/validation.json); [pasos/contexto](evidence/silver/README.md) |
| ST | histórica SQL sintética | 34 casos de políticas Silver, límites, multicausa, signo/overflow y conservación/reproceso sin DELETE | [Resultado](evidence/silver/rule-tests.json); [pasos/contexto](evidence/silver/README.md) |
| G | histórica SQL real | 23 controles; 2963720 hechos, seis dimensiones, nueve FKs dimensionales y FK Bronze; reproceso con mismas medidas/claves | [Resultado](evidence/gold/validation.json); [pasos/contexto](evidence/gold/README.md) |
| GT | histórica SQL sintética | 20 controles sobre 38 filas: 26 elegibles, códigos desconocidos, DATEFIRST/idioma, reproceso y rollback tras fallo | [Resultado](evidence/gold/rule-tests.json); [pasos/contexto](evidence/gold/README.md) |
| Z | histórica SQL real | CSV de 265 zonas incorporado por INSERT sin pérdidas; hash de fuente y catálogo contrastados después en G | [Resultado](evidence/gold/bootstrap.json); [pasos/contexto](evidence/gold/README.md) |
| V | histórica SQL real | 25 controles; 04/05 completos, cuatro vistas, nueve comparaciones por fila sin diferencias y grupos/rollups/promedios conciliados | [Resultado](evidence/views/validation.json); [pasos/contexto](evidence/views/README.md) |
| VT | histórica SQL sintética | 21 controles con 42 filas, dos archivos: pipeline vacío/incompleto, auditoría obsoleta, errores compensados y agregación | [Resultado](evidence/views/control-tests.json); [pasos/contexto](evidence/views/README.md) |
| P | histórica SQL real | transit_powerbi con SELECT en hecho, seis dimensiones y cuatro vistas; sin DML/DDL/administración/ejecución ETL | [Resultado](environment/powerbi-connection.json); [pasos/contexto](../powerbi/README.md) |
| PU | confirmación humana y diagnóstico TCP | Usuario confirmó Navegador abierto y tablas visibles en Desktop con tcp:127.0.0.1,14330; no prueba importación/refresh | [Resultado](environment/powerbi-tcp-diagnostic.json); [pasos/contexto](../powerbi/README.md) |
| A | histórica estática | Ocho perfiles, cabeceras y enlaces comprobados; selección/ejecución en Copilot pendiente | [Resultado](evidence/agent-profiles/validation.json); [pasos/contexto](../.github/agents/README.md) |
| R | actual estática documental | Inventarios, trazabilidad, enlaces, hashes y coherencia de estados; sin ejecución funcional nueva | [Resultado](evidence/reconciliation/validation.json); [pasos/contexto](evidence/reconciliation/README.md) |
| C1 | actual documental | Base SDD revisada, 194 IDs y 85 tareas, ocho objetivos y grafo sin ciclos; decisiones humanas aplicadas | [Resultado](evidence/T-001/validation.json); [pasos/contexto](evidence/T-001/evidence.md) |
| C2 | actual local y metadatos GitHub confirmados | Estructura, plantilla PR, remoto privado, exclusiones y auditoría acotada; originales intactos | [Resultado](evidence/T-002/validation.json); [pasos/contexto](evidence/T-002/evidence.md) |
| C3 | actual Windows/entorno limpio | Lock con hashes, instalación offline, wheel e imports aislados; lint nuevo y 70 unitarias aprobadas; deuda legacy separada | [Resultado](evidence/T-003/validation.json); [pasos/contexto](evidence/T-003/evidence.md) |
| C4 | hardware/Docker y selección documentada | Inventario y Flyway 13.13.0 registrados; dependencia T-003 verificada y versiones ampliadas fijadas | [Resultado](evidence/T-004/validation.json); [pasos/contexto](evidence/T-004/evidence.md) |
| C5 | actual sintética unitaria | Fixtures de esquema/calidad/oráculo/anomalías/IA verificados; no ejecuta SQL ni detector/DAX/IA reales | [Resultado](evidence/T-005/validation.json); [pasos/contexto](evidence/T-005/evidence.md) |
| C6 | GitHub real y local | CI inicial verde en GitHub (run 46750060317, commit 701aeb5); lint/fixtures/build/secretos reales y verificación local posterior | [Resultado](evidence/T-006/validation.json); [pasos/contexto](evidence/T-006/evidence.md) |
| C7 | perfil real local y unitarias sintéticas | 2964624 filas/19 columnas en 297 bloques; tipos, nulos, rangos y códigos completos, hash conservado; procedencia local_unverified | [Resultado](evidence/T-007/validation.json); [pasos/contexto](evidence/T-007/evidence.md) |
| C8 | contratos reales y unitarias sintéticas | JSON Schema/versiones/URLs materializados; esquema real compatible y casos adversos aprobados; no CSV/API/registro SQL completos | [Resultado](evidence/T-008/validation.json); [pasos/contexto](evidence/T-008/evidence.md) |
| C9 | adquisición oficial real y unitarias sintéticas | CSV oficial de 265 zonas coincide por SHA-256 con original; contrato/unicidad, negativos y publicación sin sobrescritura probados | [Resultado](evidence/T-009/validation.json); [pasos/contexto](evidence/T-009/evidence.md) |
| C10 | fuente oficial 2024 retrospectiva y unitarias sintéticas | Cuatro catálogos congelados y todos los códigos contabilizados; proveedor 6 explícitamente desconocido; sin migración SQL | [Resultado](evidence/T-010/validation.json); [pasos/contexto](evidence/T-010/evidence.md) |
| C11 | SQL Server real, Linux/Compose y unitarias | Ejecutor Flyway 13.13.0, V001/esquemas y versiones/checksums; alteración rechazada por validate en SQL real. | [Resultado](evidence/T-011/validation.json); [pasos/contexto](evidence/T-011/evidence.md) |
| C12 | SQL Server real, Linux/Compose y unitarias | SQL Server cifrado/loopback con volumen; once migraciones desde vacío y repetidas; datos reales persistentes tras reinicio. | [Resultado](evidence/T-012/validation.json); [pasos/contexto](evidence/T-012/evidence.md) |
| C13 | SQL Server real, Linux/Compose y unitarias | Imágenes propias Python/ODBC y Flyway construidas y fijadas por ID/digest; imports, pip check y conexión Linux worker real aprobados. | [Resultado](evidence/T-013/validation.json); [pasos/contexto](evidence/T-013/evidence.md) |
| C14 | SQL Server real, Linux/Compose y unitarias | Identidades migrador/worker/API/BI separadas; DDL limitado a base para migrador, permisos de proceso/lectura y denegaciones SQL reales aprobados. | [Resultado](evidence/T-014/validation.json); [pasos/contexto](evidence/T-014/evidence.md) |
| C15 | SQL Server real, Linux/Compose y unitarias | SourceFile/Job/IngestionRun/Publication creados; hashes, clave idempotente, versión completada, lease y publicación activa única probados. | [Resultado](evidence/T-015/validation.json); [pasos/contexto](evidence/T-015/evidence.md) |
| C16 | SQL Server real, Linux/Compose y unitarias | Bronze canónico UUID/fila/hash/timestamp y catálogo por versión creados; FK, PK y unicidad probadas con SQL sintético revertido. | [Resultado](evidence/T-016/validation.json); [pasos/contexto](evidence/T-016/evidence.md) |
| C17 | SQL Server real, Linux/Compose y unitarias | Silver canónico formalizado desde fuente única; tipos DECIMAL(19,4)/timestamps locales y QualityIssue multicausa/única por fila-regla probados. | [Resultado](evidence/T-017/validation.json); [pasos/contexto](evidence/T-017/evidence.md) |
| C18 | SQL Server real, Linux/Compose y unitarias | Calendario continuo de 32 fechas hasta febrero y 24 horas; roles temporales, DATEFIRST/idioma y reproceso probados. | [Resultado](evidence/T-018/validation.json); [pasos/contexto](evidence/T-018/evidence.md) |
| C19 | SQL Server real, Linux/Compose y unitarias | Cuatro dimensiones auxiliares formalizadas; códigos codes-2024-v1 incorporados, -1 preservado, catálogo real de 265 zonas conservado y desconocidos probados. | [Resultado](evidence/T-019/validation.json); [pasos/contexto](evidence/T-019/evidence.md) |
| C20 | SQL Server real, Linux/Compose y unitarias | Hecho local conservado y complemento FactTripSnapshot con todas las medidas/flags/FKs e índice snapshot; FactQualityRow admite rechazos sin fecha/hora inventada. Granos/FKs probados. | [Resultado](evidence/T-020/validation.json); [pasos/contexto](evidence/T-020/evidence.md) |
| C21 | SQL Server real, Linux/Compose y unitarias | Análisis/evaluaciones/alertas/explicaciones separados; identidad única, contrato IA-012 determinista y estado de explicación independiente probados; worker sin UPDATE de evidencia. | [Resultado](evidence/T-021/validation.json); [pasos/contexto](evidence/T-021/evidence.md) |
| C22 | SQL Server real, Linux/Compose y unitarias | Cuatro servicios Compose declarados, dependencias por salud/migración y volúmenes separados; config y migrador real con todas las versiones aprobados. | [Resultado](evidence/T-022/validation.json); [pasos/contexto](evidence/T-022/evidence.md) |
| IQ | unitarias reales; sin SQL nuevo | 219 unitarias: entrada local, hashes, componentes, KPI y frontera de rechazo | [Resultado](evidence/ingestion-quality-progress.json); [pasos/contexto](evidence/ingestion-quality-progress.md) |
| C23 | SQL real/worker/mes completo y unitarias | Settings tipados, secretos enmascarados, límites y endpoint SQL local validados. | [Resultado](evidence/T-023/validation.json); [pasos/contexto](evidence/T-023/evidence.md) |
| C24 | SQL real/worker/mes completo y unitarias | JSON correlacionado por request/job/run, redacción y RSS nativo muestreado cada 50 ms; tiempos y filas por etapa verificados. | [Resultado](evidence/T-024/validation.json); [pasos/contexto](evidence/T-024/evidence.md) |
| C25 | SQL real/worker/mes completo y unitarias | API real en Compose, live 200 y ready 503 por base ausente/migración pendiente; recuperación a 200 con SQL real. | [Resultado](evidence/T-025/validation.json); [pasos/contexto](evidence/T-025/evidence.md) |
| C28 | SQL real/worker/mes completo y unitarias | Encolado idempotente y conflicto de cuerpo, dos consumidores con una reclamación, lease y heartbeat probados en SQL real. | [Resultado](evidence/T-028/validation.json); [pasos/contexto](evidence/T-028/evidence.md) |
| C29 | SQL real/worker/mes completo y unitarias | Worker real en Compose; despacho completo local a Gold, heartbeat 30 s/lease 120 s, recuperación y tres intentos, compuerta de arranque comprobados. | [Resultado](evidence/T-029/validation.json); [pasos/contexto](evidence/T-029/evidence.md) |
| C30 | SQL real/worker/mes completo y unitarias | Entrada local confinada por basename y procedencia local_unverified persistida por el worker; original conservado. | [Resultado](evidence/T-030/validation.json); [pasos/contexto](evidence/T-030/evidence.md) |
| C31 | SQL real/worker/mes completo y unitarias | Streaming HTTPS validado, redirecciones restringidas, límites/timeouts/reintentos y publicación atómica; descarga oficial real coincide con el original. | [Resultado](evidence/T-031/validation.json); [pasos/contexto](evidence/T-031/evidence.md) |
| C32 | SQL real/worker/mes completo y unitarias | Manifiesto/hash/esquema/filas y UUID persistidos; hash repetido reutiliza; período conflictivo lanza 409 tipificado o termina el trabajo failed/source_period_conflict sin publicar. | [Resultado](evidence/T-032/validation.json); [pasos/contexto](evidence/T-032/evidence.md) |
| C33 | SQL real/worker/mes completo y unitarias | Carga modular con checkpoint y hash, reinicio sin duplicar y lote acotado; fuente mensual completa comparada en las 19 columnas; catálogo de 265 zonas versionado. | [Resultado](evidence/T-033/validation.json); [pasos/contexto](evidence/T-033/evidence.md) |
| C34 | SQL real/worker/mes completo y unitarias | Hash canónico independiente de posición; grupos persistidos por archivo; las dos filas duplicadas reciben WARN y ninguna desaparece. | [Resultado](evidence/T-034/validation.json); [pasos/contexto](evidence/T-034/evidence.md) |
| C35 | SQL real/worker/mes completo y unitarias | Normalización modular de códigos, timestamps locales, DECIMAL(19,4), no finitos/fracciones/overflow y duración por límites de segundo probados. | [Resultado](evidence/T-035/validation.json); [pasos/contexto](evidence/T-035/evidence.md) |
| C36 | SQL real/worker/mes completo y unitarias | Reglas temporales integradas: fecha nula, fuera de mes, duración no positiva, 86400/>86400 y cruce a febrero; no DELETE persistente. | [Resultado](evidence/T-036/validation.json); [pasos/contexto](evidence/T-036/evidence.md) |
| C37 | SQL real/worker/mes completo y unitarias | Distancia NULL/negativa rechaza; cero/extrema, importes y pasajeros observan; signos pequeños sobreviven al redondeo y filas se conservan. | [Resultado](evidence/T-037/validation.json); [pasos/contexto](evidence/T-037/evidence.md) |
| C38 | SQL real/worker/mes completo y unitarias | Referencias a catálogos congelados, código original preservado, 264 distinto de -1 y desconocidos sin pérdida del viaje probados. | [Resultado](evidence/T-038/validation.json); [pasos/contexto](evidence/T-038/evidence.md) |
| C39 | SQL real/worker/mes completo y unitarias | Comprobación de componentes a USD 0,02 y no disponible si falta componente; predicados por KPI con NULL/rechazos/cero probados. | [Resultado](evidence/T-039/validation.json); [pasos/contexto](evidence/T-039/evidence.md) |
| C40 | SQL real/worker/mes completo y unitarias | Clasificador conectado a upsert Silver y QualityIssue única por fila/regla; multicausa, conteo distinto y triggers anti-DELETE probados. | [Resultado](evidence/T-040/validation.json); [pasos/contexto](evidence/T-040/evidence.md) |
| C41 | SQL real/worker/mes completo y unitarias | Compuerta exacta 5 %/>5 % en Python y SQL, failed/quality_gate_failed y diagnóstico persistidos; publicación anterior intacta. | [Resultado](evidence/T-041/validation.json); [pasos/contexto](evidence/T-041/evidence.md) |
| C42 | SQL real/worker/mes completo y unitarias | Dimensiones deterministas/catálogos conectados al pipeline; claves estables, febrero y desconocidos probados en ejecución y repetición. | [Resultado](evidence/T-042/validation.json); [pasos/contexto](evidence/T-042/evidence.md) |
| C43 | SQL real/worker/mes completo y unitarias | FactQualityRow recibe cada fila, incluso rechazos; fecha/hora ausente sin miembro inventado y ambas zonas conservadas; observado cuenta filas. | [Resultado](evidence/T-043/validation.json); [pasos/contexto](evidence/T-043/evidence.md) |
| C44 | SQL real/worker/mes completo y unitarias | Gold canónico invocado dentro de publicación; solo elegibles, medidas/flags y claves conservados; fixture y núcleo mensual verificados. | [Resultado](evidence/T-044/validation.json); [pasos/contexto](evidence/T-044/evidence.md) |
| C45 | SQL real/worker/mes completo y unitarias | Reemplazo Gold, snapshot de viajes/calidad y activación unidos transaccionalmente; repetición reutiliza y fallo tras DELETE restaura hechos y publicación. | [Resultado](evidence/T-045/validation.json); [pasos/contexto](evidence/T-045/evidence.md) |
| C46 | SQL real/worker/mes completo y unitarias | Cuatro vistas 04 y 05 completo revalidados: 25 controles reales, controles sintéticos históricos y ausencia de diferencias de valores/grupos. | [Resultado](evidence/T-046/validation.json); [pasos/contexto](evidence/T-046/evidence.md) |
| C47 | SQL real/worker/mes completo y unitarias | SQL independiente del oráculo 4/30/15/5÷3/25/5, filtros temporales/ambas zonas, participaciones, propinas, vacío y alertas sin multiplicación verificados. | [Resultado](evidence/T-047/validation.json); [pasos/contexto](evidence/T-047/evidence.md) |
| C26 | SQL real/ASGI/worker y unitarias | Bearer reader/operator independientes, comparación constante, 401/403 antes de procesar cuerpos y CORS deshabilitado verificados. | [Resultado](evidence/T-026/validation.json); [pasos/contexto](evidence/T-026/evidence.md) |
| C27 | SQL real/ASGI/worker y unitarias | Cuerpos/respuestas estrictos, enums/UUID, errores uniformes sin valores sensibles, 64 KiB, Idempotency-Key y cursor acotado por filtros probados. | [Resultado](evidence/T-027/validation.json); [pasos/contexto](evidence/T-027/evidence.md) |
| C48 | SQL real/ASGI/worker y unitarias | POST encola 202/Location; cuerpo canónico reutiliza trabajo; 409 por clave/cuerpo; completo retorna 200; conflicto de período falla asíncronamente sin cambiar publicación. | [Resultado](evidence/T-048/validation.json); [pasos/contexto](evidence/T-048/evidence.md) |
| C49 | SQL real/ASGI/worker y unitarias | GET de trabajo/run/calidad coincide con SQL, incluye intentos/fase/UUID/conteos; errores y recursos ausentes están sanitizados. | [Resultado](evidence/T-049/validation.json); [pasos/contexto](evidence/T-049/evidence.md) |
| C50 | SQL real/ASGI/worker y unitarias | Publicación ausente 404, activa retorna snapshot/versiones; fallo de análisis conserva la publicación y su consulta HTTP. | [Resultado](evidence/T-050/validation.json); [pasos/contexto](evidence/T-050/evidence.md) |
| C51 | SQL real/ASGI/worker y unitarias | Métricas por snapshot/rango exclusivo y ambas zonas, unidades y denominadores; SQL/JSON cotejados con PR-015, vacío/null e inyección/filtros inválidos probados. | [Resultado](evidence/T-051/validation.json); [pasos/contexto](evidence/T-051/evidence.md) |
| C52 | SQL real/ASGI/worker y unitarias | Contratos de datos positivos/negativos, autenticación, idempotencia, filtros y OpenAPI exportado con modelos/respuestas/ejemplos y todas las rutas funcionales protegidas. | [Resultado](evidence/T-052/validation.json); [pasos/contexto](evidence/T-052/evidence.md) |
| C53 | SQL real/ASGI/worker y unitarias | anomaly-v1 y esquema JSON estrictos exportados; umbrales/mínimos contractuales, modo retrospectivo y hash canónico sensible a parámetros probados. | [Resultado](evidence/T-053/validation.json); [pasos/contexto](evidence/T-053/evidence.md) |
| C54 | SQL real/ASGI/worker y unitarias | Grilla 31×24 por zona resuelta, cero solo con snapshot publicado, referencia de otras fechas/day_type y cobertura -1; soporte 5/6 probado. | [Resultado](evidence/T-054/validation.json); [pasos/contexto](evidence/T-054/evidence.md) |
| C55 | SQL real/ASGI/worker y unitarias | Mediana par/impar, MAD cero/positivo, score, referencia cero, puertas y severidad con fracciones exactas; cuantización solo después de decidir. | [Resultado](evidence/T-055/validation.json); [pasos/contexto](evidence/T-055/evidence.md) |
| C56 | SQL real/ASGI/worker y unitarias | Demanda 100→0 high, 100→110 normal, mínimo de mediana 20 y sin soporte mínimo observado; caída a cero persistida en SQL. | [Resultado](evidence/T-056/validation.json); [pasos/contexto](evidence/T-056/evidence.md) |
| C57 | SQL real/ASGI/worker y unitarias | Importe 20→30 medium con soporte 30; 29 no evaluable; SQL demuestra exclusión de importes negativos de suma/conteo. | [Resultado](evidence/T-057/validation.json); [pasos/contexto](evidence/T-057/evidence.md) |
| C58 | SQL real/ASGI/worker y unitarias | Duración en minutos 10→20 high, soporte mínimo y casos normales comprobados; promedio persistido concuerda con el fixture. | [Resultado](evidence/T-058/validation.json); [pasos/contexto](evidence/T-058/evidence.md) |
| C59 | SQL real/ASGI/worker y unitarias | 2232 evaluaciones: normales/anómalas/no evaluables; tres alertas únicas; reanálisis reutiliza, configuración separa identidad, fallo tras lote revierte todo y conserva snapshot. | [Resultado](evidence/T-059/validation.json); [pasos/contexto](evidence/T-059/evidence.md) |
| C60 | SQL real/ASGI/worker y unitarias | POST de análisis valida publicación/versión/permisos, encola 202, reutiliza por configuración y completa 200; GET expone configuración/hash, estados, conteos y cobertura. | [Resultado](evidence/T-060/validation.json); [pasos/contexto](evidence/T-060/evidence.md) |
| C61 | SQL real/ASGI/worker y unitarias | Lista/detalle con evidencia IA-012, filtros y keyset sin duplicados; múltiples explicaciones no multiplican alertas y se prefiere la válida sobre un fallo posterior. | [Resultado](evidence/T-061/validation.json); [pasos/contexto](evidence/T-061/evidence.md) |
| C62 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Paquete mínimo, esquema estricto, límites y referencias inventadas rechazadas; pruebas previas y revisión de las siete respuestas persistidas. | [Resultado](evidence/T-062/validation.json); [pasos/contexto](evidence/T-062/evidence.md) |
| C63 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Prompt español versionado, tratamiento de texto como datos, validación de prosa y referencias; salidas reales cotejadas con sus números deterministas. | [Resultado](evidence/T-063/validation.json); [pasos/contexto](evidence/T-063/evidence.md) |
| C64 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Azure Responses con modelo/configuración registrados, credenciales por entorno y límites; integración real histórica preservada. | [Resultado](evidence/T-064/validation.json); [pasos/contexto](evidence/T-064/evidence.md) |
| C65 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Adaptador y proveedor simulado, errores transitorios/autenticación, timeout/contexto/salida y esquema estricto; 330 unitarias de CI y siete respuestas reales ya existentes. | [Resultado](evidence/T-065/validation.json); [pasos/contexto](evidence/T-065/evidence.md) |
| C66 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | SQL real: 21 alertas sintéticas, 20 explicaciones iniciales y una pending_budget; orden prioritario estable; replay sin llamadas, caché sin duplicados y petición individual explícita. Contexto inválido y uso de respuestas rechazadas auditables. | [Resultado](evidence/T-066/validation.json); [pasos/contexto](evidence/T-066/evidence.md) |
| C67 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | POST de explicación estricto con prompt/modelo registrados, permisos, idempotencia, trabajo/worker y recuperación explícita; probado en SQL real y documentado en OpenAPI. | [Resultado](evidence/T-067/validation.json); [pasos/contexto](evidence/T-067/evidence.md) |
| C68 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Siete explicaciones reales persistidas, seis combinaciones regla/dirección, cotejo SQL/esquema/referencias; tres reglas y alza/caída cubiertas sin repetir llamadas. | [Resultado](evidence/T-068/validation.json); [pasos/contexto](evidence/T-068/evidence.md) |
| C69 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | HTML principal autorizado; Desktop y motor DAX disponibles; cuenta Power BI SELECT sin DML/db_owner; entorno y refresh documentados. | [Resultado](evidence/T-069/validation.json); [pasos/contexto](evidence/T-069/evidence.md) |
| C70 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Modelo BIM interpretado por TOM: diez tablas/catorce relaciones unidireccionales; consultas M con snapshot/análisis coherentes y refresh HTML/API real conciliado. | [Resultado](evidence/T-070/validation.json); [pasos/contexto](evidence/T-070/evidence.md) |
| C71 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Medidas core ejecutadas en motor DAX nativo con oráculo PR-015 y población vacía; conteos/poblaciones/importes y promedios conciliados con SQL/API. | [Resultado](evidence/T-071/validation.json); [pasos/contexto](evidence/T-071/evidence.md) |
| C72 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Razón de sumas, participaciones por contexto, distancia cero y propinas tarjeta comprobadas entre medidas nativas y oráculos SQL/API. | [Resultado](evidence/T-072/validation.json); [pasos/contexto](evidence/T-072/evidence.md) |
| C73 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Dos medidas de alertas verificadas en DAX, vista única por alerta con explicación válida preferida y presentación HTML completa de IA/plantilla. | [Resultado](evidence/T-073/validation.json); [pasos/contexto](evidence/T-073/evidence.md) |
| C74 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Dashboard estratégico real: seis KPIs, tendencia/hora, rankings origen/destino/rutas, pagos/propinas, filtros y exportación; escritorio/móvil revisados con Edge. | [Resultado](evidence/T-074/validation.json); [pasos/contexto](evidence/T-074/evidence.md) |
| C75 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Dashboard operativo con matriz día/hora, calidad global diferenciada, alertas por regla/severidad/estado y detalle real de hipótesis/comprobaciones/limitaciones. | [Resultado](evidence/T-075/validation.json); [pasos/contexto](evidence/T-075/evidence.md) |
| C76 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Diecisiete medidas DAX nativas, dieciséis controles SQL/refresh y revisión de navegador, fechas y ambas zonas; tolerancias y vacío conciliados. | [Resultado](evidence/T-076/validation.json); [pasos/contexto](evidence/T-076/evidence.md) |
| C77 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | CI vigente con SQL Server desde bases vacías, dieciocho migraciones, restricciones/FKs, compuerta 5 %/>5 % y contratos API completos incluido explicación simulada. | [Resultado](evidence/T-077/validation.json); [pasos/contexto](evidence/T-077/evidence.md) |
| C78 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Concurrencia, claim/lease/heartbeat, máximo de intentos, checkpoint/replay, rollback y reanálisis reproducibles en suites reales; publicación conservada al fallar. | [Resultado](evidence/T-078/validation.json); [pasos/contexto](evidence/T-078/evidence.md) |
| C79 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | CI/local sin secretos, control positivo activo, permisos/auth/rutas/SQL/límites y pruebas de contexto/prosa; consulta de dashboards sin llamadas ni exposición de tokens. | [Resultado](evidence/T-079/validation.json); [pasos/contexto](evidence/T-079/evidence.md) |
| C80 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | GitHub Actions verde: lint/330 unitarias/secretos/build; SQL Server real, migraciones, 21 alertas simuladas, backup/restore e imagen de aplicación. | [Resultado](evidence/T-080/validation.json); [pasos/contexto](evidence/T-080/evidence.md) |
| C81 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Runbook actualizado y restauración real a una base nueva con COPY_ONLY/CHECKSUM, DBCC CHECKDB e inventario/snapshots idénticos. | [Resultado](evidence/T-081/validation.json); [pasos/contexto](evidence/T-081/evidence.md) |
| C82 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Mes original completo ingerido/publicado, descarga oficial contrastada; 580320 evaluaciones persistidas reproducidas; tiempo/RSS/CPU/RAM/disco registrados y originales conservados. | [Resultado](evidence/T-082/validation.json); [pasos/contexto](evidence/T-082/evidence.md) |
| C83 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Recorrido: snapshot mensual coherente SQL/API/HTML, explicación real existente revisada en navegador; reinicio de SQL/API/worker con conteos, alertas y publicación persistentes. | [Resultado](evidence/T-083/validation.json); [pasos/contexto](evidence/T-083/evidence.md) |
| C84 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Ocho preguntas enlazadas a visual, filtro, respuesta y limitación con datos del snapshot real; guion de demostración actualizado. | [Resultado](evidence/T-084/validation.json); [pasos/contexto](evidence/T-084/evidence.md) |
| C85 | SQL/CI/UI/DAX real; simulated AI tests and persisted real AI | Auditoría de 194 IDs/85 tareas, dependencias, evidencias y once CA bajo contrato 5.1; acta y entregables con límites y riesgo aceptado explícitos. | [Resultado](evidence/T-085/validation.json); [pasos/contexto](evidence/T-085/evidence.md) |
| C86 | SQL real/multimes/API/UI | Período calendario genérico, DQ-003 mensual, manifiesto v2 y URL oficial, aislamiento de caché/snapshot y selector HTML. 350 unitarias, 39 controles SQL con detector 2032, febrero real conciliado, enero preservado y navegador real; 19 migraciones y CI verde. | [Resultado](evidence/T-086/validation.json); [pasos/contexto](evidence/T-086/evidence.md) |

## Cobertura del inventario

| Familia | IDs inventariados | IDs con tarea | Con evidencia de alcance parcial | Sin evidencia funcional específica |
| --- | --- | --- | --- | --- |
| SDD | 5 | 5 | 5 | 0 |
| RF | 11 | 11 | 11 | 0 |
| RNF | 8 | 8 | 8 | 0 |
| ARQ | 9 | 9 | 9 | 0 |
| DAT | 21 | 21 | 21 | 0 |
| DW | 18 | 18 | 18 | 0 |
| DQ | 16 | 16 | 16 | 0 |
| API | 22 | 22 | 22 | 0 |
| BI | 15 | 15 | 15 | 0 |
| AN | 14 | 14 | 14 | 0 |
| IA | 12 | 12 | 12 | 0 |
| SEG | 10 | 10 | 10 | 0 |
| PR | 16 | 16 | 16 | 0 |
| CA | 11 | 11 | 11 | 0 |
| DEC | 6 | 6 | 6 | 0 |

## Aceptación del MVP

### Actualización documental — T-088

OB-005/OB-008; RF-011, RNF-002, SDD-002/003/005, CA-005/009/011. Entrega según consigna suministrada: fuente NotebookLM autocontenida, técnico E4 de cinco fases y manual E7 integrado como anexo y separado. 22 verificaciones documentales, PDF de 28/8 páginas, Word válidos, cifras/ponderaciones/TCO comprobados y ausencia de secretos conocidos. Evidencia: `docs/evidence/T-088/validation.json`. Las brechas de tercera fuente independiente, refresco desatendido, UAT, SLA y continuidad productiva se conservan explícitas. No es una nueva aceptación académica externa ni una repetición de las suites funcionales.

### Ampliación 5.3.0 — T-087

La matriz de la entrega 5.1 y T-086 conserva sus evidencias históricas. El inventario vigente añade cinco requisitos CHAT (199 IDs totales) y la tarea 87. Esta ampliación no revalida el cierre académico anterior.

| Objetivo | Requisitos | Tarea | Artefactos | Verificación | Evidencia y estado |
| --- | --- | --- | --- | --- | --- |
| OB-004, OB-007, OB-008 | CHAT-001, CHAT-002 | T-087 | HTML/chat.js, routes/chat.py | HTTP autenticado, filtros y fuentes en Edge real | EV-T-087; implementación local verificada |
| OB-004, OB-007 | CHAT-003 | T-087 | ai_agent/chat.py, prompts/chat-v1.txt, read model compartido | Selección cerrada, rechazo de IDs inventados y respuesta determinista; pruebas sintéticas y una consulta Azure real autorizada | EV-T-087/live.json; correcta evidencia de viajes aceptados en enero |
| OB-007, OB-008 | CHAT-004, CHAT-005 | T-087 | V020, worker, Settings y Compose | SQL Server real: idempotencia, 20 reservas concurrentes, recuperación sin repetir llamada, permisos y persistencia | EV-T-087; verificado sin consumo Azure |

T-087 terminada para el alcance autorizado: 374 unitarias, 26 controles SQL, 11 controles Edge y una consulta Azure real (1.283 tokens de entrada, 18 de salida). El reenvío idempotente reutilizó la respuesta. La consulta real acredita conectividad y selección correcta de un hecho; no mide precisión semántica sobre un conjunto representativo. Los tests sintéticos se conservan identificados como tales.

CA-001 a CA-011 acreditados para la entrega técnica 5.1. HTML es la visualización principal autorizada; DAX nativo y proveedor real se acreditan con evidencias separadas. La clave no rotada es un riesgo aceptado, no remediado. Acta: docs/acceptance.md.
