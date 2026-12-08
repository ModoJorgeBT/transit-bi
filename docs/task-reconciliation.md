# Desglose conciliado por tarea

Corte documental: 2026-12-02. Plan 5.2.0; contrato spec.md 5.2.0. 86 tareas: 0 en curso, 0 pendientes, 0 bloqueada y 86 terminadas. No es un porcentaje de avance del MVP.

Actualización 2026-12-08: contrato/plan 5.3.0, T-087 terminada; inventario actual de 87 tareas terminadas. La conciliación detallada anterior conserva su corte histórico. T-087 añade chat HTML con Azure, 374 unitarias, 26 controles SQL real, 11 Edge y una consulta real autorizada con evidencia correcta. Referencias: [EV-T-087](evidence/T-087/evidence.md), [matriz](validation.md), `task-status.csv`. La calidad semántica general no se infiere de una sola pregunta.

Actualización documental posterior T-088: 88 tareas terminadas, con fuente NotebookLM, técnico de cinco fases y E7 en Markdown/Word/PDF. Validación de 22 controles documentales; [EV-T-088](evidence/T-088/evidence.md). No agrega una fuente de datos, un scheduler ni una aceptación académica externa; conserva sus brechas explícitas.

Fuente estructurada: [task-status.csv](task-status.csv). Relaciones completas por requisito/tarea/prueba prevista en [traceability.csv](traceability.csv). Evidencias históricas inspeccionadas; las suites SQL/Power BI/IA no se reejecutaron en esta conciliación.

“Verificado” se limita al alcance y tipo de evidencia citado; “pendiente” reproduce el trabajo faltante y su comprobación contractual. Una confirmación del usuario no sustituye pruebas de refresh/modelo. Solo se cierran tareas con su criterio de salida y dependencias satisfechos; la aceptación global conserva sus pendientes.

## T-001 — terminada

- **Objetivos / requisitos:** OB-008; SDD-001 a SDD-005.
- **Verificado o inspeccionado:** Base SDD revisada: 194 IDs, 85 tareas, ocho objetivos, dependencias sin ciclos, plantilla y matriz completas para planificación; ADR-0008/0009 aprobados.
- **Falta:** Ninguno para el criterio de salida T-001. Las implementaciones/pruebas funcionales y la aceptación T-085 conservan sus tareas pendientes.
- **Criterio de salida contractual:** Inventario de requisitos sin IDs desconocidos; cada objetivo tiene tareas; EV-T-001 registra versiones de documentos.
- **Dependencias:** Ninguna. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/validation.md`, `docs/task-status.csv`, `docs/evidence/template.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C1](evidence/T-001/validation.json) — actual documental; [R](evidence/reconciliation/validation.json) — actual estática documental; [A](evidence/agent-profiles/validation.json) — histórica estática. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-002 — terminada

- **Objetivos / requisitos:** OB-008; ARQ-009, RNF-001, SEG-001.
- **Verificado o inspeccionado:** Estructura, exclusiones Git/Docker, plantilla PR, remoto privado y documentación completos; auditoría acotada y hashes originales aprobados.
- **Falta:** Ninguno para T-002. Escaneo integral de historial/CI e identidades de servicios conservan sus tareas de seguridad; no hubo push ni cambios remotos.
- **Criterio de salida contractual:** Git excluye raw, secretos, volúmenes y logs; remoto documentado sin tokens en su URL; archivo original intacto.
- **Dependencias:** T-001. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `.gitignore`, `.dockerignore`, `.github/pull_request_template.md`, `docs/repository.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C2](evidence/T-002/validation.json) — actual local y metadatos GitHub confirmados; [R](evidence/reconciliation/validation.json) — actual estática documental. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-003 — terminada

- **Objetivos / requisitos:** OB-008; ARQ-002, SDD-005, DEC-002.
- **Verificado o inspeccionado:** Lock completo con hashes e instalación offline en .venv y entorno limpio anidado; wheel instalado/importado aisladamente, pip check, lint de código nuevo y 70 unitarias aprobados.
- **Falta:** Ninguno para herramientas/empaquetado T-003 Windows. Imagen Linux se valida en T-013; T-006 resolvió después las 36 incidencias legacy y verificó Ruff global src/tests/infra; su ejecución inicial GitHub ya fue verificada en T-006.
- **Criterio de salida contractual:** Entorno limpio instala desde lockfile y ejecuta importación, lint y una prueba mínima.
- **Dependencias:** T-002. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `pyproject.toml`, archivo lock, `src/ingestion/__init__.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [ENV](environment/python-validation.json) — histórica local; [C3](evidence/T-003/validation.json) — actual Windows/entorno limpio. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-004 — terminada

- **Objetivos / requisitos:** OB-008; RNF-002, ARQ-002, DEC-002, DEC-004.
- **Verificado o inspeccionado:** Inventario CPU/RAM/disco/Docker, runtime/digest SQL y selección Flyway 13.13.0 documentados; T-003 verificada, lock y versiones ampliadas registrados.
- **Falta:** Ninguno para inventario/selección T-004. Ejecutar migrador/imagen Linux y benchmark permanece en T-011/T-013/T-022/T-082.
- **Criterio de salida contractual:** Versiones, recursos y digest verificables; incompatibilidades registradas, sin afirmar un benchmark aún.
- **Dependencias:** T-003. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/environment.md`, `infra/docker/config/runtime-versions.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [ENV](environment/python-validation.json) — histórica local; [SQL](environment/sql-connection-validation.json) — histórica SQL real; [C4](evidence/T-004/validation.json) — hardware/Docker y selección documentada. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-005 — terminada

