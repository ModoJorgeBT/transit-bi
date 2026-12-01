# T-015 — Fase B verificada

Objetivos: OB-001, OB-008. Requisitos: DAT-002, DAT-016 a DAT-017, DAT-020, DW-001, DW-018.

**Verificado:** SourceFile/Job/IngestionRun/Publication creados; hashes, clave idempotente, versión completada, lease y publicación activa única probados.

**Límite:** Procedimientos de transición/claim/recovery y publicación se desarrollan en fases C/D; esta tarea crea las estructuras.

Artefactos: sql/migrations/V003__ops.sql.

Criterio de salida: SQL rechaza hash duplicado, clave incompatible y dos publicaciones activas para igual servicio/período.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
