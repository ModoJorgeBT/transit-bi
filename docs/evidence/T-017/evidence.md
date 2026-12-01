# T-017 — Fase B verificada

Objetivos: OB-002. Requisitos: DAT-010 a DAT-015, DW-004 a DW-005.

**Verificado:** Silver canónico formalizado desde fuente única; tipos DECIMAL(19,4)/timestamps locales y QualityIssue multicausa/única por fila-regla probados.

**Límite:** Aplicación de reglas adicionales y emisión automática QualityIssue mantienen sus tareas de transformación.

Artefactos: sql/migrations/V005__silver.sql;sql/02_silver.sql.

Criterio de salida: Tipos, nulabilidad y constraints contrastados contra DAT-010; múltiples causas no duplican una misma regla por fila.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
