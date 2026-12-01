# Gold — modelo estrella físico

Contrato: spec.md 4.0.0, ADR-0006. Fuente de DDL y construcción: `sql/03_gold.sql` completo, conservado sin modificaciones respecto del ZIP.

## Grano y dimensiones

`gold.fact_trip` representa **un registro Silver elegible procedente del archivo original**. Su PK compuesta `(file_id,source_row)` mantiene la trazabilidad, incluso cuando distintos registros tienen valores iguales. No afirma que TLC proporcione un identificador de viaje único.

| Dimensión física | Clave | Grano / atributos |
| --- | --- | --- |
| `gold.dim_date` | `date_key` INT YYYYMMDD | Un día; fecha única, año, mes, día, weekday ISO y fin de semana |
| `gold.dim_time` | `time_key` TINYINT 0–23 | Una hora; etiqueta HH:00 y franja del día |
| `gold.dim_zone` | `zone_key` INT | Una zona LocationID del CSV, más miembro desconocido -1; distrito, nombre y servicio |
| `gold.dim_vendor` | `vendor_key` INT | Un código de proveedor, con etiqueta |
| `gold.dim_payment` | `payment_key` BIGINT | Un método de pago, con etiqueta |
| `gold.dim_rate` | `rate_key` BIGINT | Un código tarifario, con etiqueta |

Son seis tablas físicas. Fecha, hora y zona tienen dos roles en el hecho: origen y destino. Al preparar Power BI podrán exponerse consultas/relaciones por rol sin crear dimensiones SQL adicionales.

```mermaid
erDiagram
    DIM_DATE ||--o{ FACT_TRIP : "pickup_date / dropoff_date"
    DIM_TIME ||--o{ FACT_TRIP : "pickup_time / dropoff_time"
    DIM_ZONE ||--o{ FACT_TRIP : "pickup_zone / dropoff_zone"
    DIM_VENDOR ||--o{ FACT_TRIP : vendor
    DIM_PAYMENT ||--o{ FACT_TRIP : payment
    DIM_RATE ||--o{ FACT_TRIP : rate
```

## Hecho y medidas

- Nueve FKs dimensionales: dos de fecha, dos de hora, dos de zona y una de proveedor, pago y tarifa. Además, FK compuesta al registro Bronze.
- Timestamps locales de origen `DATETIME2(6)`; pasajeros `BIGINT NULL`; distancia `DECIMAL(19,4) NOT NULL`; duración `BIGINT` en segundos.
- Nueve importes `DECIMAL(19,4) NULL`: tarifa, extras, impuesto, propinas, peajes, mejora, total, congestión y aeropuerto.
- Cuatro flags Silver sin reinterpretación: importe negativo, total faltante, pasajeros irregulares y distancia cero.
- Índice `IX_fact_demand` por fecha/hora/zona de origen, con total, duración y distancia incluidos.

Importes negativos y NULL no se corrigen ni se convierten a cero. Para conciliación se comparan sumas firmadas y conteos de valores no nulos; las definiciones de KPI de negocio conservan sus propios filtros. Estos importes no representan utilidad o ingresos netos.

## Catálogos y valores desconocidos

El CSV se carga a Bronze mediante INSERT de IDs faltantes, sin DELETE ni sobrescritura. El archivo original y su SHA-256 se conservan. Gold usa -1 cuando no encuentra una zona o recibe código NULL; las ubicaciones que el propio CSV etiqueta como desconocidas conservan su LocationID, distinto del miembro técnico -1.

Códigos nuevos no nulos de proveedor, pago o tarifa conservan su valor y reciben etiqueta Codigo N. Las etiquetas iniciales son las incluidas en el paquete; validar históricamente su significado sigue siendo parte de DEC-005.

Las etiquetas geográficas se mantienen como dimensión tipo 1 con claves estables. No existe historia de nombres en esta estructura física; un cambio de catálogo requiere gestionar su versión explícitamente.

## Transacción y reproceso

`gold.usp_build @file_id` toma el bloqueo de transformación compartido con Silver, carga dimensiones, reemplaza solo los hechos del archivo solicitado, concilia y registra auditoría dentro de una transacción. Si falla, revierte hechos, dimensiones y auditoría. Repetirlo genera otra ejecución auditada, pero no duplica hechos.

El reemplazo DELETE/INSERT se limita a Gold y fue solicitado por el usuario; no borra Bronze ni Silver. Lectores ordinarios pueden esperar bloqueos hasta el commit; no usar NOLOCK para ver estados parciales.

Evidencias de construcción e idempotencia: `docs/evidence/gold/`. Consulta manual independiente de vistas 04: `sql/warehouse/validate_gold.sql`. La carga del modelo no crea todavía vistas analíticas, snapshots históricos ni el reporte PBIP.
