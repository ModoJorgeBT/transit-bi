# T-020 — Fase B verificada

Objetivos: OB-003, OB-004. Requisitos: DW-010 a DW-011, DW-014, DW-018.

**Verificado:** Hecho local conservado y complemento FactTripSnapshot con todas las medidas/flags/FKs e índice snapshot; FactQualityRow admite rechazos sin fecha/hora inventada. Granos/FKs probados.

**Límite:** Cargar/publicar snapshots históricos y conectarlos a consumidores corresponde a T-044 y posteriores.

Artefactos: sql/migrations/V008__facts.sql;sql/03_gold.sql.

Criterio de salida: Granos únicos y referencias inválidas rechazadas; calidad admite filas rechazadas con fecha/zona desconocida.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
