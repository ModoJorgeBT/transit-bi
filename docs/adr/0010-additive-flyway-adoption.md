# ADR-0010 — Adopción aditiva de Flyway sobre el warehouse existente

Fecha: 2026-12-01. Estado: implementada dentro de la fase B autorizada.
T-011 a T-022; OB-001/002/003/004/006/007/008; ARQ-001 a ARQ-004, DW-001 a DW-018.

## Contexto y alternativas

Power BI ya consume el núcleo de 2,96 millones de filas. Recrear sus tablas o
declarar un baseline sin comprobarlo perdería trazabilidad o disponibilidad.
Duplicar los scripts del ZIP como migraciones divergentes dificultaría mantenerlos.

## Decisión

Crear un historial Flyway independiente en `flyway_history`, inicialmente vacío,
y aplicar migraciones aditivas V001–V011; no usar baselineOnMigrate, repair o clean.
El ejecutor resuelve directivas `@include` desde los SQL canónicos existentes;
Flyway almacena el checksum del SQL expandido, incluyendo todo el procedimiento.
Solo elimina `USE TransitBI` de las copias generadas para permitir pruebas aisladas.

Conservar los objetos BIGINT actuales y la conexión Power BI. Incorporar las tablas
UUID `ops.*`, `bronze.YellowTripRaw`, `bronze.ZoneRaw` y `silver.QualityIssue` para
el cargador modular futuro. No inventar ni backfillear metadatos de tres millones
de filas durante una migración de infraestructura; T-032/T-033 realizan esa adopción.

El hecho actual mantiene su PK `(file_id,source_row)`. El complemento
`gold.FactTripSnapshot` conserva todas sus medidas, flags y FKs, con PK adicional
por snapshot, y `gold.FactQualityRow` admite fechas/horas ausentes y zona -1.
Así se crean las estructuras de T-020 sin reinterpretar las vistas actuales ni
afirmar que ya existe publicación histórica; la carga versionada corresponde a T-044.

T-019 aplica las etiquetas de `codes-2024-v1`, con procedencia de T-010; códigos y
medidas no cambian. API/worker quedan declarados en el perfil `application`, que
se activará en T-025/T-029 cuando existan sus entrypoints; no se simula su arranque.

## Consecuencias y validación

Hay coexistencia explícita del núcleo local y las estructuras de plataforma.
Los scripts canónicos siguen siendo una sola fuente: cambiar uno aplicado hará
fallar validate y requerirá una nueva migración, nunca reparar el historial.
Se verifica en SQL Server real: instalación vacía, repetición, checksum alterado,
constraints, roles, referencias, calendario, conservación del núcleo y persistencia
tras reinicio. Backups/restauración integral siguen en T-078, no se sustituyen por reiniciar.
