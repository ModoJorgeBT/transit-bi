# T-011 — Fase B verificada

Objetivos: OB-003, OB-008. Requisitos: ARQ-004, SDD-005, RNF-002.

**Verificado:** Ejecutor Flyway 13.13.0, V001/esquemas y versiones/checksums; alteración rechazada por validate en SQL real.

**Límite:** T-012 prueba aplicación vacía/repetición; no clean/repair/baseline automáticos.

Artefactos: infra/docker/migrate.py;infra/docker/prepare_phase_b.py;sql/migrations/V001__schemas.sql.

Criterio de salida: El ejecutor enumera versiones/checksums y detecta migraciones inconsistentes en pruebas de control. La aplicación real se verificará en T-012.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
