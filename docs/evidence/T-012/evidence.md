# T-012 — Fase B verificada

Objetivos: OB-008. Requisitos: ARQ-001 a ARQ-004, SEG-004, SEG-009.

**Verificado:** SQL Server cifrado/loopback con volumen; once migraciones desde vacío y repetidas; datos reales persistentes tras reinicio.

**Límite:** Backup/restauración integral se conserva en T-078; reinicio no la sustituye.

Artefactos: docker-compose.yml;docs/operations.md.

Criterio de salida: SQL responde cifrado; migrar desde vacío y repetir no duplica objetos; versión registrada y datos persistentes tras reinicio; puerto solo loopback.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
