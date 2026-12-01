# Desglose conciliado por tarea

Corte documental: 2026-12-01. Plan 5.0.5; contrato spec.md 5.0.0. 85 tareas: 22 en curso, 41 pendientes, 0 bloqueada y 22 terminadas. No es un porcentaje de avance del MVP.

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

## T-023 — pendiente

- **Objetivos / requisitos:** OB-008; RNF-001, SEG-001, SEG-004, SEG-010.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar settings tipados, secretos por entorno, límites de red/tamaño y plantilla de configuración.
- **Criterio de salida contractual:** Configuración inválida falla explícitamente; plantilla sin secretos; límites de 1 GiB y 64 KiB configurables.
- **Dependencias:** T-008, T-013. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `src/api/settings.py`, `.env.example`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-024 — pendiente

- **Objetivos / requisitos:** OB-008; RNF-005, SEG-008.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Añadir logging JSON, request/job/run IDs, tiempos, filas y captura de memoria máxima por etapa.
- **Criterio de salida contractual:** Logs correlacionables; pruebas detectan y redactan tokens, Authorization y cadenas de conexión.
- **Dependencias:** T-023. **Sin cierre:** T-023.
- **Artefactos previstos:** `src/monitoring/observability.py`, `tests/unit/test_logging.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-025 — pendiente

- **Objetivos / requisitos:** OB-008; API-007 a API-008, ARQ-003.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar aplicación FastAPI y endpoints live/ready con comprobación SQL y de migraciones.
- **Criterio de salida contractual:** API arranca en Compose tras migrar; live no llama a proveedores; ready devuelve 503 sin DB o con migraciones pendientes y 200 al recuperarse.
- **Dependencias:** T-022, T-023, T-024. **Sin cierre:** T-023;T-024.
- **Artefactos previstos:** `src/api/app.py`, `api/routes/health.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-026 — pendiente

- **Objetivos / requisitos:** OB-008; SEG-003, SEG-006, API-021.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar bearer tokens reader/operator y CORS deshabilitado por defecto.
- **Criterio de salida contractual:** GET protegido devuelve 401 sin token; reader obtiene 403 en POST; operador accede; comparación en tiempo constante.
- **Dependencias:** T-025. **Sin cierre:** T-025.
- **Artefactos previstos:** `src/api/security.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-027 — pendiente

- **Objetivos / requisitos:** OB-008; API-001 a API-006, API-020 a API-021, SEG-010.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Definir esquemas estrictos, errores uniformes, paginación estable y tratamiento de Idempotency-Key y límites HTTP.
- **Criterio de salida contractual:** UUID/enums/campos extra inválidos producen 422 uniforme; límites/cursor validados; errores no exponen trazas.
- **Dependencias:** T-008, T-025, T-026. **Sin cierre:** T-025;T-026.
- **Artefactos previstos:** `src/api/schemas.py`, `api/errors.py`, `api/pagination.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-028 — pendiente

- **Objetivos / requisitos:** OB-001, OB-008; RF-003, ARQ-006, DAT-016, API-003, DW-018.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar repositorio de trabajos: encolado idempotente, reclamación atómica, lease y heartbeat.
- **Criterio de salida contractual:** Dos consumidores no reclaman el mismo trabajo; misma clave/cuerpo reutiliza y cuerpo diferente produce conflicto.
- **Dependencias:** T-015, T-023, T-024. **Sin cierre:** T-023;T-024.
- **Artefactos previstos:** `src/monitoring/jobs.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-029 — pendiente

- **Objetivos / requisitos:** OB-001, OB-008; ARQ-005 a ARQ-007, DAT-016, RNF-003.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar bucle del worker, despacho por tipo, estados, reintentos y recuperación tras lease expirado.
- **Criterio de salida contractual:** API y worker arrancan con migraciones completas; el fallo de migrador bloquea su arranque. Lease 120 s, heartbeat 30 s y máximo tres intentos verificados con reloj controlado.
- **Dependencias:** T-022, T-028, T-025. **Sin cierre:** T-025;T-028.
- **Artefactos previstos:** `src/monitoring/worker.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-030 — en_curso

- **Objetivos / requisitos:** OB-001; RF-001, DAT-003 a DAT-004, SEG-005.
- **Verificado o inspeccionado:** CLI cargó el archivo local sin exigir red; el original y SHA-256 se conservaron.
- **Falta:** Resolver solo basename permitido, procedencia local_unverified y pruebas traversal/rutas absolutas/enlaces fuera de entrada; el CLI actual no acredita esa interfaz segura.
- **Criterio de salida contractual:** Importación local funciona sin red; rutas absolutas, traversal y enlaces fuera de la carpeta resuelta se rechazan.
- **Dependencias:** T-008, T-023. **Sin cierre:** T-023.
- **Artefactos previstos:** `src/ingestion/local_source.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [B](evidence/bronze/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-031 — pendiente

- **Objetivos / requisitos:** OB-001; RF-001, DAT-001, DAT-007, SEG-005, SEG-010.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar descarga oficial de Parquet por streaming, temporales, redirects permitidos, timeouts y reintentos.
- **Criterio de salida contractual:** Pruebas de red simulada pasan; adquisición oficial controlada registra procedencia; un fallo no deja archivo final truncado.
- **Dependencias:** T-008, T-023. **Sin cierre:** T-023.
- **Artefactos previstos:** `src/ingestion/downloader.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-032 — en_curso

