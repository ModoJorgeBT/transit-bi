# T-022 — Fase B verificada

Objetivos: OB-008. Requisitos: ARQ-001, ARQ-003 a ARQ-005, RNF-002.

**Verificado:** Cuatro servicios Compose declarados, dependencias por salud/migración y volúmenes separados; config y migrador real con todas las versiones aprobados.

**Límite:** API/worker quedan en perfil application hasta T-025/T-029; sus arranques no forman parte del criterio T-022.

Artefactos: docker-compose.yml;infra/docker/migrate.py.

Criterio de salida: Validar `docker compose config` y ejecutar SQL/migrador con todas las migraciones. El arranque de API y worker se comprobará en T-025 y T-029, cuando exista su código.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
