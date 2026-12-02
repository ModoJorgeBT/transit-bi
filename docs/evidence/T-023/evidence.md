# T-023 — verificada

Objetivos: OB-008. Requisitos: RNF-001, SEG-001, SEG-004, SEG-010.

Settings tipados, secretos enmascarados, límites y endpoint SQL local validados.

Límite: Contratos HTTP de negocio y autenticación continúan en T-026/T-027.

Criterio: Configuración inválida falla explícitamente; plantilla sin secretos; límites de 1 GiB y 64 KiB configurables.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
