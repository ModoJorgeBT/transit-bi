# EV-T-008 — contratos de fuentes y esquema

- Fecha local: 2026-12-01. OB-001/OB-002; DAT-001/DAT-002/DAT-008 a DAT-010 y API-002. Dependencia T-007.
- Código: src/ingestion/contracts.py. Generación: `.\.venv\Scripts\python.exe src/ingestion/contracts.py --write`. Contratos JSON y guía en docs/data_dictionary/contracts; URLs/configuración en infra/docker/config/sources.json.
- Validación real local: `--validate data/raw/yellow_tripdata_2024-01.parquet`. Sus 19 columnas son compatibles, sin extras ni opcionales ausentes; no se modifican bytes ni reglas de elegibilidad.
- PR-001, alcance de esta tarea: ausentes obligatorias/opcionales, extras, incompatibilidad temporal, códigos integrales flotantes/fracciones/NaN/Inf/overflow y NULL; manifiestos estrictos, UTC, UUID y períodos/servicio del MVP. Pruebas sintéticas nuevas más suite existente aprobadas; comandos/resultados y hashes en [validation.json](validation.json).
- Fuente: referencia TLC leída vía herramienta web; extracción HTTP directa no verificada (403 en Python). source-listing.json registra esa limitación y URLs tomadas de spec.md. No se descargó Parquet/CSV ni se verificó la procedencia de los bytes locales.
- Se fijó jsonschema en el lock sin cambiar las tres versiones CLI. La validación CSV completa de T-009 y los endpoints, registro SQL/manifiesto persistido y carga modular son posteriores. No se declara aprobada PR-001 completa, DAT-002 completo ni API ejecutable por estos contratos.
- Estado: terminada para materialización y pruebas del contrato, con las limitaciones anteriores.
