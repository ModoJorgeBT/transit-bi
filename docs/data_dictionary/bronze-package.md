# Bronze — estructura del paquete ejecutado

Referencia: `sql/00_database.sql` y `sql/01_bronze.sql`, ejecutados completos sin cambiar sus bytes respecto del ZIP. Esta es la estructura local del paquete autorizado por el usuario; sus nombres técnicos no equivalen todavía a la implementación completa de DW-001 a DW-003 de `spec.md`.

## Objetos y grano

| Objeto | Grano / función | Clave |
| --- | --- | --- |
| `audit.ingestion_file` | Un archivo registrado; nombre, SHA-256, mes, conteos esperado/cargado y fecha UTC | `file_id` BIGINT IDENTITY; SHA-256 único y mes único |
| `bronze.yellow_trip_raw` | Una fila del archivo Parquet original | PK compuesta `(file_id, source_row)`; FK a `audit.ingestion_file` |
| `bronze.taxi_zone_raw` | Una ubicación del catálogo CSV | `LocationID` INT positivo |
| `audit.etl_run` | Una ejecución exitosa por archivo y capa | `run_id` BIGINT IDENTITY; FK a `audit.ingestion_file` |

El script crea primero `audit.ingestion_file` y después las tablas que la referencian. Las 19 columnas originales del Parquet se conservan en la tabla de viajes, además de las dos columnas de procedencia.

## Clave de trazabilidad

`file_id` identifica el archivo registrado y `source_row` su posición global de base 1. La numeración continúa a través de los lotes Python y de los grupos físicos del Parquet. Por ejemplo, `(1, 10001)` refiere a la primera fila del segundo bloque cuando el tamaño es 10 000.

La tabla de archivos sí usa IDENTITY para asignar `file_id`; la tabla de viajes no depende de un IDENTITY independiente como única clave. La PK compuesta permite rastrear el origen de cada fila y evita insertar dos veces la misma posición del mismo archivo. No es un identificador de viaje único de TLC y no justifica borrar registros de contenido coincidente.

## Columnas originales y tipos Bronze

| Columnas | Tipo de almacenamiento |
| --- | --- |
| `VendorID`, `PULocationID`, `DOLocationID` | INT NULL |
| `tpep_pickup_datetime`, `tpep_dropoff_datetime` | DATETIME2(6) NULL; hora local de origen |
| `passenger_count`, `RatecodeID`, `payment_type` | BIGINT NULL |
| `store_and_fwd_flag` | NVARCHAR(20) NULL |
| `trip_distance`, `fare_amount`, `extra`, `mta_tax`, `tip_amount`, `tolls_amount`, `improvement_surcharge`, `total_amount`, `congestion_surcharge`, `Airport_fee` | FLOAT NULL |

Los importes y la distancia no se convierten a DECIMAL en esta capa del paquete. Las reglas de limpieza/elegibilidad no se aplican al cargar Bronze. NaN e infinitos no representables en SQL Server causan error de carga en el CLI, en lugar de una corrección silenciosa.

## Transacción, permisos y validación

El CLI lee por bloques de 10 000 filas y utiliza `fast_executemany`, manteniendo una transacción por archivo. Los mensajes de avance no indican persistencia definitiva: solo el commit posterior a la comprobación de conteo/hash confirma la carga.

El rol `transit_bronze_loader` concede a `transit_app` SELECT/INSERT/UPDATE sobre el registro de archivos, SELECT/INSERT sobre viajes y ejecuciones, y SELECT sobre el catálogo. No concede sysadmin, db_owner, creación de bases o DELETE sobre viajes. `sa` se reserva al bootstrap de los scripts y permisos.

La comprobación reproducible está en `tests/integration/validate_bronze.py`. Verifica conteos, hash, PK/FK, continuidad de posiciones, auditoría y muestras de los 19 campos contra el Parquet original, sin modificar datos. Los resultados se guardan en `docs/evidence/bronze/validation.json` cuando la validación termina satisfactoriamente.

En este alcance no se ejecutan `02_silver.sql` a `05_validate.sql` ni se carga automáticamente el catálogo de zonas. No utilizar `src/dw.py init` para repetir este paso: ese comando también ejecuta Silver, Gold y vistas.
