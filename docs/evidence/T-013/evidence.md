# T-013 — Fase B verificada

Objetivos: OB-008. Requisitos: ARQ-001 a ARQ-003, RNF-001, SEG-001.

**Verificado:** Imágenes propias Python/ODBC y Flyway construidas y fijadas por ID/digest; imports, pip check y conexión Linux worker real aprobados.

**Límite:** Entrypoints API/worker se implementan en fase C; no se arrancaron servicios inexistentes.

Artefactos: infra/docker/Dockerfile;infra/docker/Flyway.Dockerfile;requirements-linux-py314.lock.

Criterio de salida: Imagen Python se construye, importa dependencias y conecta por ODBC al SQL de prueba; migrador Flyway usa JDBC y valida su versión/digest, sin credenciales embebidas.

Pruebas/comandos/fecha/versiones/digests/hashes: [validation.json](validation.json).
51 controles sobre SQL Server real y 199 unitarias aprobados.
Instalación vacía/repetición/checksum alterado, roles y datos sintéticos revertidos:
[integración común](../phase-b/integration.json).
Imagen Linux/Compose/reinicio y conservación del warehouse:
[adopción común](../phase-b/adoption.json).
Decisión y límites: [ADR-0010](../../adr/0010-additive-flyway-adoption.md).

La base real conserva 2964624 filas Bronze/Silver y 2963720 Gold;
la identidad Power BI conserva SELECT. Los servicios futuros no se simularon.
