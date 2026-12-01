# Contratos de fuente — T-008

OB-001/OB-002; DAT-001/DAT-002/DAT-008 a DAT-010 y API-002. Versión `yellow-2024-v1`; manifiesto `source-manifest-v1`; configuración `sources-v1`; referencia de negocio spec.md 5.0.0.

- `yellow-2024.schema.json` valida un **descriptor del esquema Arrow**, no filas JSON. Hay 17 columnas obligatorias y 2 opcionales (`congestion_surcharge`, `Airport_fee`), tipos compatibles y nombres únicos. Columnas adicionales se reportan sin incorporarlas a métricas ni eliminarse del Parquet original. Que una columna sea obligatoria no determina si sus valores NULL son elegibles en Silver.
- `source-manifest.schema.json` exige UUID, fuente/tipo, archivo basename, período, bytes, SHA-256, adquisición UTC, esquema físico, filas y versiones. Se separan adquisición local (`local_unverified`, sin URL) y oficial (`official_download`, URL fijada para el tipo). No se inventa una fecha de adquisición original para el archivo local: T-008 materializa el contrato y usa ejemplos sintéticos en pruebas; el registro real completo pertenece a T-032.
- `infra/docker/config/sources.json` fija las URLs de spec.md y el host de descarga permitido. La página oficial es [TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page). Leer el portal no demuestra que el archivo local coincida con una descarga; su procedencia sigue sin verificar.

Para los tres JSON de T-008, la única fuente de generación es `src/ingestion/contracts.py`. Regenerar con `.\.venv\Scripts\python.exe src/ingestion/contracts.py --write`. Las pruebas comparan los tres JSON con el generador, validan JSON Schema Draft 2020-12 y ejecutan los contratos contra fixtures y el esquema real local. `jsonschema` está fijado con hashes en el extra data del lock; se usa un registro sin recuperación remota y comprobación explícita de UTC con sufijo Z.

Para comprobar metadatos de un Parquet: `.\.venv\Scripts\python.exe src/ingestion/contracts.py --validate data/raw/yellow_tripdata_2024-01.parquet`.

Los códigos flotantes integrales son estructuralmente compatibles; fracciones, NaN, infinitos y desbordamientos se observan por fila sin redondear ni modificar la fuente. `code_observations` informa conteos para preparar esa validación. No aplica todavía el pipeline Silver ni transforma el contenido. Los timestamps con offset no se aceptan como hora local sin una nueva decisión de contrato.

El CLI legado del ZIP sigue exigiendo exactamente sus 19 columnas. Los nuevos contratos no se conectan silenciosamente a esa ruta: la adopción en registro/carga modular se realizará en T-032/T-033. T-009 completó el contrato CSV (`zones.schema.json`, generado por `src/ingestion/zones.py:zone_contract`), unicidad y casos inválidos; su manifiesto real registra una descarga oficial de 265 zonas idéntica por hash al CSV original. No se declara toda PR-001 aprobada por estas tareas. Tampoco se implementan endpoints HTTP/422 por materializar su contrato de entrada.

Catálogos de códigos de 2024 congelados en T-010: [decisiones y límite temporal](../../catalog-decisions.md). La evidencia distingue fuente retrospectiva de 2024 y proveedor 6 históricamente desconocido.
