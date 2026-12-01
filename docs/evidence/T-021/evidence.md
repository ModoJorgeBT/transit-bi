# T-021 — Fase B verificada

Objetivos: OB-006, OB-007. Requisitos: DW-012 a DW-013, AN-012 a AN-013, IA-008, IA-012.

**Verificado:** Análisis/evaluaciones/alertas/explicaciones separados; identidad única, contrato IA-012 determinista y estado de explicación independiente probados; worker sin UPDATE de evidencia.

**Límite:** Detector e IA se implementan en fases F/G; definir tablas no acredita su funcionamiento.

Artefactos: sql/migrations/V009__alerts.sql;sql/migrations/V010__access.sql;sql/migrations/V011__alert_contract.sql.

Criterio de salida: Restricciones impiden alertas equivalentes y mantienen explicaciones separadas de la evidencia inmutable.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
