# Matriz conciliada de trazabilidad — TRANSIT BI

Corte documental: 2026-12-01. Contrato **spec.md 5.0.0**; plan **5.0.5**. Inventario: **188 requisitos/criterios/pruebas + 6 decisiones = 194 IDs**, enlazados a **85 tareas**. La cobertura de relaciones es documental; no significa que los requisitos estén implementados o aceptados.

Estado de tareas: **22 en curso, 41 pendientes, 0 bloqueada, 22 terminadas**. Ningún CA se declara aceptado. Se preservan IDs, dependencias y evidencias históricas; las decisiones contractuales aprobadas constan en ADR.

- [Desglose por las 85 tareas](task-reconciliation.md): verificado, faltante, dependencias y criterio de salida.
- [Registro estructurado](task-status.csv): una fila por tarea, con alcances y tipo de evidencia.
- [Matriz detallada](traceability.csv): una fila por relación requisito–tarea; objetivo, artefactos previstos/reales, prueba prevista, evidencia y límites.
- [Conciliación y verificaciones](evidence/reconciliation/README.md): comando, versiones, hashes y limitaciones.

Las pruebas PR de la matriz son **previstas**; su asociación no acredita su ejecución completa. La evidencia puede respaldar una parte del requisito aunque otra parte de la misma tarea siga pendiente. `parcial` nunca equivale a requisito aceptado. `sin_evidencia_funcional` permite que exista diseño o un placeholder sin considerarlo implementación.

## Estado verificable de la solución

| Componente | Evidencia disponible | Falta para el alcance contractual |
| --- | --- | --- |
| Python / SQL Docker | Entorno Windows, ODBC, SQL 2022 y tres dependencias CLI verificados | Windows: lock completo, wheel e imports comprobados; Linux, imagen Python y migraciones pendientes |
| Bronze | 2964624 filas y reingesta secuencial sin duplicados; catálogo posterior de 265 zonas | Manifiesto UUID/versionado, record_hash, checkpoints/concurrencia y adquisición oficial |
| Silver | 2964624 conservadas; 2963720 elegibles + 904 rechazadas; políticas implementadas probadas | QualityIssue, reglas adicionales, predicados KPI y compuerta 5 %/>5 % |
| Gold | Seis dimensiones y 2963720 hechos; idempotencia local y rollback comprobados | Publicaciones históricas, FactQualityRow, carga/publicación histórica y consumidores de snapshots |
| Vistas / auditoría | 04 y 05 completos; 25 controles reales y 21 sintéticos; comparaciones por fila/grupo | Vistas enriquecidas, snapshots y consumidores completos |
| Power BI | Cuenta SELECT y conexión nativa confirmadas por usuario | PBIP real, Import, relaciones, medidas contractuales y dos dashboards/refresh |
| Agentes de desarrollo | Ocho perfiles comprobados estáticamente | Prueba de selección/comportamiento en Copilot; no son el agente analítico del producto |
| API / worker / detector / IA / CI | CI inicial real verde; contratos y tareas de plataforma definidos | API/worker/detector/IA y sus pruebas funcionales; proveedor real y aceptación integral |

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

## Cobertura del inventario

| Familia | IDs inventariados | IDs con tarea | Con evidencia de alcance parcial | Sin evidencia funcional específica |
| --- | --- | --- | --- | --- |
| SDD | 5 | 5 | 5 | 0 |
| RF | 11 | 11 | 6 | 5 |
| RNF | 8 | 8 | 7 | 1 |
| ARQ | 9 | 9 | 6 | 3 |
| DAT | 21 | 21 | 19 | 2 |
| DW | 18 | 18 | 18 | 0 |
| DQ | 16 | 16 | 14 | 2 |
| API | 22 | 22 | 0 | 22 |
| BI | 15 | 15 | 0 | 15 |
| AN | 14 | 14 | 2 | 12 |
| IA | 12 | 12 | 2 | 10 |
| SEG | 10 | 10 | 6 | 4 |
| PR | 16 | 16 | 13 | 3 |
| CA | 11 | 11 | 8 | 3 |
| DEC | 6 | 6 | 5 | 1 |

## Aceptación del MVP

CA-001 a CA-011 permanecen sin aceptar. Los resultados locales contribuyen parcialmente a algunos criterios; API, detector, IA real, dashboards, CI, reconstrucción/restauración y recorrido integral mantienen sus verificaciones pendientes.
