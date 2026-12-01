# T-018 — Fase B verificada

Objetivos: OB-003. Requisitos: DW-006 a DW-007, DW-015.

**Verificado:** Calendario continuo de 32 fechas hasta febrero y 24 horas; roles temporales, DATEFIRST/idioma y reproceso probados.

**Límite:** Ninguno para estructuras/calendario T-018; no inventar fecha/hora desconocida.

Artefactos: sql/migrations/V006__dimensional_core.sql;sql/03_gold.sql.

Criterio de salida: Día ISO independiente de DATEFIRST/idioma; horas 0–23; fechas de destino que crucen a febrero incluidas; no inventar fecha/hora desconocida para el hecho elegible.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