- **Objetivos / requisitos:** OB-002, OB-004, OB-006; PR-001 a PR-003, PR-007 a PR-010, PR-015.
- **Verificado o inspeccionado:** Generadores sintéticos reutilizables, esquemas adversos, reglas/calidad, duplicados/compuerta, cuatro tuplas PR-015, series de tres reglas y errores IA; 70 unitarias aprobadas incluyendo smoke.
- **Falta:** Ninguno para generación de fixtures T-005. No acredita ejecución de suites PR completas, detector, SQL, API, DAX o IA; la integración de suites futuras mantiene sus tareas.
- **Criterio de salida contractual:** Fixtures pequeños y deterministas; oráculo semántico aislado contiene las cuatro tuplas de PR-015, sin pasar por Silver; ningún caso modifica el archivo original.
- **Dependencias:** T-003. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `tests/fixtures/builders.py`, `tests/fixtures/README.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C5](evidence/T-005/validation.json) — actual sintética unitaria; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética; [VT](evidence/views/control-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-006 — terminada

- **Objetivos / requisitos:** OB-008; RNF-006, PR-014, SEG-001.
- **Verificado o inspeccionado:** Rama publicada por autorización humana; CI real verde con checkout limpio, instalación con hashes, lint, 95 unitarias iniciales, build y escaneo/control positivo. Run 46750060317 en commit 701aeb5; validación local ampliada posterior a 141.
- **Falta:** Ninguno para CI inicial T-006. Integración SQL, contratos de servicios/seguridad completa y aceptación global se amplían en T-080.
- **Criterio de salida contractual:** Ejecución inicial verde con fixtures; no usa datos mensuales ni credenciales reales. Se ampliará en T-080.
- **Dependencias:** T-002, T-003, T-005. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `.github/workflows/ci.yml`, configuración de escaneo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C6](evidence/T-006/validation.json) — GitHub real y local. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-007 — terminada

- **Objetivos / requisitos:** OB-001, OB-002; DAT-003, DAT-008, DAT-010, DEC-001.
- **Verificado o inspeccionado:** Perfil completo por bloques de 10000: 2964624 filas, 19 columnas, códigos/rangos/nulos, 297 bloques y hash sin cambios; procedencia local_unverified explícita.
- **Falta:** Ninguno para T-007. Comparación con descarga oficial, etiquetas históricas y benchmark completo corresponden a tareas posteriores.
- **Criterio de salida contractual:** Reporte reproducible con SHA-256 y esquema real; procedencia local no verificada explícita; sin cargar el archivo completo en memoria.
- **Dependencias:** T-003, T-004. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ingestion/profile.py`, `docs/data-profile.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C7](evidence/T-007/validation.json) — perfil real local y unitarias sintéticas. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-008 — terminada

- **Objetivos / requisitos:** OB-001, OB-002; DAT-001 a DAT-002, DAT-008 a DAT-010, API-002.
- **Verificado o inspeccionado:** Contratos JSON Schema Draft 2020-12, manifiesto y fuentes versionados; esquema real compatible y pruebas de obligatorias/opcionales/extras, tipos y manifiestos aprobadas.
- **Falta:** Ninguno para T-008. T-009 completó la validación CSV. Registro UUID/manifiesto SQL real T-032, carga modular T-033 y API HTTP permanecen pendientes.
- **Criterio de salida contractual:** PR-001 pasa para columnas obligatorias/opcionales y extras; fuentes y versión de esquema explícitas.
- **Dependencias:** T-007. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/data_dictionary/contracts/source-manifest.schema.json`, `docs/data_dictionary/contracts/yellow-2024.schema.json`, `infra/docker/config/sources.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C8](evidence/T-008/validation.json) — contratos reales y unitarias sintéticas. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-009 — terminada

- **Objetivos / requisitos:** OB-002, OB-003; DAT-001, DAT-007, DAT-009, DW-003, SEG-005.
- **Verificado o inspeccionado:** CSV oficial adquirido: 265 zonas, 12331 bytes y hash idéntico al original; contrato versionado, esquema/IDs duplicados inválidos y publicación atómica sin sobrescritura probados.
- **Falta:** Ninguno para T-009. Persistencia SQL del catálogo por versión, registro ops y adopción worker permanecen en T-016/T-032/T-033; el Parquet sigue local_unverified.
- **Criterio de salida contractual:** CSV válido aceptado; LocationID duplicado o esquema inválido impiden uso/publicación; URL permitida registrada.
- **Dependencias:** T-008. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ingestion/zones.py`, `docs/data_dictionary/contracts/zones.schema.json`, manifiesto del catálogo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C9](evidence/T-009/validation.json) — adquisición oficial real y unitarias sintéticas; [Z](evidence/gold/bootstrap.json) — histórica SQL real; [G](evidence/gold/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-010 — terminada

- **Objetivos / requisitos:** OB-002, OB-003; DQ-010, DW-009, DW-015, DEC-005.
- **Verificado o inspeccionado:** Cuatro catálogos codes-2024-v1 congelados, fuentes y conteos completos; diccionario oficial asociado a 2024 retrospectivo documentado; proveedor 6 desconocido explícito (260 viajes). DEC-005 resuelta para congelación.
- **Falta:** Ninguno para T-010. Aplicación mediante migraciones a dimensiones e incidencias WARN/QualityIssue corresponde a T-019/T-038; no se modificó Gold.
- **Criterio de salida contractual:** Los códigos tienen significado validado o estado desconocido; no se importan interpretaciones posteriores sin justificación.
- **Dependencias:** T-007, T-008. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `infra/docker/config/catalogs/`, `docs/catalog-decisions.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C10](evidence/T-010/validation.json) — fuente oficial 2024 retrospectiva y unitarias sintéticas; [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-011 — terminada

- **Objetivos / requisitos:** OB-003, OB-008; ARQ-004, SDD-005, RNF-002.
- **Verificado o inspeccionado:** Ejecutor Flyway 13.13.0, V001/esquemas y versiones/checksums; alteración rechazada por validate en SQL real.
- **Falta:** Ninguno para el criterio de salida de esta tarea. T-012 prueba aplicación vacía/repetición; no clean/repair/baseline automáticos.
- **Criterio de salida contractual:** El ejecutor enumera versiones/checksums y detecta migraciones inconsistentes en pruebas de control. La aplicación real se verificará en T-012.
- **Dependencias:** T-004. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V001__schemas.sql`, ejecutor de migraciones. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C11](evidence/T-011/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-012 — terminada

- **Objetivos / requisitos:** OB-008; ARQ-001 a ARQ-004, SEG-004, SEG-009.
- **Verificado o inspeccionado:** SQL Server cifrado/loopback con volumen; once migraciones desde vacío y repetidas; datos reales persistentes tras reinicio.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Backup/restauración integral se conserva en T-078; reinicio no la sustituye.
- **Criterio de salida contractual:** SQL responde cifrado; migrar desde vacío y repetir no duplica objetos; versión registrada y datos persistentes tras reinicio; puerto solo loopback.
- **Dependencias:** T-004, T-011. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docker-compose.yml` — servicio `sqlserver`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C12](evidence/T-012/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-013 — terminada

- **Objetivos / requisitos:** OB-008; ARQ-001 a ARQ-003, RNF-001, SEG-001.
- **Verificado o inspeccionado:** Imágenes propias Python/ODBC y Flyway construidas y fijadas por ID/digest; imports, pip check y conexión Linux worker real aprobados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Entrypoints API/worker se implementan en fase C; no se arrancaron servicios inexistentes.
- **Criterio de salida contractual:** Imagen Python se construye, importa dependencias y conecta por ODBC al SQL de prueba; migrador Flyway usa JDBC y valida su versión/digest, sin credenciales embebidas.
- **Dependencias:** T-003, T-004, T-012. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `infra/docker/Dockerfile`, `.dockerignore`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C13](evidence/T-013/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-014 — terminada

- **Objetivos / requisitos:** OB-008; SEG-002, SEG-004, SEG-006.
- **Verificado o inspeccionado:** Identidades migrador/worker/API/BI separadas; DDL limitado a base para migrador, permisos de proceso/lectura y denegaciones SQL reales aprobados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Encolado específico y sus permisos se añaden con T-027; conservar conexión BI autorizada existente.
- **Criterio de salida contractual:** Cada identidad ejecuta solo operaciones necesarias; usuario Power BI no puede modificar tablas; ningún servicio usa `sa`.
- **Dependencias:** T-011, T-012. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V002__roles.sql`, `docs/sql-permissions.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C14](evidence/T-014/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-015 — terminada

- **Objetivos / requisitos:** OB-001, OB-008; DAT-002, DAT-016 a DAT-017, DAT-020, DW-001, DW-018.
- **Verificado o inspeccionado:** SourceFile/Job/IngestionRun/Publication creados; hashes, clave idempotente, versión completada, lease y publicación activa única probados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Procedimientos de transición/claim/recovery y publicación se desarrollan en fases C/D; esta tarea crea las estructuras.
- **Criterio de salida contractual:** SQL rechaza hash duplicado, clave incompatible y dos publicaciones activas para igual servicio/período.
- **Dependencias:** T-011, T-008. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V003__ops.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C15](evidence/T-015/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-016 — terminada

- **Objetivos / requisitos:** OB-001, OB-002; DAT-004, DW-002 a DW-003.
- **Verificado o inspeccionado:** Bronze canónico UUID/fila/hash/timestamp y catálogo por versión creados; FK, PK y unicidad probadas con SQL sintético revertido.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Loader modular y adopción de archivos reales en ops/UUID corresponde a T-032/T-033; núcleo BIGINT conservado.
- **Criterio de salida contractual:** Viajes y catálogo se insertan con trazabilidad; insertar la misma clave falla sin duplicar filas.
- **Dependencias:** T-015, T-008, T-009. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V004__bronze.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C16](evidence/T-016/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-017 — terminada

- **Objetivos / requisitos:** OB-002; DAT-010 a DAT-015, DW-004 a DW-005.
- **Verificado o inspeccionado:** Silver canónico formalizado desde fuente única; tipos DECIMAL(19,4)/timestamps locales y QualityIssue multicausa/única por fila-regla probados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Aplicación de reglas adicionales y emisión automática QualityIssue mantienen sus tareas de transformación.
- **Criterio de salida contractual:** Tipos, nulabilidad y constraints contrastados contra DAT-010; múltiples causas no duplican una misma regla por fila.
- **Dependencias:** T-016. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V005__silver.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C17](evidence/T-017/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-018 — terminada

- **Objetivos / requisitos:** OB-003; DW-006 a DW-007, DW-015.
- **Verificado o inspeccionado:** Calendario continuo de 32 fechas hasta febrero y 24 horas; roles temporales, DATEFIRST/idioma y reproceso probados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Ninguno para estructuras/calendario T-018; no inventar fecha/hora desconocida.
- **Criterio de salida contractual:** Día ISO independiente de DATEFIRST/idioma; horas 0–23; fechas de destino que crucen a febrero incluidas; no inventar fecha/hora desconocida para el hecho elegible.
- **Dependencias:** T-011. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V006__dimensional_core.sql` incluye `sql/03_gold.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C18](evidence/T-018/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-019 — terminada

- **Objetivos / requisitos:** OB-003; DW-008 a DW-009, DW-014 a DW-015.
- **Verificado o inspeccionado:** Cuatro dimensiones auxiliares formalizadas; códigos codes-2024-v1 incorporados, -1 preservado, catálogo real de 265 zonas conservado y desconocidos probados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Proveedor 6 permanece históricamente desconocido; futuras aclaraciones requieren nueva versión.
- **Criterio de salida contractual:** Catálogo sin pérdidas, códigos nuevos conservados, NULL/zonas sin correspondencia resuelven a -1; procedencia de etiquetas documentada.
- **Dependencias:** T-009, T-010, T-011. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V006__dimensional_core.sql`, `V007__catalogs.sql`, manifiesto del catálogo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C19](evidence/T-019/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-020 — terminada

- **Objetivos / requisitos:** OB-003, OB-004; DW-010 a DW-011, DW-014, DW-018.
- **Verificado o inspeccionado:** Hecho local conservado y complemento FactTripSnapshot con todas las medidas/flags/FKs e índice snapshot; FactQualityRow admite rechazos sin fecha/hora inventada. Granos/FKs probados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Cargar/publicar snapshots históricos y conectarlos a consumidores corresponde a T-044 y posteriores.
- **Criterio de salida contractual:** Granos únicos y referencias inválidas rechazadas; calidad admite filas rechazadas con fecha/zona desconocida.
- **Dependencias:** T-015, T-017, T-018, T-019. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V008__facts.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C20](evidence/T-020/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-021 — terminada

- **Objetivos / requisitos:** OB-006, OB-007; DW-012 a DW-013, AN-012 a AN-013, IA-008, IA-012.
- **Verificado o inspeccionado:** Análisis/evaluaciones/alertas/explicaciones separados; identidad única, contrato IA-012 determinista y estado de explicación independiente probados; worker sin UPDATE de evidencia.
- **Falta:** Ninguno para el criterio de salida de esta tarea. Detector e IA se implementan en fases F/G; definir tablas no acredita su funcionamiento.
- **Criterio de salida contractual:** Restricciones impiden alertas equivalentes y mantienen explicaciones separadas de la evidencia inmutable.
- **Dependencias:** T-015, T-018, T-019. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V009__alerts.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C21](evidence/T-021/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-022 — terminada

- **Objetivos / requisitos:** OB-008; ARQ-001, ARQ-003 a ARQ-005, RNF-002.
- **Verificado o inspeccionado:** Cuatro servicios Compose declarados, dependencias por salud/migración y volúmenes separados; config y migrador real con todas las versiones aprobados.
- **Falta:** Ninguno para el criterio de salida de esta tarea. API/worker quedan en perfil application hasta T-025/T-029; sus arranques no forman parte del criterio T-022.
- **Criterio de salida contractual:** Validar `docker compose config` y ejecutar SQL/migrador con todas las migraciones. El arranque de API y worker se comprobará en T-025 y T-029, cuando exista su código.
- **Dependencias:** T-012 a T-021. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docker-compose.yml`, configuración de entrypoints. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C22](evidence/T-022/validation.json) — SQL Server real, Linux/Compose y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-023 — terminada

- **Objetivos / requisitos:** OB-008; RNF-001, SEG-001, SEG-004, SEG-010.
- **Verificado o inspeccionado:** Settings tipados, secretos enmascarados, límites y endpoint SQL local validados.
- **Falta:** Ninguno para su criterio de salida. Contratos HTTP de negocio y autenticación continúan en T-026/T-027.
- **Criterio de salida contractual:** Configuración inválida falla explícitamente; plantilla sin secretos; límites de 1 GiB y 64 KiB configurables.
- **Dependencias:** T-008, T-013. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/settings.py`, `.env.example`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C23](evidence/T-023/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-024 — terminada

- **Objetivos / requisitos:** OB-008; RNF-005, SEG-008.
- **Verificado o inspeccionado:** JSON correlacionado por request/job/run, redacción y RSS nativo muestreado cada 50 ms; tiempos y filas por etapa verificados.
- **Falta:** Ninguno para su criterio de salida. RSS es un máximo muestreado, no el benchmark integral T-082.
- **Criterio de salida contractual:** Logs correlacionables; pruebas detectan y redactan tokens, Authorization y cadenas de conexión.
- **Dependencias:** T-023. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/observability.py`, `tests/unit/test_logging.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C24](evidence/T-024/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-025 — terminada

- **Objetivos / requisitos:** OB-008; API-007 a API-008, ARQ-003.
- **Verificado o inspeccionado:** API real en Compose, live 200 y ready 503 por base ausente/migración pendiente; recuperación a 200 con SQL real.
- **Falta:** Ninguno para su criterio de salida. No acredita endpoints de negocio posteriores.
- **Criterio de salida contractual:** API arranca en Compose tras migrar; live no llama a proveedores; ready devuelve 503 sin DB o con migraciones pendientes y 200 al recuperarse.
- **Dependencias:** T-022, T-023, T-024. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/app.py`, `api/routes/health.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C25](evidence/T-025/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-026 — terminada

- **Objetivos / requisitos:** OB-008; SEG-003, SEG-006, API-021.
- **Verificado o inspeccionado:** Bearer reader/operator independientes, comparación constante, 401/403 antes de procesar cuerpos y CORS deshabilitado verificados.
- **Falta:** Ninguno para su criterio de salida. No incluye proveedor IA ni exposición pública.
- **Criterio de salida contractual:** GET protegido devuelve 401 sin token; reader obtiene 403 en POST; operador accede; comparación en tiempo constante.
- **Dependencias:** T-025. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/security.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C26](evidence/T-026/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-027 — terminada

- **Objetivos / requisitos:** OB-008; API-001 a API-006, API-020 a API-021, SEG-010.
- **Verificado o inspeccionado:** Cuerpos/respuestas estrictos, enums/UUID, errores uniformes sin valores sensibles, 64 KiB, Idempotency-Key y cursor acotado por filtros probados.
- **Falta:** Ninguno para su criterio de salida. Los contratos de explicación individual pertenecen a T-067.
- **Criterio de salida contractual:** UUID/enums/campos extra inválidos producen 422 uniforme; límites/cursor validados; errores no exponen trazas.
- **Dependencias:** T-008, T-025, T-026. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/schemas.py`, `api/errors.py`, `api/pagination.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C27](evidence/T-027/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-028 — terminada

- **Objetivos / requisitos:** OB-001, OB-008; RF-003, ARQ-006, DAT-016, API-003, DW-018.
- **Verificado o inspeccionado:** Encolado idempotente y conflicto de cuerpo, dos consumidores con una reclamación, lease y heartbeat probados en SQL real.
- **Falta:** Ninguno para su criterio de salida. Las rutas HTTP de encolado mantienen T-048.
- **Criterio de salida contractual:** Dos consumidores no reclaman el mismo trabajo; misma clave/cuerpo reutiliza y cuerpo diferente produce conflicto.
- **Dependencias:** T-015, T-023, T-024. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/jobs.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C28](evidence/T-028/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-029 — terminada

- **Objetivos / requisitos:** OB-001, OB-008; ARQ-005 a ARQ-007, DAT-016, RNF-003.
- **Verificado o inspeccionado:** Worker real en Compose; despacho completo local a Gold, heartbeat 30 s/lease 120 s, recuperación y tres intentos, compuerta de arranque comprobados.
- **Falta:** Ninguno para su criterio de salida. Detectores e IA se incorporan con sus propias tareas; tipos aún no implementados fallan explícitamente.
- **Criterio de salida contractual:** API y worker arrancan con migraciones completas; el fallo de migrador bloquea su arranque. Lease 120 s, heartbeat 30 s y máximo tres intentos verificados con reloj controlado.
- **Dependencias:** T-022, T-028, T-025. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/worker.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C29](evidence/T-029/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-030 — terminada

- **Objetivos / requisitos:** OB-001; RF-001, DAT-003 a DAT-004, SEG-005.
- **Verificado o inspeccionado:** Entrada local confinada por basename y procedencia local_unverified persistida por el worker; original conservado.
- **Falta:** Ninguno para su criterio de salida. La prueba Windows usa resolución sustituida cuando el host no permite crear symlinks reales.
- **Criterio de salida contractual:** Importación local funciona sin red; rutas absolutas, traversal y enlaces fuera de la carpeta resuelta se rechazan.
- **Dependencias:** T-008, T-023. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ingestion/local_source.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C30](evidence/T-030/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-031 — terminada

- **Objetivos / requisitos:** OB-001; RF-001, DAT-001, DAT-007, SEG-005, SEG-010.
- **Verificado o inspeccionado:** Streaming HTTPS validado, redirecciones restringidas, límites/timeouts/reintentos y publicación atómica; descarga oficial real coincide con el original.
- **Falta:** Ninguno para su criterio de salida. No se reemplaza el Parquet original; la copia oficial permanece ignorada por Git.
- **Criterio de salida contractual:** Pruebas de red simulada pasan; adquisición oficial controlada registra procedencia; un fallo no deja archivo final truncado.
- **Dependencias:** T-008, T-023. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ingestion/downloader.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C31](evidence/T-031/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-032 — terminada

- **Objetivos / requisitos:** OB-001, OB-002; DAT-002, DAT-005, DAT-008, API-021.
- **Verificado o inspeccionado:** Manifiesto/hash/esquema/filas y UUID persistidos; hash repetido reutiliza; período conflictivo lanza 409 tipificado o termina el trabajo failed/source_period_conflict sin publicar.
- **Falta:** Ninguno para su criterio de salida. El adaptador HTTP de estos errores se incorpora en T-048; no se certifica una ruta HTTP ausente.
- **Criterio de salida contractual:** Hash repetido reutiliza fuente; conflicto conocido o descubierto por worker sigue la semántica HTTP/trabajo de API-021.
- **Dependencias:** T-015, T-030, T-031. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ingestion/registry.py`, `data/processed/manifests/`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C32](evidence/T-032/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-033 — terminada

- **Objetivos / requisitos:** OB-001, OB-002; RF-002, RNF-004, DAT-004, DW-002 a DW-003.
- **Verificado o inspeccionado:** Carga modular con checkpoint y hash, reinicio sin duplicar y lote acotado; fuente mensual completa comparada en las 19 columnas; catálogo de 265 zonas versionado.
- **Falta:** Ninguno para su criterio de salida. Se adopta el núcleo existente; esta verificación no obliga a reconstruir Silver/Gold del mes.
- **Criterio de salida contractual:** Tamaño máximo de bloque verificado; original coincide con Bronze; reiniciar una fase no duplica archivo/fila.
- **Dependencias:** T-016, T-029, T-032, T-009. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ingestion/bronze_loader.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C33](evidence/T-033/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-034 — terminada

- **Objetivos / requisitos:** OB-002; DAT-006, DQ-012.
- **Verificado o inspeccionado:** Hash canónico independiente de posición; grupos persistidos por archivo; las dos filas duplicadas reciben WARN y ninguna desaparece.
- **Falta:** Ninguno para su criterio de salida. Coincidencia de hash produce observación, nunca deduplicación por similitud.
- **Criterio de salida contractual:** Dos filas iguales generan observación en ambas; total de filas no disminuye; hash independiente de su posición.
- **Dependencias:** T-033. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/data_quality/duplicates.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C34](evidence/T-034/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-035 — terminada

- **Objetivos / requisitos:** OB-002, OB-004; DAT-010 a DAT-015.
- **Verificado o inspeccionado:** Normalización modular de códigos, timestamps locales, DECIMAL(19,4), no finitos/fracciones/overflow y duración por límites de segundo probados.
- **Falta:** Ninguno para su criterio de salida. El Parquet conserva la fuente sin pérdida; excepciones de representación también se registran en Bronze.
- **Criterio de salida contractual:** Casos nulos, NaN, infinitos, fracciones y overflow verificados; mitad decimal y precisión cumplen el contrato.
- **Dependencias:** T-008, T-017, T-033. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/transformation/canonical.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C35](evidence/T-035/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-036 — terminada

- **Objetivos / requisitos:** OB-002; DQ-001 a DQ-004, DAT-011 a DAT-013.
- **Verificado o inspeccionado:** Reglas temporales integradas: fecha nula, fuera de mes, duración no positiva, 86400/>86400 y cruce a febrero; no DELETE persistente.
- **Falta:** Ninguno para su criterio de salida. No se generaliza la resta local a meses con cambio horario.
- **Criterio de salida contractual:** Igualdad fin/inicio y más de 86 400 segundos rechazan; 86 400 pasa; viaje iniciado en enero y terminado en febrero se evalúa por inicio y duración.
- **Dependencias:** T-035. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/02_silver.sql`, `src/data_quality/pipeline.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C36](evidence/T-036/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-037 — terminada

- **Objetivos / requisitos:** OB-002, OB-004; DQ-005 a DQ-008, DQ-011.
- **Verificado o inspeccionado:** Distancia NULL/negativa rechaza; cero/extrema, importes y pasajeros observan; signos pequeños sobreviven al redondeo y filas se conservan.
- **Falta:** Ninguno para su criterio de salida. Advertencias no cambian por sí solas la elegibilidad del viaje.
- **Criterio de salida contractual:** NULL no equivale a cero; negativos pequeños no desaparecen por redondeo; pasajeros 6/7 y advertencias sin rechazo probados.
- **Dependencias:** T-035. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/02_silver.sql`, `src/data_quality/pipeline.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C37](evidence/T-037/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-038 — terminada

- **Objetivos / requisitos:** OB-002, OB-003; DQ-009 a DQ-010, DW-014.
- **Verificado o inspeccionado:** Referencias a catálogos congelados, código original preservado, 264 distinto de -1 y desconocidos sin pérdida del viaje probados.
- **Falta:** Ninguno para su criterio de salida. Proveedor 6 sigue históricamente desconocido; no se infiere su identidad.
- **Criterio de salida contractual:** Zona inexistente no elimina viaje; código original preservado; no se confunde miembro técnico -1 con LocationID desconocidos que sí existen en el catálogo.
- **Dependencias:** T-009, T-010, T-019, T-035. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/data_quality/pipeline.py`, `src/data_quality/catalogs.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C38](evidence/T-038/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-039 — terminada

- **Objetivos / requisitos:** OB-002, OB-004; DQ-013, DQ-016, DAT-015.
- **Verificado o inspeccionado:** Comprobación de componentes a USD 0,02 y no disponible si falta componente; predicados por KPI con NULL/rechazos/cero probados.
- **Falta:** Ninguno para su criterio de salida. No se recalcula el importe oficial ni se imputa cero a opcionales.
- **Criterio de salida contractual:** Tolerancia USD 0,02 verificada; opcional ausente no se imputa a cero; negativos y distancia cero tienen flags correctos.
- **Dependencias:** T-035, T-036, T-037, T-038. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/data_quality/eligibility.py`, `data_quality/amount_check.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C39](evidence/T-039/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-040 — terminada

- **Objetivos / requisitos:** OB-002; RF-008, DW-004 a DW-005, DQ-015.
- **Verificado o inspeccionado:** Clasificador conectado a upsert Silver y QualityIssue única por fila/regla; multicausa, conteo distinto y triggers anti-DELETE probados.
- **Falta:** Ninguno para su criterio de salida. Las vistas/modelo de calidad de Power BI mantienen sus tareas de consumidor.
- **Criterio de salida contractual:** PR-003: todas las filas conservadas, causas múltiples y reproceso sin pérdida; probar un trigger que impida DELETE en una base sintética.
- **Dependencias:** T-017, T-034, T-036 a T-039. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/02_silver.sql`, `src/data_quality/pipeline.py`, `src/transformation/service.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C40](evidence/T-040/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-041 — terminada

- **Objetivos / requisitos:** OB-002; DAT-018, DQ-014, RF-008.
- **Verificado o inspeccionado:** Compuerta exacta 5 %/>5 % en Python y SQL, failed/quality_gate_failed y diagnóstico persistidos; publicación anterior intacta.
- **Falta:** Ninguno para su criterio de salida. El umbral sigue en 5 %; modificarlo requiere nueva versión y decisión humana.
- **Criterio de salida contractual:** Fixtures con 5 % pasan y con más de 5 % fallan; resultado y diagnóstico persistidos; ninguna publicación parcial.
- **Dependencias:** T-040, T-015. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/data_quality/reconciliation.py`, `infra/docker/config/quality-v1.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C41](evidence/T-041/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-042 — terminada

- **Objetivos / requisitos:** OB-003; RF-004, DW-006 a DW-009, DW-014 a DW-015.
- **Verificado o inspeccionado:** Dimensiones deterministas/catálogos conectados al pipeline; claves estables, febrero y desconocidos probados en ejecución y repetición.
- **Falta:** Ninguno para su criterio de salida. No se requiere historia SCD2 de nombres en este MVP.
- **Criterio de salida contractual:** Cargas repetidas conservan claves; fecha de febrero y desconocidos disponibles; todas las referencias Silver resuelven.
- **Dependencias:** T-018, T-019, T-040. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/transformation/warehouse/dimensions.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C42](evidence/T-042/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-043 — terminada

- **Objetivos / requisitos:** OB-002, OB-003; DW-011, DAT-018.
- **Verificado o inspeccionado:** FactQualityRow recibe cada fila, incluso rechazos; fecha/hora ausente sin miembro inventado y ambas zonas conservadas; observado cuenta filas.
- **Falta:** Ninguno para su criterio de salida. Su refresh/modelado en Power BI continúa en la fase de BI.
- **Criterio de salida contractual:** Conteo igual al recibido; observados cuentan filas, no incidencias; fecha/hora inválida permanece ausente, sin crear día/hora desconocido; zonas sin correspondencia usan -1 conforme a DW-011/DW-014.
- **Dependencias:** T-020, T-041, T-042. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/migrations/V013__pipeline_publication.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C43](evidence/T-043/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-044 — terminada

- **Objetivos / requisitos:** OB-003, OB-004; RF-004, DW-010, DW-014, DW-018.
- **Verificado o inspeccionado:** Gold canónico invocado dentro de publicación; solo elegibles, medidas/flags y claves conservados; fixture y núcleo mensual verificados.
- **Falta:** Ninguno para su criterio de salida. Vistas/API de consumo histórico mantienen tareas posteriores.
- **Criterio de salida contractual:** Conteo igual a elegibles, nueve FKs dimensionales y FK a Bronze válidas, medidas/flags idénticos y PK archivo/fila sin duplicados.
- **Dependencias:** T-020, T-041, T-042. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/03_gold.sql`; módulo Python adicional si se necesita. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C44](evidence/T-044/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-045 — terminada

- **Objetivos / requisitos:** OB-001, OB-003; RF-003, RNF-003, DAT-017 a DAT-021.
- **Verificado o inspeccionado:** Reemplazo Gold, snapshot de viajes/calidad y activación unidos transaccionalmente; repetición reutiliza y fallo tras DELETE restaura hechos y publicación.
- **Falta:** Ninguno para su criterio de salida. La publicación por API y selección histórica de consumidores no se certifican por este núcleo.
- **Criterio de salida contractual:** Reproceso no duplica hechos; un fallo posterior al DELETE restaura hechos y dimensiones anteriores. Esto no acredita snapshots históricos ni API de publicaciones.
- **Dependencias:** T-043, T-044, T-015. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/03_gold.sql`, pruebas de rollback; `src/transformation/warehouse/publication.py`, `V013__pipeline_publication.sql`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C45](evidence/T-045/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-046 — terminada

- **Objetivos / requisitos:** OB-003, OB-004, OB-006; RF-005, DW-016 a DW-018.
- **Verificado o inspeccionado:** Cuatro vistas 04 y 05 completo revalidados: 25 controles reales, controles sintéticos históricos y ausencia de diferencias de valores/grupos.
- **Falta:** Ninguno para su criterio de salida. Vistas semánticas adicionales y consumidores siguen sus tareas, conforme al alcance explícito T-046.
- **Criterio de salida contractual:** Grupos y rollups concilian sin duplicación; promedios correctos; guardas fallan ante corrupción sintética y se detectan diferencias por registro aunque las sumas cancelen. No se promete el resto de vistas por esta fase inicial.
- **Dependencias:** T-021, T-045. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `sql/04_views.sql`, `sql/05_validate.sql`, helpers y pruebas; formalizado mediante V010 y referencias canónicas. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C46](evidence/T-046/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-047 — terminada

- **Objetivos / requisitos:** OB-004; BI-004 a BI-011, PR-007, PR-015 a PR-016.
- **Verificado o inspeccionado:** SQL independiente del oráculo 4/30/15/5÷3/25/5, filtros temporales/ambas zonas, participaciones, propinas, vacío y alertas sin multiplicación verificados.
- **Falta:** Ninguno para su criterio de salida. No se declara ejecución DAX en Desktop ni API de métricas; T-071/T-072/T-050 las contrastan después.
- **Criterio de salida contractual:** Oráculo produce 4 viajes, USD 30, promedio USD 15, 5/3 millas, 25 minutos y USD 5/milla, con tolerancias PR-016.
- **Dependencias:** T-005, T-046. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `tests/integration/reference/metrics.sql`, `tests/integration/test_metric_oracle.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C47](evidence/T-047/validation.json) — SQL real/worker/mes completo y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-048 — terminada

