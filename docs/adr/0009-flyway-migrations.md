# ADR-0009 — Flyway para migraciones T-SQL

- Fecha: 2026-12-01.
- Estado: aceptada por elección explícita del usuario: Flyway.
- Tareas: T-004; implementación posterior T-011/T-013/T-022.
- Objetivo: OB-008. Requisitos: ARQ-001 a ARQ-003, RNF-002 y SDD-005.

## Contexto y alternativas

El contrato exige scripts SQL versionados, historial y validación de checksums. Alembic encaja con Python, pero requeriría un control adicional de checksums. Un ejecutor propio ampliaría código de infraestructura que habría que mantener y probar. Flyway ofrece migraciones T-SQL con separadores GO y validación de versiones/checksums.

## Decisión

Seleccionar **Flyway Community 13.13.0** como herramienta de migraciones, versión fijada a partir de su [release oficial](https://github.com/flyway/flyway/releases/tag/flyway-13.13.0). Se ejecutará en el servicio `migrate` ya previsto, con imagen propia fijada por digest al implementarlo. API y worker conservarán imagen Python/ODBC; el migrador usará JDBC, no requiere PyODBC.

Los scripts de `sql/migrations/` tendrán nombres Flyway versionados; los ejemplos numéricos de plan.md se adaptarán al formalizar T-011 sin duplicar definiciones. Mantener validación de checksums y `cleanDisabled=true`; no habilitar baseline automático para aceptar sin revisión la base existente. Definir una transición explícita para el warehouse ya cargado, preservando sus datos.

## Consecuencias y validación

Se ajustan ARQ-002 y T-013. Se selecciona una herramienta, sin afirmar que está instalada ni que se aplicaron migraciones. Las pruebas de info/validate/migrate y alteración de checksum sobre SQL Server real pertenecen a T-011/T-012 y a su integración posterior. No se ejecuta clean, reparación de historial ni recreación de la base del proyecto.

Referencias: [SQL Server y sintaxis GO](https://documentation.red-gate.com/fd/sql-server-database-277579330.html), [capacidades Flyway](https://documentation.red-gate.com/fd/feature-summary-165740620.html).
