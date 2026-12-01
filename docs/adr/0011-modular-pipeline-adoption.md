# ADR-0011 — Pipeline modular y publicación compatible

Fecha: 2026-12-01. Estado: implementación autorizada de T-030 a T-047 y sus dependencias.

## Contexto y alternativas

Las tablas y vistas usadas por Power BI están pobladas. Repetir su implementación
o sustituir su esquema rompería consumidores; limitarse a cerrar tareas por su
existencia dejaría sin resolver UUID, checkpoints, incidencias y compuerta.

## Decisión

Conservar los SQL canónicos 01–05. Añadir registro y puente SourceLegacyMap,
Bronze UUID con checkpoint de fila y hash de contenido, clasificador modular
con todas las reglas DQ y upsert de Silver sin DELETE. Las filas no representables
en los tipos SQL conservan además su representación fuente en SourceException;
el Parquet original sigue siendo referencia sin pérdida. Su hash se comprueba
antes y después de cargar. La transformación vuelve a leerlo por bloques.

Los posibles duplicados se agrupan por archivo/hash y se advierten en todas
sus filas, sin deduplicar. Incidencias tienen unicidad run/fila/regla; varias
afectaciones de una regla se conservan en su razón. El comparador de componentes
no imputa columnas opcionales ni reconstruye el importe oficial.

La publicación ejecuta la compuerta SQL antes del reemplazo, invoca el Gold
canónico y añade snapshot de viajes y calidad en la misma transacción. Se
mantiene el hecho actual para Power BI y se conservan versiones de hechos
anteriores. Archivo/versiones ya publicados reutilizan el resultado; los cambios
de versiones generan otro run/snapshot sin multiplicar el activo.

La entrada por worker utiliza una cola persistente, lease 120 s y heartbeat
30 s; una exclusión SQL global impide dos procesos de datos. La publicación
verifica la propiedad y vigencia del lease. No se confía en tareas en memoria
para garantizar recuperación o idempotencia.

## Consecuencias y evidencia

Se amplía la fase C exclusivamente para las dependencias de estas tareas:
settings, logs, salud, cola y worker. Autenticación y contratos HTTP completos
siguen en T-026/T-027; no se certifican por los endpoints de salud.

La fuente oficial de enero se contrastó de nuevo y coincide con el hash del
original local. Las pruebas SQL se ejecutan en bases aisladas con fixtures,
incluido 5 % exacto, rechazo superior, rollback tras reemplazo y recuperación
de lease. PR-015 se prueba directamente en un modelo SQL sintético, sin pasar
por Silver ni cambiar el rechazo de distancia NULL. Evidencia en
`docs/evidence/pipeline/`; las validaciones anteriores mantienen su alcance histórico.