- **Objetivos / requisitos:** OB-001; RF-009, API-003, API-006, API-009, API-021.
- **Verificado o inspeccionado:** POST encola 202/Location; cuerpo canónico reutiliza trabajo; 409 por clave/cuerpo; completo retorna 200; conflicto de período falla asíncronamente sin cambiar publicación.
- **Falta:** Ninguno para su criterio de salida. HTTP no ejecuta el procesamiento pesado.
- **Criterio de salida contractual:** Responde 202 con Location sin esperar el mes; repetición completa 200 reused; conflicto asíncrono persiste como fallo.
- **Dependencias:** T-027, T-029, T-032, T-033, T-040, T-045. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/data.py`, `src/api/repository.py`, `src/ingestion/service.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C48](evidence/T-048/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-049 — terminada

- **Objetivos / requisitos:** OB-001, OB-002; RF-008 a RF-009, API-010 a API-012.
- **Verificado o inspeccionado:** GET de trabajo/run/calidad coincide con SQL, incluye intentos/fase/UUID/conteos; errores y recursos ausentes están sanitizados.
- **Falta:** Ninguno para su criterio de salida. No se exponen error_detail ni parámetros con secretos.
- **Criterio de salida contractual:** Estados, intentos y conteos coinciden con SQL; UUID inexistente devuelve 404; diagnóstico sin secretos.
- **Dependencias:** T-027, T-028, T-040, T-041. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/data.py`, `tests/integration/api/test_data_contracts.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C49](evidence/T-049/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-050 — terminada

- **Objetivos / requisitos:** OB-003; API-013, DAT-020 a DAT-021.
- **Verificado o inspeccionado:** Publicación ausente 404, activa retorna snapshot/versiones; fallo de análisis conserva la publicación y su consulta HTTP.
- **Falta:** Ninguno para su criterio de salida. Estado del análisis permanece separado del estado de los datos.
- **Criterio de salida contractual:** Sin publicación devuelve 404; datos publicados no se invalidan por IA caída o referencia insuficiente.
- **Dependencias:** T-027, T-045, T-021. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/data.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C50](evidence/T-050/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-051 — terminada

- **Objetivos / requisitos:** OB-004; API-014, API-020, API-022, SEG-006.
- **Verificado o inspeccionado:** Métricas por snapshot/rango exclusivo y ambas zonas, unidades y denominadores; SQL/JSON cotejados con PR-015, vacío/null e inyección/filtros inválidos probados.
- **Falta:** Ninguno para su criterio de salida. El fixture PR-015 evita Silver conforme ADR-0008; no acredita ejecución DAX.
- **Criterio de salida contractual:** SQL y JSON coinciden; población vacía da conteos 0 y razones null; filtros inválidos 422 y sin SQL libre.
- **Dependencias:** T-027, T-046, T-047. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/data.py`, `src/api/repository.py`, `tests/integration/api/test_metric_oracle.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C51](evidence/T-051/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-052 — terminada

- **Objetivos / requisitos:** OB-008; PR-006, API-001 a API-014, API-020 a API-022.
- **Verificado o inspeccionado:** Contratos de datos positivos/negativos, autenticación, idempotencia, filtros y OpenAPI exportado con modelos/respuestas/ejemplos y todas las rutas funcionales protegidas.
- **Falta:** Ninguno para su criterio de salida. Endpoint de explicación IA y aceptación integral se amplían en T-067/T-077.
- **Criterio de salida contractual:** Casos positivos/negativos pasan; contrato exportado no contiene rutas funcionales sin autenticación. Se ampliará con análisis/IA.
- **Dependencias:** T-048 a T-051, T-026, T-027. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `tests/integration/api/test_data_contracts.py`, `docs/data_dictionary/contracts/openapi.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C52](evidence/T-052/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-053 — terminada

- **Objetivos / requisitos:** OB-006; AN-001, AN-004 a AN-005, SDD-005.
- **Verificado o inspeccionado:** anomaly-v1 y esquema JSON estrictos exportados; umbrales/mínimos contractuales, modo retrospectivo y hash canónico sensible a parámetros probados.
- **Falta:** Ninguno para su criterio de salida. No se ajustaron heurísticas ni reglas de negocio.
- **Criterio de salida contractual:** Umbrales y mínimos coinciden con spec; cambiar un parámetro modifica el hash; modo retrospectivo explícito.
- **Dependencias:** T-008, T-005. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `infra/docker/config/anomaly-v1.json`, `docs/data_dictionary/contracts/anomaly-config.schema.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C53](evidence/T-053/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-054 — terminada

- **Objetivos / requisitos:** OB-006; AN-002 a AN-006, DW-017.
- **Verificado o inspeccionado:** Grilla 31×24 por zona resuelta, cero solo con snapshot publicado, referencia de otras fechas/day_type y cobertura -1; soporte 5/6 probado.
- **Falta:** Ninguno para su criterio de salida. Feriados no tienen categoría propia en el MVP.
- **Criterio de salida contractual:** Caída a cero visible solo sobre mes publicado; zona -1 excluida y reportada; 5 referencias no evalúan y 6 sí.
- **Dependencias:** T-046, T-053. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/anomalies/reference.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C54](evidence/T-054/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-055 — terminada

- **Objetivos / requisitos:** OB-006; AN-007, AN-011, PR-008.
- **Verificado o inspeccionado:** Mediana par/impar, MAD cero/positivo, score, referencia cero, puertas y severidad con fracciones exactas; cuantización solo después de decidir.
- **Falta:** Ninguno para su criterio de salida. Score usa doble precisión según el contrato; no se infiere exactitud predictiva.
- **Criterio de salida contractual:** Casos pares/impares, MAD cero/positivo, referencia cero y umbrales exactos verificados sin redondear antes.
- **Dependencias:** T-005, T-053. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/anomalies/statistics.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C55](evidence/T-055/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-056 — terminada

- **Objetivos / requisitos:** OB-006; RF-006, AN-005 a AN-008.
- **Verificado o inspeccionado:** Demanda 100→0 high, 100→110 normal, mínimo de mediana 20 y sin soporte mínimo observado; caída a cero persistida en SQL.
- **Falta:** Ninguno para su criterio de salida. Demanda representa viajes registrados, no solicitudes no atendidas.
- **Criterio de salida contractual:** Referencias 100 y observado 0 generan high; observado 110 normal; mediana menor de 20 no evaluable.
- **Dependencias:** T-054, T-055. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/anomalies/demand.py`, `tests/unit/test_anomalies.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C56](evidence/T-056/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-057 — terminada

- **Objetivos / requisitos:** OB-006; RF-006, AN-005 a AN-007, AN-009.
- **Verificado o inspeccionado:** Importe 20→30 medium con soporte 30; 29 no evaluable; SQL demuestra exclusión de importes negativos de suma/conteo.
- **Falta:** Ninguno para su criterio de salida. No se imputa cero a importes ausentes.
- **Criterio de salida contractual:** Soporte 29 no evalúa; con 30, referencias USD 20 y observado USD 30 generan medium; negativos no contaminan la población.
- **Dependencias:** T-054, T-055. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/anomalies/amount.py`, `tests/unit/test_anomalies.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C57](evidence/T-057/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-058 — terminada

- **Objetivos / requisitos:** OB-006; RF-006, AN-005 a AN-007, AN-010.
- **Verificado o inspeccionado:** Duración en minutos 10→20 high, soporte mínimo y casos normales comprobados; promedio persistido concuerda con el fixture.
- **Falta:** Ninguno para su criterio de salida. No se interpreta como velocidad ni duración de turnos.
- **Criterio de salida contractual:** Referencias 10 y observado 20 con soporte suficiente generan high; casos normales y mínimo exacto verificados.
- **Dependencias:** T-054, T-055. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/anomalies/duration.py`, `tests/unit/test_anomalies.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C58](evidence/T-058/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-059 — terminada

- **Objetivos / requisitos:** OB-006, OB-007; DW-012 a DW-013, AN-012 a AN-014, IA-012, PR-008 a PR-009.
- **Verificado o inspeccionado:** 2232 evaluaciones: normales/anómalas/no evaluables; tres alertas únicas; reanálisis reutiliza, configuración separa identidad, fallo tras lote revierte todo y conserva snapshot.
- **Falta:** Ninguno para su criterio de salida. Plantilla determinista identificada; proveedor LLM/budget/revisión semántica T-062–068 y benchmark mensual T-082 siguen pendientes.
- **Criterio de salida contractual:** Reanálisis idéntico no duplica; configuración distinta separa análisis; normales/no evaluables visibles; alerta guarda referencias y umbrales.
- **Dependencias:** T-021, T-029, T-056 a T-058. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/monitoring/anomalies/pipeline.py`, `tests/integration/api/test_analyses.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C59](evidence/T-059/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-060 — terminada

- **Objetivos / requisitos:** OB-006; API-003, API-006, API-015 a API-016, API-021.
- **Verificado o inspeccionado:** POST de análisis valida publicación/versión/permisos, encola 202, reutiliza por configuración y completa 200; GET expone configuración/hash, estados, conteos y cobertura.
- **Falta:** Ninguno para su criterio de salida. El procesamiento se realiza en worker, fuera de la solicitud.
- **Criterio de salida contractual:** Snapshot no publicado/versiones inexistentes se rechazan; API encola y devuelve soportes/estados coherentes.
- **Dependencias:** T-027, T-028, T-059. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/data.py`, `tests/integration/api/test_analyses.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C60](evidence/T-060/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-061 — terminada

- **Objetivos / requisitos:** OB-007; RF-007, API-004, API-017 a API-018, IA-012.
- **Verificado o inspeccionado:** Lista/detalle con evidencia IA-012, filtros y keyset sin duplicados; múltiples explicaciones no multiplican alertas y se prefiere la válida sobre un fallo posterior.
- **Falta:** Ninguno para su criterio de salida. La explicación de prueba exitosa es sintética y solo verifica selección; no acredita proveedor LLM real.
- **Criterio de salida contractual:** Paginación sin duplicados en conjunto estable; filtros de severidad/regla funcionan; explicaciones múltiples no multiplican alertas.
- **Dependencias:** T-027, T-059. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/data.py`, `tests/integration/api/test_analyses.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C61](evidence/T-061/validation.json) — SQL real/ASGI/worker y unitarias. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-062 — terminada

