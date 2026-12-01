# T-019 — Fase B verificada

Objetivos: OB-003. Requisitos: DW-008 a DW-009, DW-014 a DW-015.

**Verificado:** Cuatro dimensiones auxiliares formalizadas; códigos codes-2024-v1 incorporados, -1 preservado, catálogo real de 265 zonas conservado y desconocidos probados.

**Límite:** Proveedor 6 permanece históricamente desconocido; futuras aclaraciones requieren nueva versión.

Artefactos: sql/migrations/V006__dimensional_core.sql;sql/migrations/V007__catalogs.sql;infra/docker/config/catalogs/.

Criterio de salida: Catálogo sin pérdidas, códigos nuevos conservados, NULL/zonas sin correspondencia resuelven a -1; procedencia de etiquetas documentada.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
