# T-014 — Fase B verificada

Objetivos: OB-008. Requisitos: SEG-002, SEG-004, SEG-006.

**Verificado:** Identidades migrador/worker/API/BI separadas; DDL limitado a base para migrador, permisos de proceso/lectura y denegaciones SQL reales aprobados.

**Límite:** Encolado específico y sus permisos se añaden con T-027; conservar conexión BI autorizada existente.

Artefactos: sql/migrations/V002__roles.sql;sql/migrations/V010__access.sql;infra/docker/prepare_phase_b.py;docs/sql-permissions.md.

Criterio de salida: Cada identidad ejecuta solo operaciones necesarias; usuario Power BI no puede modificar tablas; ningún servicio usa `sa`.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