- **Objetivos / requisitos:** OB-007; IA-001, IA-003 a IA-005, SEG-007.
- **Verificado o inspeccionado:** Paquete mínimo, esquema estricto, límites y referencias inventadas rechazadas; pruebas previas y revisión de las siete respuestas persistidas.
- **Falta:** Ninguno para el alcance de entrega acordado. No se envían originales ni secretos.
- **Criterio de salida contractual:** Paquete sin filas completas/secretos; límites de textos y claves extra comprobados; referencia inventada rechazada.
- **Dependencias:** T-059, T-008. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ai_agent/evidence.py`, `ai_agent/schemas.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C62](evidence/T-062/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-063 — terminada

- **Objetivos / requisitos:** OB-007; IA-002 a IA-005, SDD-005.
- **Verificado o inspeccionado:** Prompt español versionado, tratamiento de texto como datos, validación de prosa y referencias; salidas reales cotejadas con sus números deterministas.
- **Falta:** Ninguno para el alcance de entrega acordado. Hipótesis no equivalen a causas confirmadas.
- **Criterio de salida contractual:** Casos de instrucciones en nombre de zona no otorgan herramientas ni cambian severidad/evidencia; salida inválida no se publica como válida.
- **Dependencias:** T-062. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ai_agent/prompts/v1.txt`, `ai_agent/validation.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C63](evidence/T-063/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-064 — terminada

- **Objetivos / requisitos:** OB-007, OB-008; DEC-003, IA-006, SEG-001, SEG-007.
- **Verificado o inspeccionado:** Azure Responses con modelo/configuración registrados, credenciales por entorno y límites; integración real histórica preservada.
- **Falta:** Ninguno para el alcance de entrega acordado. Tarifa histórica aproximada, sin garantizar precio futuro; clave no rotada por decisión expresa.
- **Criterio de salida contractual:** Configuración registrada sin credenciales; presupuesto y límites comprobables; si falta acceso, integración real queda bloqueada y explícita.
- **Dependencias:** T-023, T-062. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `infra/docker/config/models.json`, `docs/ai-provider.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C64](evidence/T-064/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-065 — terminada

- **Objetivos / requisitos:** OB-007; IA-006, IA-008 a IA-009, RNF-007.
- **Verificado o inspeccionado:** Adaptador y proveedor simulado, errores transitorios/autenticación, timeout/contexto/salida y esquema estricto; 330 unitarias de CI y siete respuestas reales ya existentes.
- **Falta:** Ninguno para el alcance de entrega acordado. No se efectuaron llamadas nuevas en este cierre.
- **Criterio de salida contractual:** Hasta tres intentos solo para errores transitorios; 30 s de timeout, 800 tokens y 6 000 caracteres verificados; auth inválida no entra en bucle.
- **Dependencias:** T-063, T-064, T-024. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ai_agent/providers.py`, `tests/unit/test_ai_provider.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C65](evidence/T-065/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-066 — terminada

- **Objetivos / requisitos:** OB-007; IA-007 a IA-010, RNF-007, DAT-021, PR-010.
- **Verificado o inspeccionado:** SQL real: 21 alertas sintéticas, 20 explicaciones iniciales y una pending_budget; orden prioritario estable; replay sin llamadas, caché sin duplicados y petición individual explícita. Contexto inválido y uso de respuestas rechazadas auditables.
- **Falta:** Ninguno para el alcance de entrega acordado. El proveedor del test es simulado y no acredita disponibilidad actual de Azure.
- **Criterio de salida contractual:** Alerta 21 queda pending_budget; fallo conserva evidencia; reejecución no cobra ni persiste una explicación válida duplicada.
- **Dependencias:** T-021, T-059, T-065. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/ai_agent/service.py`, `tests/integration/test_explanations.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C66](evidence/T-066/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-067 — terminada

- **Objetivos / requisitos:** OB-007; RF-010, API-003, API-006, API-019, PR-006.
- **Verificado o inspeccionado:** POST de explicación estricto con prompt/modelo registrados, permisos, idempotencia, trabajo/worker y recuperación explícita; probado en SQL real y documentado en OpenAPI.
- **Falta:** Ninguno para el alcance de entrega acordado. No se crean explicaciones por consultar el dashboard.
- **Criterio de salida contractual:** Reintenta una fallida sin crear nueva anomalía; idempotencia y permisos verificados; OpenAPI actualizado con análisis/alertas/IA.
- **Dependencias:** T-028, T-061, T-066. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/routes/explanations.py`, `tests/integration/api/test_explanations.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C67](evidence/T-067/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-068 — terminada

- **Objetivos / requisitos:** OB-007; IA-011, PR-011, CA-008.
- **Verificado o inspeccionado:** Siete explicaciones reales persistidas, seis combinaciones regla/dirección, cotejo SQL/esquema/referencias; tres reglas y alza/caída cubiertas sin repetir llamadas.
- **Falta:** Ninguno para el alcance de entrega acordado. Once intentos históricos; cuatro fallidos con uso incompleto y costo real potencialmente mayor al registrado. Autorizaciones excedidas históricas documentadas; no se reescriben.
- **Criterio de salida contractual:** Cinco casos cotejados con evidencia y checklist semántico; fixtures permitidos pero proveedor real obligatorio; registrar costo/modelo/prompt.
- **Dependencias:** T-059, T-064 a T-067. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/ai-review.md`, manifiestos de explicaciones reales. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C68](evidence/T-068/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-069 — terminada

- **Objetivos / requisitos:** OB-005; DEC-006, ARQ-008, SEG-002.
- **Verificado o inspeccionado:** HTML principal autorizado; Desktop y motor DAX disponibles; cuenta Power BI SELECT sin DML/db_owner; entorno y refresh documentados.
- **Falta:** Ninguno para el alcance de entrega acordado. PBIP nativo no forma parte de esta entrega visual; ADR-0013.
- **Criterio de salida contractual:** Prueba de conexión Gold sin DDL/DML y ubicación del archivo de proyecto acordada; licencia o ausencia de app registradas como impedimento.
- **Dependencias:** T-012, T-014, T-046. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `powerbi/README.md`, `docs/powerbi-environment.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C69](evidence/T-069/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-070 — terminada

- **Objetivos / requisitos:** OB-003, OB-005; BI-001 a BI-003, DW-016.
- **Verificado o inspeccionado:** Modelo BIM interpretado por TOM: diez tablas/catorce relaciones unidireccionales; consultas M con snapshot/análisis coherentes y refresh HTML/API real conciliado.
- **Falta:** Ninguno para el alcance de entrega acordado. No se afirma apertura/refresh de un reporte PBIP vacío.
- **Criterio de salida contractual:** Inspección de relaciones y refresh HTML/API consistente (ADR-0013); todos los hechos usan el mismo snapshot y análisis compatible, sin relaciones hecho-hecho.
- **Dependencias:** T-069, T-046, T-059. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `powerbi/model/model.bim`, `powerbi/queries/`, `src/api/routes/bi.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C70](evidence/T-070/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-071 — terminada

- **Objetivos / requisitos:** OB-004, OB-005; BI-004 a BI-007.
- **Verificado o inspeccionado:** Medidas core ejecutadas en motor DAX nativo con oráculo PR-015 y población vacía; conteos/poblaciones/importes y promedios conciliados con SQL/API.
- **Falta:** Ninguno para el alcance de entrega acordado. PR-015 es fixture semántico aislado; Silver conserva su rechazo de distancia NULL.
- **Criterio de salida contractual:** Oráculo y población vacía dan resultados del spec; importes no elegibles no cambian el conteo de viajes aceptados.
- **Dependencias:** T-070, T-047. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `powerbi/measures/core.dax` y medidas en el modelo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C71](evidence/T-071/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-072 — terminada

- **Objetivos / requisitos:** OB-004, OB-005; BI-008 a BI-010.
- **Verificado o inspeccionado:** Razón de sumas, participaciones por contexto, distancia cero y propinas tarjeta comprobadas entre medidas nativas y oráculos SQL/API.
- **Falta:** Ninguno para el alcance de entrega acordado. Las propinas en efectivo no están cubiertas; USD no representa utilidad.
- **Criterio de salida contractual:** Distancia cero excluida solo del cociente correspondiente; filtros seleccionados definen participaciones; no atribuir propinas en efectivo.
- **Dependencias:** T-070, T-047. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `powerbi/measures/ratios.dax` y medidas en el modelo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C72](evidence/T-072/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-073 — terminada

- **Objetivos / requisitos:** OB-005, OB-007; BI-003, BI-011, IA-012.
- **Verificado o inspeccionado:** Dos medidas de alertas verificadas en DAX, vista única por alerta con explicación válida preferida y presentación HTML completa de IA/plantilla.
- **Falta:** Ninguno para el alcance de entrega acordado. Los intentos de explicación no multiplican alertas; filtros de destino/pago no se aplican a ellas.
- **Criterio de salida contractual:** Conteo SQL coincide pese a varios intentos IA; controles de filtros solo incluyen dimensiones compatibles con alertas.
- **Dependencias:** T-070, T-061, T-066. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `powerbi/measures/alerts.dax`, consultas de FactAlert. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C73](evidence/T-073/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-074 — terminada

- **Objetivos / requisitos:** OB-005; BI-012, BI-014.
- **Verificado o inspeccionado:** Dashboard estratégico real: seis KPIs, tendencia/hora, rankings origen/destino/rutas, pagos/propinas, filtros y exportación; escritorio/móvil revisados con Edge.
- **Falta:** Ninguno para el alcance de entrega acordado. Entrega HTML conforme a la autorización; no se presenta un PBIP como terminado.
- **Criterio de salida contractual:** Visuales responden a fecha y ambas zonas; unidades, snapshot, fecha de publicación y límites visibles; no se exige mapa.
- **Dependencias:** T-071, T-072. **Sin cierre:** Ninguna.
- **Artefactos previstos:** Página estratégica HTML y medidas/modelo conservados. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C74](evidence/T-074/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-075 — terminada

- **Objetivos / requisitos:** OB-005, OB-007; BI-013 a BI-014, AN-014.
- **Verificado o inspeccionado:** Dashboard operativo con matriz día/hora, calidad global diferenciada, alertas por regla/severidad/estado y detalle real de hipótesis/comprobaciones/limitaciones.
- **Falta:** Ninguno para el alcance de entrega acordado. La referencia insuficiente se muestra como no evaluable y no como ausencia de anomalía.
- **Criterio de salida contractual:** Calidad no aparenta responder a filtros incompatibles; normales/no evaluables y fallos IA distinguibles; detalle de evidencia consultable.
- **Dependencias:** T-071, T-073. **Sin cierre:** Ninguna.
- **Artefactos previstos:** Página operativa HTML, consultas de calidad por regla. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C75](evidence/T-075/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-076 — terminada

- **Objetivos / requisitos:** OB-004, OB-005; PR-007, PR-015 a PR-016, BI-001 a BI-014.
- **Verificado o inspeccionado:** Diecisiete medidas DAX nativas, dieciséis controles SQL/refresh y revisión de navegador, fechas y ambas zonas; tolerancias y vacío conciliados.
- **Falta:** Ninguno para el alcance de entrega acordado. Se reutiliza la prueba DAX existente; no se simula un refresh PBIP.
- **Criterio de salida contractual:** Conteos exactos y tolerancias PR-016 cumplidas; sumas, denominadores y relaciones comprobados, no solo capturas de tarjetas.
- **Dependencias:** T-051, T-074, T-075, T-047. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/powerbi-validation.md`, exportaciones/capturas sanitizadas. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C76](evidence/T-076/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-077 — terminada

- **Objetivos / requisitos:** OB-002, OB-003, OB-008; PR-001 a PR-004, PR-006, DW-001 a DW-018.
- **Verificado o inspeccionado:** CI vigente con SQL Server desde bases vacías, dieciocho migraciones, restricciones/FKs, compuerta 5 %/>5 % y contratos API completos incluido explicación simulada.
- **Falta:** Ninguno para el alcance de entrega acordado. SQLite y mocks no acreditan las comprobaciones SQL.
- **Criterio de salida contractual:** Suites corren desde una DB vacía en SQL Server; cubren 5 %/>5 % y todos los endpoints; no certifican SQL usando SQLite.
- **Dependencias:** T-052, T-059, T-060, T-061, T-067. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `tests/integration/test_warehouse.py`, `tests/integration/api/`, fixtures SQL. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C77](evidence/T-077/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-078 — terminada

- **Objetivos / requisitos:** OB-001, OB-006, OB-008; PR-002, PR-005, PR-009, RNF-003, ARQ-006 a ARQ-007.
- **Verificado o inspeccionado:** Concurrencia, claim/lease/heartbeat, máximo de intentos, checkpoint/replay, rollback y reanálisis reproducibles en suites reales; publicación conservada al fallar.
- **Falta:** Ninguno para el alcance de entrega acordado. Se reutilizan suites verdes y la recuperación mensual histórica; no se interrumpen datos originales nuevamente.
- **Criterio de salida contractual:** Lease recuperado, máximo de intentos respetado, mismos conteos y alertas y snapshot anterior disponible ante fallo.
- **Dependencias:** T-048, T-060, T-077. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `tests/integration/test_recovery.py`, `tests/integration/test_idempotency.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C78](evidence/T-078/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-079 — terminada

- **Objetivos / requisitos:** OB-008; PR-012, SEG-001 a SEG-010, RNF-001.
- **Verificado o inspeccionado:** CI/local sin secretos, control positivo activo, permisos/auth/rutas/SQL/límites y pruebas de contexto/prosa; consulta de dashboards sin llamadas ni exposición de tokens.
- **Falta:** Ninguno para el alcance de entrega acordado. Clave reportada expuesta en chat: riesgo aceptado, no remediado. Excepción exacta solo para clave sintética histórica de test.
- **Criterio de salida contractual:** Ataques de prueba rechazados y límites aplicados; ningún token/secret en Git, imagen, logs o reportes.
- **Dependencias:** T-031, T-052, T-067, T-065, T-014, T-024. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `tests/integration/security/`, `docs/security-validation.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C79](evidence/T-079/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-080 — terminada

- **Objetivos / requisitos:** OB-008; RNF-006, PR-014, SDD-005.
- **Verificado o inspeccionado:** GitHub Actions verde: lint/330 unitarias/secretos/build; SQL Server real, migraciones, 21 alertas simuladas, backup/restore e imagen de aplicación.
- **Falta:** Ninguno para el alcance de entrega acordado. El job SQL no declara pruebas de UI/DAX manuales ni llamadas reales de proveedor.
- **Criterio de salida contractual:** Pipeline completo verde en GitHub con proveedor simulado y datos sintéticos; IA real y Power BI manual no se declaran cubiertos por CI.
- **Dependencias:** T-006, T-077, T-078, T-079. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `.github/workflows/ci.yml`, scripts de CI. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C80](evidence/T-080/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-081 — terminada

- **Objetivos / requisitos:** OB-008; RNF-002, SEG-009.
- **Verificado o inspeccionado:** Runbook actualizado y restauración real a una base nueva con COPY_ONLY/CHECKSUM, DBCC CHECKDB e inventario/snapshots idénticos.
- **Falta:** Ninguno para el alcance de entrega acordado. La prueba restaura un fixture, nunca sobrescribe TransitBI; backups no se versionan.
- **Criterio de salida contractual:** Otra ejecución sigue pasos y restaura sin perder trazabilidad; no hay reset destructivo en arranque; originales preservados.
- **Dependencias:** T-022, T-045, T-067. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `README.md`, `docs/runbook.md`, procedimiento/script de backup. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C81](evidence/T-081/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-082 — terminada

- **Objetivos / requisitos:** OB-001 a OB-006, OB-008; PR-013, RNF-004 a RNF-005, RNF-008, DEC-004.
- **Verificado o inspeccionado:** Mes original completo ingerido/publicado, descarga oficial contrastada; 580320 evaluaciones persistidas reproducidas; tiempo/RSS/CPU/RAM/disco registrados y originales conservados.
- **Falta:** Ninguno para el alcance de entrega acordado. La medición de referencia de solo lectura se separa de la persistencia original; RSS es máximo muestreado.
- **Criterio de salida contractual:** Mes completo termina sin agotar recursos; conteos e integridad verificables; muestras no sustituyen esta ejecución; registrar hash y comparación local/oficial.
- **Dependencias:** T-031, T-048 a T-051, T-059 a T-061, T-077, T-078. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/benchmark.md`, reporte mensual de conciliación, manifiestos. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C82](evidence/T-082/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-083 — terminada

- **Objetivos / requisitos:** OB-001 a OB-008; PR-013, CA-001 a CA-010.
- **Verificado o inspeccionado:** Recorrido: snapshot mensual coherente SQL/API/HTML, explicación real existente revisada en navegador; reinicio de SQL/API/worker con conteos, alertas y publicación persistentes.
- **Falta:** Ninguno para el alcance de entrega acordado. No se repiten llamadas pagadas; el worker quedó con IA deshabilitada para el cierre.
- **Criterio de salida contractual:** IDs consistentes entre API/SQL/Power BI; dos dashboards actualizados; alertas conservadas y servicios recuperados. Si no hay anomalías reales, usar casos controlados separados para demostrar IA.
- **Dependencias:** T-068, T-076, T-078 a T-082. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/end-to-end-validation.md`, evidencia del mes y de refresh. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C83](evidence/T-083/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-084 — terminada

- **Objetivos / requisitos:** OB-005, OB-008; RF-011, BI-015, CA-005.
- **Verificado o inspeccionado:** Ocho preguntas enlazadas a visual, filtro, respuesta y limitación con datos del snapshot real; guion de demostración actualizado.
- **Falta:** Ninguno para el alcance de entrega acordado. No se infiere demanda no atendida, rentabilidad, causalidad ni estacionalidad anual.
- **Criterio de salida contractual:** Ocho preguntas cubiertas sin inferir rentabilidad, demanda no atendida, causalidad o estacionalidad anual.
- **Dependencias:** T-083. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/demo.md`, sección de preguntas de `docs/validation.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C84](evidence/T-084/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-085 — terminada

- **Objetivos / requisitos:** OB-008; SDD-001 a SDD-005, CA-001 a CA-011.
- **Verificado o inspeccionado:** Auditoría de 194 IDs/85 tareas, dependencias, evidencias y once CA bajo contrato 5.1; acta y entregables con límites y riesgo aceptado explícitos.
- **Falta:** Ninguno para el alcance de entrega acordado. La aceptación es técnica de esta entrega HTML; PBIP nativo opcional y clave no rotada no se presentan como remediados.
- **Criterio de salida contractual:** Todos los requisitos tienen tarea, artefacto y evidencia válida; CI verde y validaciones manuales aprobadas. Solo declarar MVP completo con los once CA satisfechos.
- **Dependencias:** T-001, T-084. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `docs/validation.md`, `docs/acceptance.md`, `docs/task-status.csv`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C85](evidence/T-085/validation.json) — SQL/CI/UI/DAX real; simulated AI tests and persisted real AI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-086 — terminada

- **Objetivos / requisitos:** OB-001, OB-002, OB-003, OB-004, OB-005, OB-006, OB-008; RF-001 a RF-003, DAT-001 a DAT-006, DQ-003, API-002, API-009, API-013, API-014, BI-001, BI-014.
- **Verificado o inspeccionado:** Período calendario genérico, DQ-003 mensual, manifiesto v2 y URL oficial, aislamiento de caché/snapshot y selector HTML. 350 unitarias, 39 controles SQL con detector 2032, febrero real conciliado, enero preservado y navegador real; 19 migraciones y CI verde.
- **Falta:** Ninguno para T-086. Esquemas nuevos requieren contrato explícito; sin agregación intermensual. El análisis de cada nuevo snapshot se solicita explícitamente y no se generan explicaciones IA al cargar.
- **Criterio de salida contractual:** Meses arbitrarios, bisiesto/cambio de año, idempotencia y conflicto de hash/mes probados en SQL; febrero real conciliado y enero preservado; selector funcional sin nuevas llamadas IA.
- **Dependencias:** T-085. **Sin cierre:** Ninguna.
- **Artefactos previstos:** src/ingestion/periods.py, módulos de pipeline/API/BI y migración aditiva. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [C86](evidence/T-086/validation.json) — SQL real/multimes/API/UI. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).
