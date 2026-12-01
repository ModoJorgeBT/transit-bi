# Creaci?n y validaci?n de Bronze

Fecha: 2026-12-01. Estado: ejecuci?n local solicitada completada; conformidad total del MVP pendiente.

## Resultado

| Comprobaci?n | Resultado |
| --- | --- |
| Motor / base | SQL Server Docker / TransitBI |
| Scripts originales completos | 00_database.sql (3 batches) y 01_bronze.sql (5 batches) |
| Cuenta de carga | transit_app; sin sysadmin, db_owner ni creaci?n de bases |
| Archivo / per?odo | yellow_tripdata_2024-01.parquet / 2024-01-01 |
| file_id | 1 |
| Filas del Parquet / filas Bronze | 2964624 / 2964624 |
| Bloque Python | 10000 filas con fast_executemany |
| Tiempo de carga observado | 383.334 segundos; sin incluir bootstrap ni validaci?n |
| Posiciones source_row | 1 a 2964624, continuas y ?nicas por archivo |
| Clave primaria | (file_id, source_row) |
| Auditor?a Bronze tras repetir el comando | 1 ejecuci?n exitosa; sin filas nuevas |
| Muestreo fuente contra SQL | 8 posiciones x 19 campos; 0 diferencias |
| Comprobaciones autom?ticas | 18 aprobadas de 18 |
| Cat?logo de zonas en SQL | 0 filas; tabla creada, carga CSV pendiente |

SHA-256 del Parquet original conservado:

```text
c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510
```

## Ejecuci?n y evidencia

1. `infra/docker/initialize_bronze.py` comprob? los hashes del ZIP y ejecut? ambos archivos completos en orden. Us? sa solo para bootstrap, cre? el usuario de base y el rol acotado transit_bronze_loader. Ver [bootstrap.json](bootstrap.json).
2. Se ejecut? `.venv/Scripts/python.exe -u src/dw.py load data/raw/yellow_tripdata_2024-01.parquet --month 2024-01-01` con transit_app. La transacci?n se confirm? despu?s de comprobar conteos y hash. Ver [salida de carga](load-output.txt) y [m?tricas](load-metrics.json).
3. Se repiti? el mismo comando: devolvi? el file_id existente e indic? que no insert? nada. Ver [salida de reingesta](replay-output.txt).
4. Se ejecut? `.venv/Scripts/python.exe -u tests/integration/validate_bronze.py`. Ver [resultados estructurados](validation.json) y [salida](validation-output.txt).

La validaci?n comprueba conteos, registro por hash, mes, columnas, PK ?nica habilitada, FK confiable, referencias sin hu?rfanos y permisos. La PK ?nica de enteros, N filas y l?mites 1/N prueban la continuidad de posiciones; el contenido completo no se compar? fila por fila. Se contrastaron los 19 campos en posiciones que cubren primer/?ltimo registro, l?mite de lote y los tres grupos Parquet: [1, 10000, 10001, 1048576, 1048577, 2097152, 2097153, 2964624].

No se eliminaron registros con valores inusuales ni se transformaron importes. No se carg? el CSV de zonas y no se ejecutaron 02_silver.sql, 03_gold.sql, 04_views.sql ni 05_validate.sql. Para revisar solo Bronze desde VS Code est? disponible `sql/staging/validate_bronze.sql`.

## Trazabilidad y l?mites

Objetivos: OB-001, OB-002, OB-003 y OB-008. Capacidades verificadas: carga original por lotes, trazabilidad archivo/fila, auditor?a y reingesta secuencial. Relacionadas con RF-002, RF-003, RF-008, RNF-004, DAT-004/DAT-005 y DW-002/DW-018.

El usuario autoriz? expresamente la ejecuci?n de los scripts del ZIP. El esquema audit, IDs num?ricos y nombres del paquete no sustituyen autom?ticamente los contratos ops/UUID, versiones de cat?logo, cola/worker y migraciones de spec.md. T-011, T-014, T-016, T-032, T-033, T-077 y T-078 tienen avances parciales; no se declaran terminadas. La reingesta probada es secuencial, sin pruebas de concurrencia o interrupci?n. El tiempo observado no es un SLA ni el benchmark completo RNF-008.

Fuentes y hashes de artefactos: [artifacts.json](artifacts.json). Las credenciales y el Parquet siguen excluidos de Git.
