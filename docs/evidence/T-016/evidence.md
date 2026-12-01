# T-016 — Fase B verificada

Objetivos: OB-001, OB-002. Requisitos: DAT-004, DW-002 a DW-003.

**Verificado:** Bronze canónico UUID/fila/hash/timestamp y catálogo por versión creados; FK, PK y unicidad probadas con SQL sintético revertido.

**Límite:** Loader modular y adopción de archivos reales en ops/UUID corresponde a T-032/T-033; núcleo BIGINT conservado.

Artefactos: sql/migrations/V004__bronze.sql;sql/01_bronze.sql.

Criterio de salida: Viajes y catálogo se insertan con trazabilidad; insertar la misma clave falla sin duplicar filas.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