- **Objetivos / requisitos:** OB-001, OB-002; DAT-002, DAT-005, DAT-008, API-021.
- **Verificado o inspeccionado:** Registro hash/mes/conteos y reingesta secuencial que reutiliza file_id=1 sin nuevas filas comprobados.
- **Falta:** Manifiesto UUID/versionado, conflictos de bytes distintos por período, concurrencia e interfaz de Idempotency-Key; HTTP/worker aún ausentes.
- **Criterio de salida contractual:** Hash repetido reutiliza fuente; conflicto conocido o descubierto por worker sigue la semántica HTTP/trabajo de API-021.
- **Dependencias:** T-015, T-030, T-031. **Sin cierre:** T-030;T-031.
- **Artefactos previstos:** `src/ingestion/registry.py`, `data/processed/manifests/`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [B](evidence/bronze/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-033 — en_curso

- **Objetivos / requisitos:** OB-001, OB-002; RF-002, RNF-004, DAT-004, DW-002 a DW-003.
- **Verificado o inspeccionado:** 2964624 viajes por bloques de 10000 y catálogo append-only; posiciones globales continuas, transacción y conteos verificados.
- **Falta:** Loader modular, checkpoints y recuperación por worker; verificar reinicio de fase/concurrencia y manifiesto completo.
- **Criterio de salida contractual:** Tamaño máximo de bloque verificado; original coincide con Bronze; reiniciar una fase no duplica archivo/fila.
- **Dependencias:** T-016, T-029, T-032, T-009. **Sin cierre:** T-029;T-032.
- **Artefactos previstos:** `src/ingestion/bronze_loader.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [B](evidence/bronze/validation.json) — histórica SQL real; [Z](evidence/gold/bootstrap.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-034 — pendiente

- **Objetivos / requisitos:** OB-002; DAT-006, DQ-012.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Calcular hash canónico de contenido y detectar grupos coincidentes conservando todas las filas.
- **Criterio de salida contractual:** Dos filas iguales generan observación en ambas; total de filas no disminuye; hash independiente de su posición.
- **Dependencias:** T-033. **Sin cierre:** T-033.
- **Artefactos previstos:** `src/data_quality/duplicates.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-035 — en_curso

- **Objetivos / requisitos:** OB-002, OB-004; DAT-010 a DAT-015.
- **Verificado o inspeccionado:** Conversión SQL a DECIMAL(19,4), duración en segundos, NULL, signo, overflow y límites cubiertos por pruebas locales.
- **Falta:** Módulo canónico y contrato completo para NaN/infinitos/fracciones de códigos y redondeo de todos los campos; la ruta Parquet/ODBC completa no queda cubierta por todos los casos SQL.
- **Criterio de salida contractual:** Casos nulos, NaN, infinitos, fracciones y overflow verificados; mitad decimal y precisión cumplen el contrato.
- **Dependencias:** T-008, T-017, T-033. **Sin cierre:** T-033.
- **Artefactos previstos:** `src/transformation/canonical.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [S](evidence/silver/validation.json) — histórica SQL real; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-036 — en_curso

- **Objetivos / requisitos:** OB-002; DQ-001 a DQ-004, DAT-011 a DAT-013.
- **Verificado o inspeccionado:** Fechas nulas/fuera de mes, duración <=0 y >86400, frontera exacta y cruce a febrero probados; ninguna fila borrada.
- **Falta:** Formalizar migraciones y evidencia contractual consolidada; completar dependencias de normalización T-035 sin alterar políticas ya verificadas.
- **Criterio de salida contractual:** Igualdad fin/inicio y más de 86 400 segundos rechazan; 86 400 pasa; viaje iniciado en enero y terminado en febrero se evalúa por inicio y duración.
- **Dependencias:** T-035. **Sin cierre:** T-035.
- **Artefactos previstos:** `sql/02_silver.sql`, `src/data_quality/temporal.py` cuando se extraiga el módulo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [S](evidence/silver/validation.json) — histórica SQL real; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-037 — en_curso

- **Objetivos / requisitos:** OB-002, OB-004; DQ-005 a DQ-008, DQ-011.
- **Verificado o inspeccionado:** NULL/negativo de distancia rechaza; cero, negativos monetarios, total NULL y pasajeros irregulares conservan filas con flags; límites y signo original probados.
- **Falta:** Advertencia distancia >200, incidencias monetarias por campo inválido/nulo y cobertura completa DQ-006 a DQ-008 más predicados de KPI.
- **Criterio de salida contractual:** NULL no equivale a cero; negativos pequeños no desaparecen por redondeo; pasajeros 6/7 y advertencias sin rechazo probados.
- **Dependencias:** T-035. **Sin cierre:** T-035.
- **Artefactos previstos:** `sql/02_silver.sql`, `src/data_quality/numeric.py` cuando se extraiga el módulo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [S](evidence/silver/validation.json) — histórica SQL real; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-038 — en_curso

- **Objetivos / requisitos:** OB-002, OB-003; DQ-009 a DQ-010, DW-014.
- **Verificado o inspeccionado:** Gold conserva desconocidos y códigos no nulos; dominios codes-2024-v1 congelados con proveedor 6 desconocido histórico.
- **Falta:** Adoptar catálogos versionados en pipeline e implementar QualityIssue; exclusión de -1 aprobada aún debe aplicarse al detector.
- **Criterio de salida contractual:** Zona inexistente no elimina viaje; código original preservado; no se confunde miembro técnico -1 con LocationID desconocidos que sí existen en el catálogo.
- **Dependencias:** T-009, T-010, T-019, T-035. **Sin cierre:** T-035.
- **Artefactos previstos:** `src/data_quality/references.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética; [C10](evidence/T-010/validation.json) — fuente oficial 2024 retrospectiva y unitarias sintéticas. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-039 — en_curso

- **Objetivos / requisitos:** OB-002, OB-004; DQ-013, DQ-016, DAT-015.
- **Verificado o inspeccionado:** Flag de elegibilidad crítica y flags negativos/NULL/cero disponibles y contrastados para las políticas Silver implementadas.
- **Falta:** Comprobación de componentes a USD 0,02, estado no disponible si opcional ausente y predicados por cada KPI; no están acreditados por flags básicos.
- **Criterio de salida contractual:** Tolerancia USD 0,02 verificada; opcional ausente no se imputa a cero; negativos y distancia cero tienen flags correctos.
- **Dependencias:** T-035, T-036, T-037, T-038. **Sin cierre:** T-035;T-036;T-037;T-038.
- **Artefactos previstos:** `src/data_quality/eligibility.py`, `data_quality/amount_check.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [S](evidence/silver/validation.json) — histórica SQL real; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-040 — en_curso

- **Objetivos / requisitos:** OB-002; RF-008, DW-004 a DW-005, DQ-015.
- **Verificado o inspeccionado:** Todas las filas Silver conservadas, multicausa, UPDATE/INSERT y triggers anti-DELETE probados; bloqueo si Gold existe.
- **Falta:** Reglas adicionales/duplicados, tabla QualityIssue y has_quality_issue global; orquestación modular, versiones y conteo de todas las incidencias distintas.
- **Criterio de salida contractual:** PR-003: todas las filas conservadas, causas múltiples y reproceso sin pérdida; probar un trigger que impida DELETE en una base sintética.
- **Dependencias:** T-017, T-034, T-036 a T-039. **Sin cierre:** T-034;T-036;T-037;T-038;T-039.
- **Artefactos previstos:** `sql/02_silver.sql`, `src/data_quality/pipeline.py` cuando se extraiga el módulo. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [S](evidence/silver/validation.json) — histórica SQL real; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-041 — en_curso

- **Objetivos / requisitos:** OB-002; DAT-018, DQ-014, RF-008.
- **Verificado o inspeccionado:** Conteos recibidos=aceptados+rechazados y Gold=elegibles conciliados; tasa observada 0,030493 %.
- **Falta:** Compuerta persistida de publicación: probar 5 % exacto y >5 %, estado quality_gate_failed y ausencia de publicación parcial; un porcentaje bajo no acredita esos casos.
- **Criterio de salida contractual:** Fixtures con 5 % pasan y con más de 5 % fallan; resultado y diagnóstico persistidos; ninguna publicación parcial.
- **Dependencias:** T-040, T-015. **Sin cierre:** T-040.
- **Artefactos previstos:** `src/data_quality/reconciliation.py`, `infra/docker/config/quality-v1.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [S](evidence/silver/validation.json) — histórica SQL real; [G](evidence/gold/validation.json) — histórica SQL real; [V](evidence/views/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-042 — en_curso

- **Objetivos / requisitos:** OB-003; RF-004, DW-006 a DW-009, DW-014 a DW-015.
- **Verificado o inspeccionado:** Dimensiones pobladas y estables en reproceso; calendario, códigos/zonas y asignaciones de todos los hechos contrastados.
- **Falta:** Catálogos congelados/versionados y procedencia histórica, integración con publicación/migraciones y dependencias pendientes.
- **Criterio de salida contractual:** Cargas repetidas conservan claves; fecha de febrero y desconocidos disponibles; todas las referencias Silver resuelven.
- **Dependencias:** T-018, T-019, T-040. **Sin cierre:** T-040.
- **Artefactos previstos:** `src/transformation/warehouse/dimensions.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética; [Z](evidence/gold/bootstrap.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-043 — pendiente

- **Objetivos / requisitos:** OB-002, OB-003; DW-011, DAT-018.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Cargar FactQualityRow para cada fila recibida, incluidos rechazos y fechas inválidas.
- **Criterio de salida contractual:** Conteo igual al recibido; observados cuentan filas, no incidencias; fecha/hora inválida permanece ausente, sin crear día/hora desconocido; zonas sin correspondencia usan -1 conforme a DW-011/DW-014.
- **Dependencias:** T-020, T-041, T-042. **Sin cierre:** T-041;T-042.
- **Artefactos previstos:** `src/transformation/warehouse/quality_fact.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-044 — en_curso

- **Objetivos / requisitos:** OB-003, OB-004; RF-004, DW-010, DW-014, DW-018.
- **Verificado o inspeccionado:** 2963720 elegibles en hecho, sin rechazados, medidas/flags/claves idénticos a Silver; FKs confiables y PK única.
- **Falta:** Completar dependencias contractuales T-020/T-041/T-042 y formalización de migraciones; la carga local ya está verificada.
- **Criterio de salida contractual:** Conteo igual a elegibles, nueve FKs dimensionales y FK a Bronze válidas, medidas/flags idénticos y PK archivo/fila sin duplicados.
- **Dependencias:** T-020, T-041, T-042. **Sin cierre:** T-041;T-042.
- **Artefactos previstos:** `sql/03_gold.sql`; módulo Python adicional si se necesita. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética; [V](evidence/views/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-045 — en_curso

- **Objetivos / requisitos:** OB-001, OB-003; RF-003, RNF-003, DAT-017 a DAT-021.
- **Verificado o inspeccionado:** Dos construcciones conservan conteos/sumas/claves; fallo sintético después del DELETE revierte hechos, etiquetas y auditoría exitosa.
- **Falta:** Publicaciones históricas versionadas, snapshot activo único y recuperación de plataforma; no se acreditan por el reemplazo local.
- **Criterio de salida contractual:** Reproceso no duplica hechos; un fallo posterior al DELETE restaura hechos y dimensiones anteriores. Esto no acredita snapshots históricos ni API de publicaciones.
- **Dependencias:** T-043, T-044, T-015. **Sin cierre:** T-043;T-044.
- **Artefactos previstos:** `sql/03_gold.sql`, pruebas de rollback; `src/transformation/warehouse/publication.py` futuro. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-046 — en_curso

- **Objetivos / requisitos:** OB-003, OB-004, OB-006; RF-005, DW-016 a DW-018.
- **Verificado o inspeccionado:** 04 y 05 completos; cuatro vistas, nueve comparaciones por fila y rollups/promedios con tolerancia 1e-6; corrupción compensada detectada.
- **Falta:** Vistas semánticas/alertas/calidad por snapshot, migraciones y consumidores pendientes; completar T-021/T-045.
- **Criterio de salida contractual:** Grupos y rollups concilian sin duplicación; promedios correctos; guardas fallan ante corrupción sintética y se detectan diferencias por registro aunque las sumas cancelen. No se promete el resto de vistas por esta fase inicial.
- **Dependencias:** T-021, T-045. **Sin cierre:** T-045.
- **Artefactos previstos:** `sql/04_views.sql`, `sql/05_validate.sql`, helpers y pruebas; formalización en migraciones posterior. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [V](evidence/views/validation.json) — histórica SQL real; [VT](evidence/views/control-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-047 — en_curso

- **Objetivos / requisitos:** OB-004; BI-004 a BI-011, PR-007, PR-015 a PR-016.
- **Verificado o inspeccionado:** Referencias independientes por grupos/rollups verifican las vistas iniciales y promedios firmados.
- **Falta:** Oráculo PR-015 de cuatro tuplas y KPI filtrados por fecha/ambas zonas; conciliación API/DAX y tolerancias PR-016 completas. Vistas firmadas no equivalen a BI-005/BI-008.
- **Criterio de salida contractual:** Oráculo produce 4 viajes, USD 30, promedio USD 15, 5/3 millas, 25 minutos y USD 5/milla, con tolerancias PR-016.
- **Dependencias:** T-005, T-046. **Sin cierre:** T-046.
- **Artefactos previstos:** `tests/integration/reference/metrics.sql`, `tests/integration/test_metric_oracle.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [V](evidence/views/validation.json) — histórica SQL real; [VT](evidence/views/control-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-048 — pendiente

- **Objetivos / requisitos:** OB-001; RF-009, API-003, API-006, API-009, API-021.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar POST de ingestas y conectar el trabajo del worker al flujo Bronze–Silver–Gold.
- **Criterio de salida contractual:** Responde 202 con Location sin esperar el mes; repetición completa 200 reused; conflicto asíncrono persiste como fallo.
- **Dependencias:** T-027, T-029, T-032, T-033, T-040, T-045. **Sin cierre:** T-027;T-029;T-032;T-033;T-040;T-045.
- **Artefactos previstos:** `src/api/routes/ingestions.py`, `transformation/warehouse/ingestion_job.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-049 — pendiente

- **Objetivos / requisitos:** OB-001, OB-002; RF-008 a RF-009, API-010 a API-012.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar consulta de trabajos, ejecuciones y resumen de calidad.
- **Criterio de salida contractual:** Estados, intentos y conteos coinciden con SQL; UUID inexistente devuelve 404; diagnóstico sin secretos.
- **Dependencias:** T-027, T-028, T-040, T-041. **Sin cierre:** T-027;T-028;T-040;T-041.
- **Artefactos previstos:** `src/api/routes/runs.py`, `api/routes/jobs.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-050 — pendiente

- **Objetivos / requisitos:** OB-003; API-013, DAT-020 a DAT-021.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar consulta de publicación activa y estado independiente de análisis.
- **Criterio de salida contractual:** Sin publicación devuelve 404; datos publicados no se invalidan por IA caída o referencia insuficiente.
- **Dependencias:** T-027, T-045, T-021. **Sin cierre:** T-027;T-045.
- **Artefactos previstos:** `src/api/routes/publications.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-051 — pendiente

- **Objetivos / requisitos:** OB-004; API-014, API-020, API-022, SEG-006.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar indicadores escalares por snapshot, rango inclusivo/exclusivo y ambas zonas, con denominadores y unidades.
- **Criterio de salida contractual:** SQL y JSON coinciden; población vacía da conteos 0 y razones null; filtros inválidos 422 y sin SQL libre.
- **Dependencias:** T-027, T-046, T-047. **Sin cierre:** T-027;T-046;T-047.
- **Artefactos previstos:** `src/api/routes/metrics.py`, `transformation/warehouse/metrics.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-052 — pendiente

- **Objetivos / requisitos:** OB-008; PR-006, API-001 a API-014, API-020 a API-022.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Completar pruebas API de datos, OpenAPI, idempotencia, errores, filtros y paginación común.
- **Criterio de salida contractual:** Casos positivos/negativos pasan; contrato exportado no contiene rutas funcionales sin autenticación. Se ampliará con análisis/IA.
- **Dependencias:** T-048 a T-051, T-026, T-027. **Sin cierre:** T-026;T-027;T-048;T-049;T-050;T-051.
- **Artefactos previstos:** `tests/integration/api/test_data_contracts.py`, `docs/data_dictionary/contracts/openapi.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-053 — pendiente

- **Objetivos / requisitos:** OB-006; AN-001, AN-004 a AN-005, SDD-005.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Fijar configuración `anomaly-v1`, esquema de parámetros y hash canónico de reglas.
- **Criterio de salida contractual:** Umbrales y mínimos coinciden con spec; cambiar un parámetro modifica el hash; modo retrospectivo explícito.
- **Dependencias:** T-008, T-005. **Sin cierre:** Ninguna.
- **Artefactos previstos:** `infra/docker/config/anomaly-v1.json`, `docs/data_dictionary/contracts/anomaly-config.schema.json`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-054 — pendiente

- **Objetivos / requisitos:** OB-006; AN-002 a AN-006, DW-017.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Construir buckets completos por hora/zona y referencias de otras fechas con igual day_type, excluyendo la evaluada.
- **Criterio de salida contractual:** Caída a cero visible solo sobre mes publicado; zona -1 excluida y reportada; 5 referencias no evalúan y 6 sí.
- **Dependencias:** T-046, T-053. **Sin cierre:** T-046;T-053.
- **Artefactos previstos:** `src/monitoring/anomalies/reference.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-055 — pendiente

- **Objetivos / requisitos:** OB-006; AN-007, AN-011, PR-008.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar mediana, MAD, score robusto, desvíos y severidad como funciones puras.
- **Criterio de salida contractual:** Casos pares/impares, MAD cero/positivo, referencia cero y umbrales exactos verificados sin redondear antes.
- **Dependencias:** T-005, T-053. **Sin cierre:** T-053.
- **Artefactos previstos:** `src/monitoring/anomalies/statistics.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-056 — pendiente

- **Objetivos / requisitos:** OB-006; RF-006, AN-005 a AN-008.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar regla `demand_hourly`, con soporte de referencia y detección de caída a cero.
- **Criterio de salida contractual:** Referencias 100 y observado 0 generan high; observado 110 normal; mediana menor de 20 no evaluable.
- **Dependencias:** T-054, T-055. **Sin cierre:** T-054;T-055.
- **Artefactos previstos:** `src/monitoring/anomalies/demand.py`, `tests/unit/test_demand.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-057 — pendiente

- **Objetivos / requisitos:** OB-006; RF-006, AN-005 a AN-007, AN-009.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar regla `amount_hourly` sobre suma/conteo elegibles del total.
- **Criterio de salida contractual:** Soporte 29 no evalúa; con 30, referencias USD 20 y observado USD 30 generan medium; negativos no contaminan la población.
- **Dependencias:** T-054, T-055. **Sin cierre:** T-054;T-055.
- **Artefactos previstos:** `src/monitoring/anomalies/amount.py`, `tests/unit/test_amount.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-058 — pendiente

- **Objetivos / requisitos:** OB-006; RF-006, AN-005 a AN-007, AN-010.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar regla `duration_hourly` sobre minutos y soporte elegible.
- **Criterio de salida contractual:** Referencias 10 y observado 20 con soporte suficiente generan high; casos normales y mínimo exacto verificados.
- **Dependencias:** T-054, T-055. **Sin cierre:** T-054;T-055.
- **Artefactos previstos:** `src/monitoring/anomalies/duration.py`, `tests/unit/test_duration.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-059 — pendiente

- **Objetivos / requisitos:** OB-006, OB-007; DW-012 a DW-013, AN-012 a AN-014, IA-012, PR-008 a PR-009.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Orquestar análisis, persistir todas las evaluaciones y crear alertas únicas con evidencia inmutable y resumen determinista.
- **Criterio de salida contractual:** Reanálisis idéntico no duplica; configuración distinta separa análisis; normales/no evaluables visibles; alerta guarda referencias y umbrales.
- **Dependencias:** T-021, T-029, T-056 a T-058. **Sin cierre:** T-029;T-056;T-057;T-058.
- **Artefactos previstos:** `src/monitoring/anomalies/pipeline.py`, `transformation/warehouse/alerts.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-060 — pendiente

- **Objetivos / requisitos:** OB-006; API-003, API-006, API-015 a API-016, API-021.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar POST de análisis y consulta del resultado por analysis_id.
- **Criterio de salida contractual:** Snapshot no publicado/versiones inexistentes se rechazan; API encola y devuelve soportes/estados coherentes.
- **Dependencias:** T-027, T-028, T-059. **Sin cierre:** T-027;T-028;T-059.
- **Artefactos previstos:** `src/api/routes/analyses.py`, `tests/integration/api/test_analyses.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-061 — pendiente

- **Objetivos / requisitos:** OB-007; RF-007, API-004, API-017 a API-018, IA-012.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar listado y detalle de alertas con filtros, cursor y evidencia completa.
- **Criterio de salida contractual:** Paginación sin duplicados en conjunto estable; filtros de severidad/regla funcionan; explicaciones múltiples no multiplican alertas.
- **Dependencias:** T-027, T-059. **Sin cierre:** T-027;T-059.
- **Artefactos previstos:** `src/api/routes/alerts.py`, `tests/integration/api/test_alerts.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-062 — pendiente

- **Objetivos / requisitos:** OB-007; IA-001, IA-003 a IA-005, SEG-007.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Construir paquete mínimo de evidencia y modelo estricto de salida, con lista de referencias permitidas.
- **Criterio de salida contractual:** Paquete sin filas completas/secretos; límites de textos y claves extra comprobados; referencia inventada rechazada.
- **Dependencias:** T-059, T-008. **Sin cierre:** T-059.
- **Artefactos previstos:** `src/ai_agent/evidence.py`, `ai_agent/schemas.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-063 — pendiente

- **Objetivos / requisitos:** OB-007; IA-002 a IA-005, SDD-005.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Crear prompt español versionado y validador; separar prosa de cifras deterministas y tratar textos de datos como contenido.
- **Criterio de salida contractual:** Casos de instrucciones en nombre de zona no otorgan herramientas ni cambian severidad/evidencia; salida inválida no se publica como válida.
- **Dependencias:** T-062. **Sin cierre:** T-062.
- **Artefactos previstos:** `src/ai_agent/prompts/v1.txt`, `ai_agent/validation.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-064 — pendiente

- **Objetivos / requisitos:** OB-007, OB-008; DEC-003, IA-006, SEG-001, SEG-007.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Seleccionar proveedor/modelo, registrar model_config_id, costos y límites y documentar variables secretas necesarias.
- **Criterio de salida contractual:** Configuración registrada sin credenciales; presupuesto y límites comprobables; si falta acceso, integración real queda bloqueada y explícita.
- **Dependencias:** T-023, T-062. **Sin cierre:** T-023;T-062.
- **Artefactos previstos:** `infra/docker/config/models.json`, `docs/ai-provider.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-065 — pendiente

- **Objetivos / requisitos:** OB-007; IA-006, IA-008 a IA-009, RNF-007.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar adaptador de proveedor y simulado, timeout, validación de respuesta, reintentos y telemetría de uso.
- **Criterio de salida contractual:** Hasta tres intentos solo para errores transitorios; 30 s de timeout, 800 tokens y 6 000 caracteres verificados; auth inválida no entra en bucle.
- **Dependencias:** T-063, T-064, T-024. **Sin cierre:** T-024;T-063;T-064.
- **Artefactos previstos:** `src/ai_agent/providers.py`, `tests/unit/test_ai_provider.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-066 — pendiente

- **Objetivos / requisitos:** OB-007; IA-007 a IA-010, RNF-007, DAT-021, PR-010.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar presupuesto de 20 explicaciones, orden estable, caché por versiones/paquete, estados y fallback identificado como template.
- **Criterio de salida contractual:** Alerta 21 queda pending_budget; fallo conserva evidencia; reejecución no cobra ni persiste una explicación válida duplicada.
- **Dependencias:** T-021, T-059, T-065. **Sin cierre:** T-059;T-065.
- **Artefactos previstos:** `src/ai_agent/service.py`, `tests/integration/test_explanations.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-067 — pendiente

- **Objetivos / requisitos:** OB-007; RF-010, API-003, API-006, API-019, PR-006.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Implementar POST de explicación individual y completar contratos API del agente.
- **Criterio de salida contractual:** Reintenta una fallida sin crear nueva anomalía; idempotencia y permisos verificados; OpenAPI actualizado con análisis/alertas/IA.
- **Dependencias:** T-028, T-061, T-066. **Sin cierre:** T-028;T-061;T-066.
- **Artefactos previstos:** `src/api/routes/explanations.py`, `tests/integration/api/test_explanations.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-068 — pendiente

- **Objetivos / requisitos:** OB-007; IA-011, PR-011, CA-008.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Ejecutar integración controlada con proveedor real y revisar cinco explicaciones de las tres reglas, incluyendo alza y caída.
- **Criterio de salida contractual:** Cinco casos cotejados con evidencia y checklist semántico; fixtures permitidos pero proveedor real obligatorio; registrar costo/modelo/prompt.
- **Dependencias:** T-059, T-064 a T-067. **Sin cierre:** T-059;T-064;T-065;T-066;T-067.
- **Artefactos previstos:** `docs/ai-review.md`, manifiestos de explicaciones reales. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-069 — en_curso

- **Objetivos / requisitos:** OB-005; DEC-006, ARQ-008, SEG-002.
- **Verificado o inspeccionado:** Cuenta SELECT dedicada y conexión nativa Desktop confirmada por el usuario: Navegador y tablas visibles con TCP explícito.
- **Falta:** Documentar entorno/formato nativo entregable y refresh; guardar proyecto real y completar dependencias. Ver tablas no acredita importación ni modelo.
- **Criterio de salida contractual:** Prueba de conexión Gold sin DDL/DML y ubicación del archivo de proyecto acordada; licencia o ausencia de app registradas como impedimento.
- **Dependencias:** T-012, T-014, T-046. **Sin cierre:** T-046.
- **Artefactos previstos:** `powerbi/README.md`, `docs/powerbi-environment.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [P](environment/powerbi-connection.json) — histórica SQL real; [PU](environment/powerbi-tcp-diagnostic.json) — confirmación humana y diagnóstico TCP. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-070 — pendiente

- **Objetivos / requisitos:** OB-003, OB-005; BI-001 a BI-003, DW-016.
- **Verificado o inspeccionado:** Inspección documental: descriptor PBIP con artifacts vacío; no hay modelo nativo ni consultas/relaciones verificadas.
- **Falta:** Crear modelo y Power Query con SnapshotId/AnalysisId compatibles, roles geográficos y relaciones 1:*; probar refresh. El placeholder no es una implementación.
- **Criterio de salida contractual:** Inspección de relaciones y refresh consistente; todos los hechos usan el mismo snapshot y análisis compatible, sin relaciones hecho-hecho.
- **Dependencias:** T-069, T-046, T-059. **Sin cierre:** T-046;T-059;T-069.
- **Artefactos previstos:** `powerbi/transit-bi.pbip` o proyecto equivalente, `powerbi/queries/`, `powerbi/model/`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-071 — pendiente

- **Objetivos / requisitos:** OB-004, OB-005; BI-004 a BI-007.
- **Verificado o inspeccionado:** Inspección documental: medidas.dax importado del ZIP contiene fórmulas iniciales sin prueba en Desktop ni poblaciones completas del contrato.
- **Falta:** Implementar medidas core.dax en modelo real, filtros de elegibilidad, cobertura de calidad y oráculo/población vacía. La suma firmada del borrador no sustituye BI-005.
- **Criterio de salida contractual:** Oráculo y población vacía dan resultados del spec; importes no elegibles no cambian el conteo de viajes aceptados.
- **Dependencias:** T-070, T-047. **Sin cierre:** T-047;T-070.
- **Artefactos previstos:** `powerbi/measures/core.dax` y medidas en el modelo. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-072 — pendiente

- **Objetivos / requisitos:** OB-004, OB-005; BI-008 a BI-010.
- **Verificado o inspeccionado:** Inspección documental: el borrador medidas.dax incluye una razón sobre todos los registros; no acredita BI-008.
- **Falta:** Implementar cociente con su población, participaciones y propinas tarjeta; validar SQL/DAX, ALLSELECTED y filtros. No cambiar fórmulas contractuales para aceptar el borrador.
- **Criterio de salida contractual:** Distancia cero excluida solo del cociente correspondiente; filtros seleccionados definen participaciones; no atribuir propinas en efectivo.
- **Dependencias:** T-070, T-047. **Sin cierre:** T-047;T-070.
- **Artefactos previstos:** `powerbi/measures/ratios.dax` y medidas en el modelo. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-073 — pendiente

- **Objetivos / requisitos:** OB-005, OB-007; BI-003, BI-011, IA-012.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Crear medidas de alertas y consulta de explicación única por alerta.
- **Criterio de salida contractual:** Conteo SQL coincide pese a varios intentos IA; controles de filtros solo incluyen dimensiones compatibles con alertas.
- **Dependencias:** T-070, T-061, T-066. **Sin cierre:** T-061;T-066;T-070.
- **Artefactos previstos:** `powerbi/measures/alerts.dax`, consultas de FactAlert. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-074 — pendiente

- **Objetivos / requisitos:** OB-005; BI-012, BI-014.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Construir dashboard estratégico: KPIs, tendencia, hora, rankings de zonas/origen-destino, pagos y propinas.
- **Criterio de salida contractual:** Visuales responden a fecha y ambas zonas; unidades, snapshot, fecha de publicación y límites visibles; no se exige mapa.
- **Dependencias:** T-071, T-072. **Sin cierre:** T-071;T-072.
- **Artefactos previstos:** Página estratégica de `powerbi/transit-bi.pbip` o equivalente. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-075 — pendiente

- **Objetivos / requisitos:** OB-005, OB-007; BI-013 a BI-014, AN-014.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Construir dashboard operativo: matriz día/hora, zonas, calidad y alertas con estados de evaluación/explicación.
- **Criterio de salida contractual:** Calidad no aparenta responder a filtros incompatibles; normales/no evaluables y fallos IA distinguibles; detalle de evidencia consultable.
- **Dependencias:** T-071, T-073. **Sin cierre:** T-071;T-073.
- **Artefactos previstos:** Página operativa del archivo Power BI, consultas de calidad por regla. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-076 — pendiente

- **Objetivos / requisitos:** OB-004, OB-005; PR-007, PR-015 a PR-016, BI-001 a BI-014.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Conciliar cada medida Power BI con API/SQL sobre fixtures y filtros de fecha, origen y destino; exportar resultados.
- **Criterio de salida contractual:** Conteos exactos y tolerancias PR-016 cumplidas; sumas, denominadores y relaciones comprobados, no solo capturas de tarjetas.
- **Dependencias:** T-051, T-074, T-075, T-047. **Sin cierre:** T-047;T-051;T-074;T-075.
- **Artefactos previstos:** `docs/powerbi-validation.md`, exportaciones/capturas sanitizadas. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-077 — en_curso

- **Objetivos / requisitos:** OB-002, OB-003, OB-008; PR-001 a PR-004, PR-006, DW-001 a DW-018.
- **Verificado o inspeccionado:** Suites locales reales y sintéticas de warehouse con integridad, trazabilidad y vistas ejecutadas; hashes del código comparados.
- **Falta:** Suite unificada desde vacío con migraciones/CI, QualityIssue/snapshots, límites 5 %/>5 % y todos los contratos API.
- **Criterio de salida contractual:** Suites corren desde una DB vacía en SQL Server; cubren 5 %/>5 % y todos los endpoints; no certifican SQL usando SQLite.
- **Dependencias:** T-052, T-059, T-060, T-061, T-067. **Sin cierre:** T-052;T-059;T-060;T-061;T-067.
- **Artefactos previstos:** `tests/integration/test_warehouse.py`, `tests/integration/api/`, fixtures SQL. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [B](evidence/bronze/validation.json) — histórica SQL real; [S](evidence/silver/validation.json) — histórica SQL real; [ST](evidence/silver/rule-tests.json) — histórica SQL sintética; [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética; [V](evidence/views/validation.json) — histórica SQL real; [VT](evidence/views/control-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-078 — en_curso

- **Objetivos / requisitos:** OB-001, OB-006, OB-008; PR-002, PR-005, PR-009, RNF-003, ARQ-006 a ARQ-007.
- **Verificado o inspeccionado:** Reingesta Bronze y reconstrucción Gold secuenciales; rollback local ante fallo inyectado verificados.
- **Falta:** Concurrencia, caída/lease del worker, máximo de intentos y reanálisis sin alertas duplicadas; snapshots previos disponibles en la plataforma.
- **Criterio de salida contractual:** Lease recuperado, máximo de intentos respetado, mismos conteos y alertas y snapshot anterior disponible ante fallo.
- **Dependencias:** T-048, T-060, T-077. **Sin cierre:** T-048;T-060;T-077.
- **Artefactos previstos:** `tests/integration/test_recovery.py`, `tests/integration/test_idempotency.py`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [B](evidence/bronze/validation.json) — histórica SQL real; [G](evidence/gold/validation.json) — histórica SQL real; [GT](evidence/gold/rule-tests.json) — histórica SQL sintética. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-079 — en_curso

- **Objetivos / requisitos:** OB-008; PR-012, SEG-001 a SEG-010, RNF-001.
- **Verificado o inspeccionado:** Comprobaciones acotadas de permisos ETL/Power BI, cifrado local y ausencia de administración en las conexiones probadas.
- **Falta:** Suite de seguridad completa: rutas/redirects, tokens, SQL injection, límites, sanitización, contexto IA y escaneo de secretos Git/imágenes; permisos no prueban esos controles.
- **Criterio de salida contractual:** Ataques de prueba rechazados y límites aplicados; ningún token/secret en Git, imagen, logs o reportes.
- **Dependencias:** T-031, T-052, T-067, T-065, T-014, T-024. **Sin cierre:** T-024;T-031;T-052;T-065;T-067.
- **Artefactos previstos:** `tests/integration/security/`, `docs/security-validation.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [P](environment/powerbi-connection.json) — histórica SQL real; [SQL](environment/sql-connection-validation.json) — histórica SQL real; [B](evidence/bronze/validation.json) — histórica SQL real; [S](evidence/silver/validation.json) — histórica SQL real; [G](evidence/gold/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-080 — pendiente

- **Objetivos / requisitos:** OB-008; RNF-006, PR-014, SDD-005.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Completar GitHub Actions con lint, contratos, unitarias, integración SQL, migraciones, build y secretos; publicar artefactos sanitizados.
- **Criterio de salida contractual:** Pipeline completo verde en GitHub con proveedor simulado y datos sintéticos; IA real y Power BI manual no se declaran cubiertos por CI.
- **Dependencias:** T-006, T-077, T-078, T-079. **Sin cierre:** T-077;T-078;T-079.
- **Artefactos previstos:** `.github/workflows/ci.yml`, scripts de CI. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-081 — en_curso

- **Objetivos / requisitos:** OB-008; RNF-002, SEG-009.
- **Verificado o inspeccionado:** Guías locales contienen comandos de entorno y preservación del volumen; solo alcance documental/arranque histórico.
- **Falta:** Runbook completo de migraciones, recuperación y backups; restauración sobre base aislada y reproducción por otra ejecución con trazabilidad.
- **Criterio de salida contractual:** Otra ejecución sigue pasos y restaura sin perder trazabilidad; no hay reset destructivo en arranque; originales preservados.
- **Dependencias:** T-022, T-045, T-067. **Sin cierre:** T-045;T-067.
- **Artefactos previstos:** `README.md`, `docs/runbook.md`, procedimiento/script de backup. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [SQL](environment/sql-connection-validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-082 — en_curso

- **Objetivos / requisitos:** OB-001 a OB-006, OB-008; PR-013, RNF-004 a RNF-005, RNF-008, DEC-004.
- **Verificado o inspeccionado:** Archivo completo procesado; métricas históricas de duración de carga/transformación y conciliación disponibles.
- **Falta:** Benchmark completo CPU/RAM/disco/pico de memoria por etapa, adquisición oficial contrastada y flujo de publicación/análisis/API; métricas parciales no son RNF-008 completo.
- **Criterio de salida contractual:** Mes completo termina sin agotar recursos; conteos e integridad verificables; muestras no sustituyen esta ejecución; registrar hash y comparación local/oficial.
- **Dependencias:** T-031, T-048 a T-051, T-059 a T-061, T-077, T-078. **Sin cierre:** T-031;T-048;T-049;T-050;T-051;T-059;T-060;T-061;T-077;T-078.
- **Artefactos previstos:** `docs/benchmark.md`, reporte mensual de conciliación, manifiestos. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [B](evidence/bronze/validation.json) — histórica SQL real; [S](evidence/silver/validation.json) — histórica SQL real; [G](evidence/gold/validation.json) — histórica SQL real. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).

## T-083 — pendiente

- **Objetivos / requisitos:** OB-001 a OB-008; PR-013, CA-001 a CA-010.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Ejecutar recorrido integral desde entorno documentado: datos, API, análisis, IA, actualización Power BI y reinicio de Compose con persistencia.
- **Criterio de salida contractual:** IDs consistentes entre API/SQL/Power BI; dos dashboards actualizados; alertas conservadas y servicios recuperados. Si no hay anomalías reales, usar casos controlados separados para demostrar IA.
- **Dependencias:** T-068, T-076, T-078 a T-082. **Sin cierre:** T-068;T-076;T-078;T-079;T-080;T-081;T-082.
- **Artefactos previstos:** `docs/end-to-end-validation.md`, evidencia del mes y de refresh. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-084 — pendiente

- **Objetivos / requisitos:** OB-005, OB-008; RF-011, BI-015, CA-005.
- **Verificado o inspeccionado:** Sin evidencia de implementación o ejecución específica para esta tarea; su definición en el contrato no acredita funcionalidad.
- **Falta:** Preparar demostración de las ocho preguntas y registrar para cada una visual, filtro, respuesta y limitación.
- **Criterio de salida contractual:** Ocho preguntas cubiertas sin inferir rentabilidad, demanda no atendida, causalidad o estacionalidad anual.
- **Dependencias:** T-083. **Sin cierre:** T-083.
- **Artefactos previstos:** `docs/demo.md`, sección de preguntas de `docs/validation.md`. Su existencia aislada no prueba funcionamiento.
- **Evidencia funcional:** no disponible para acreditar la tarea.

## T-085 — en_curso

- **Objetivos / requisitos:** OB-008; SDD-001 a SDD-005, CA-001 a CA-011.
- **Verificado o inspeccionado:** Conciliación documental de tareas, requisitos/decisiones y evidencia existente iniciada por instrucción del usuario.
- **Falta:** Auditoría de aceptación final después de T-084: evidencias funcionales completas, once CA, CI y validaciones manuales; esta conciliación no cierra el MVP.
- **Criterio de salida contractual:** Todos los requisitos tienen tarea, artefacto y evidencia válida; CI verde y validaciones manuales aprobadas. Solo declarar MVP completo con los once CA satisfechos.
- **Dependencias:** T-001, T-084. **Sin cierre:** T-084.
- **Artefactos previstos:** `docs/validation.md`, `docs/acceptance.md`, `docs/task-status.csv`. Su existencia aislada no prueba funcionamiento.
- **Evidencia disponible:** [R](evidence/reconciliation/validation.json) — actual estática documental. Alcances y comandos en el [catálogo de evidencia](validation.md#catálogo-de-evidencias).
