# TRANSIT BI | Data Warehouse NYC Yellow Taxi

Laboratorio local SQL Server 2019/2022+, Python 3.11+ y Power BI Desktop. Los SQL se pueden ejecutar individualmente desde VS Code (extensión MSSQL) o mediante el CLI. El Parquet original no se incluye en el ZIP. Metadatos inspeccionados: 2.964.624 filas, 19 columnas, 3 row groups; archivo de enero de 2024. No se inspeccionaron valores individuales en el entorno de preparación; los conteos de calidad se obtienen al ejecutar los scripts.

## Preparación (PowerShell, desde el directorio raíz)

1. Ten una instancia SQL Server iniciada y ODBC Driver 18 instalado. Si usas autenticación integrada, establece `SQL_AUTH=windows` y el nombre de tu instancia. Si usas Docker, publica el puerto 1433 y configura su contraseña. No hace falta una segunda instancia si ya tienes una.
2. Copia el Parquet original a `data/raw/yellow_tripdata_2024-01.parquet`.
3. Ejecuta:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edita `.env` con tus credenciales. `SQL_TRUST_CERT=yes` solo para entorno de desarrollo con certificado autofirmado. En producción, usa un certificado verificable y `no`.

## Ejecución paso por paso

```powershell
.\.venv\Scripts\python.exe src/dw.py init
.\.venv\Scripts\python.exe src/dw.py load data/raw/yellow_tripdata_2024-01.parquet --month 2024-01-01
.\.venv\Scripts\python.exe src/dw.py zones --download
```

Si no puedes descargar el catálogo, obtén el CSV en https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page y guárdalo en `data/raw/taxi_zone_lookup.csv`; luego ejecuta `src/dw.py zones` con el mismo intérprete. La carga Bronze es por lotes en una sola transacción; puede requerir varios GB libres para datos e índices/log. No interrumpas el proceso innecesariamente. El CLI informa el `file_id`, que en una base nueva será normalmente 1. Puedes consultarlo con `SELECT * FROM audit.ingestion_file;`.

```powershell
# Sustituye 1 por el file_id que imprimió la carga.
.\.venv\Scripts\python.exe src/dw.py silver --file-id 1
.\.venv\Scripts\python.exe src/dw.py gold --file-id 1
.\.venv\Scripts\python.exe src/dw.py validate
```

Alternativa manual T-SQL: ejecuta los scripts 00 a 04 en orden; para transformar usa `EXEC silver.usp_build @file_id=1;` y `EXEC gold.usp_build @file_id=1;`, luego ejecuta 05. No uses ambas vías para inicializar simultáneamente. Reprocesar Silver elimina Gold de ese archivo en la misma transacción para evitar publicar hechos obsoletos; ejecuta Gold después. No se sobrescribe un archivo revisado de un mes existente. El identificador técnico es (file_id,source_row), no una identidad de viaje real. No se deduplican registros idénticos por valores porque no hay ID de viaje. El catálogo se actualiza como dimensión de tipo 1; se conserva el historial de viajes pero no el historial de nombres de zonas.

## Política de calidad (propuesta para validar en spec.md)

- Bronze conserva las 19 columnas y añade metadatos de procedencia. Los timestamps se tratan como hora local tal como se reciben; no se convierte a UTC. FLOAT refleja los campos double del origen. NaN/Inf no soportados generan error explícito.
- Silver conserva cada fila, convierte importes y distancia a DECIMAL(19,4), calcula duración por segundos y marca errores. Rechazo analítico: fecha faltante, inicio fuera del mes declarado, duración no positiva o superior a 24 horas, distancia nula/negativa/no convertible. El límite de 24h es una decisión de negocio provisional.
- Importe negativo, importe total faltante, pasajeros nulos/no positivos/más de seis y distancia cero se marcan; no causan rechazo automático. Los valores de pasajeros se conservan. Los importes negativos no se convierten a positivos. No se imputan importes desconocidos con cero. Las tarifas se redondean a cuatro decimales para el modelo analítico.
- Gold contiene solo registros elegibles, con fecha/hora, zonas, proveedor, tipo de pago y tarifa. Las zonas ausentes en el catálogo usan clave -1; sus códigos originales siguen en Silver y Bronze. Códigos de proveedor/pago/tarifa no catalogados se preservan con etiqueta genérica.
- Las sumas son importes reportados en USD, no ingresos netos de una empresa ni ganancias. Los indicadores no demuestran viajes únicos. La fuente es histórica, no datos en tiempo real.
- Reconciliación: Bronze = Silver total; Silver total = elegible + rechazado; Gold = Silver elegible. Las reglas y conteos reales se observan con `05_validate.sql`.

## Power BI

Importa `gold.fact_trip`, `gold.dim_date`, `gold.dim_time`, `gold.dim_zone`, `gold.dim_vendor`, `gold.dim_payment` y `gold.dim_rate`. En Power Query, renombra las consultas de acuerdo con los nombres sin esquema. Duplica las consultas dim_zone, dim_date y dim_time para roles de origen/destino; crea relaciones 1:* unidireccionales de dimensión a hecho, con claves de cada rol. Marca las dimensiones de fecha como tablas de fechas con calendar_date. Crea las medidas una por una de `powerbi/medidas.dax` (ajusta el nombre de la tabla si corresponde). Para el agente IA, usa `gold.v_hourly_zone` y construye después una rejilla completa fecha/hora/zona para distinguir cero viajes de datos faltantes. No mezcles hechos y agregados en una misma medida.

## SDD y Git

`git add sql src powerbi requirements.txt README.md .env.example .gitignore` (nunca .env ni Parquet). Revisa los scripts antes de ejecutar. Añade a spec.md las decisiones de calidad y a plan.md las tareas de reconciliación. La automatización CI y el aprovisionamiento Terraform quedan fuera de este paquete.

## Estado de validación

El código Python se revisa sintácticamente; el entorno de preparación no tiene una instancia SQL Server, Docker ni PyArrow disponibles para ejecutar el pipeline completo. Debe probarse en tu entorno. Los DDL condicionales no constituyen un sistema de migraciones de esquemas existentes.
