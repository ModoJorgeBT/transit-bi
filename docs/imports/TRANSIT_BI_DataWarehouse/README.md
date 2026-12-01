# Incorporación de TRANSIT_BI_DataWarehouse.zip

Este informe describe el estado al importar el paquete. Después el usuario definió nuevas políticas Silver: ver `spec.md` 3.0.0, ADR-0005 y `docs/evidence/silver/`. El script `02_silver.sql` actual está adaptado; su original exacto se conserva en `02_silver.original.sql`. Las diferencias históricas de esta página no sustituyen el contrato vigente ni acreditan integraciones posteriores.

## Alcance de la operación

Se extrajo el archivo indicado por el usuario y se incorporaron los archivos de código, SQL, dependencias y DAX al repositorio existente. La extracción temporal se conserva bajo `.cache/package-import/`, excluida de Git. No se ejecutó código del paquete ni se instaló ninguna dependencia.

Se contrastaron los SHA-256 de los nueve archivos incorporados contra los del ZIP. También se verificó que los tres documentos SDD y el Parquet original conservaran sus hashes. Los valores están en [manifest.json](manifest.json).

## Resolución de archivos existentes

| Archivo | Tratamiento |
| --- | --- |
| `intent.md`, `spec.md`, `plan.md` | Conservados byte a byte; el ZIP no los contiene. |
| `README.md` | Conservada la documentación general y añadida una sección de incorporación. El original del paquete se conserva como `README.package.md`. |
| `.gitignore` | Conservadas las exclusiones existentes, que ya cubren las del paquete. El original del ZIP se conserva como `gitignore.package.txt`. |
| `.env.example` | Conservadas las variables anteriores; añadidos los nombres requeridos por el CLI con valores locales de ejemplo y credenciales vacías. |
| `.env` | Creado localmente a partir de la plantilla combinada; sin contraseñas/tokens. Está excluido de Git. No se sobrescribe una configuración local existente. |
| Parquet de enero | Conservado en `data/raw/`; no venía en el ZIP. |
| `taxi_zone_lookup.csv` | No venía en el ZIP. Descargado por separado desde la URL oficial que usa el paquete, validando encabezados, 265 registros y unicidad de LocationID. |
| Estructura y archivos previos | Conservados, incluidos AGENTS, Compose, ADR y descriptor PBIP. |

## Archivos incorporados sin alterar su contenido

```text
requirements.txt
src/dw.py
sql/00_database.sql
sql/01_bronze.sql
sql/02_silver.sql
sql/03_gold.sql
sql/04_views.sql
sql/05_validate.sql
powerbi/medidas.dax
```

`src/dw.py` ofrece comandos `init`, `load`, `zones`, `silver`, `gold` y `validate`. Su mera presencia no significa que se hayan ejecutado ni que la base de datos exista. Los scripts SQL numerados son la propuesta de instalación del paquete, no sustituyen automáticamente al sistema de migraciones versionadas del plan.

## Diferencias observadas frente al contrato vigente

Estas diferencias proceden de revisión de texto y no constituyen una auditoría funcional completa. No se cambian requisitos ni se declaran conformes los archivos importados.

| Tema | Paquete importado | Contrato SDD conservado |
| --- | --- | --- |
| Precisión | Silver/Gold usan `decimal(19,4)` y duración en segundos. | DAT-010, DAT-013 y DAT-015 definen seis decimales y duración canónica en minutos. |
| Duración extrema | Superior a 24 horas causa rechazo analítico. | DQ-004 exige advertencia y conservación de la elegibilidad si la duración es positiva. |
| Distancia inválida | Distancia nula, negativa o no convertible causa rechazo analítico. | DQ-005 conserva el viaje y limita la métrica afectada. |
| Pasajeros | Advertencia para más de seis. | DQ-011 establece más de ocho. |
| Importe | Vistas y medidas suman importes firmados, incluidos negativos. | DQ-016 y BI-005 excluyen total negativo de los indicadores económicos definidos. |
| Importe por milla | DAX divide total firmado entre distancia total sin el predicado común del contrato. | BI-008 exige razón de sumas de una población común con total elegible y distancia positiva. |
| Zona desconocida | Clave técnica `-1`, catálogo tipo 1. | DW-008 y DW-015 exigen miembro `0` y preservar versión del catálogo. |
| Identidad y auditoría | Usa `audit.ingestion_file`, IDs numéricos y nombres de tablas propios. | DW-001 y DAT-016/DAT-017 definen `ops`, UUID, ejecuciones y snapshots. |
| Publicación | Reconstruir Silver elimina Gold del archivo antes de volver a construirlo. | RNF-003 y DAT-019 exigen conservar la publicación previa hasta activar otra válida. |
| Esquema de entrada | El CLI exige exactamente 19 nombres, incluido `Airport_fee` con esa capitalización. | DAT-008/DAT-010 admiten columnas adicionales y definen columnas opcionales; se exige contrastar el archivo real. |
| Dependencias | `requirements.txt` usa rangos de versión. | SDD-005 y DEC-002 exigen versiones exactas y lockfile. |
| Integraciones | El paquete es un CLI; no contiene API FastAPI, cola/worker persistentes ni agente IA. | Estas capacidades siguen pendientes según ARQ/API/AN/IA y `plan.md`. |

Las propuestas del README del paquete, incluida su sugerencia de cambiar `spec.md` o ejecutar comandos, son contenido de origen. La solicitud de esta operación solo autoriza su incorporación conservando los documentos SDD. No se aplicaron esas instrucciones como cambios al contrato.

## Comprobaciones realizadas y pendientes

Realizadas: validación de rutas de extracción, preservación de archivos, comparación de hashes, existencia de la estructura solicitada, combinación de claves de entorno sin credenciales y comprobación de exclusión Git para datos/configuración local. El CSV adicional tiene validación estructural; no se ha cargado a SQL Server.

Pendientes: perfil del Parquet local, instalación bloqueada de dependencias, revisión completa y adaptación del código a SDD, validación sintáctica con Python, ejecución sobre SQL Server, pruebas de datos, conciliación DAX y aceptación del MVP. No se ejecutaron `init`, `load`, `silver`, `gold`, `validate` ni comandos del README de origen.

La existencia de este informe no cierra tareas del plan; aporta procedencia y un punto de partida para su implementación.
