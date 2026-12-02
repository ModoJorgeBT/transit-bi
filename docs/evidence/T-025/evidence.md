# T-025 — verificada

Objetivos: OB-008. Requisitos: API-007 a API-008, ARQ-003.

API real en Compose, live 200 y ready 503 por base ausente/migración pendiente; recuperación a 200 con SQL real.

Límite: No acredita endpoints de negocio posteriores.

Criterio: API arranca en Compose tras migrar; live no llama a proveedores; ready devuelve 503 sin DB o con migraciones pendientes y 200 al recuperarse.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
