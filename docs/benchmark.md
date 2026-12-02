# Benchmark del mes completo

Fuente original y copia oficial: SHA-256 `c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510`; 2,964,624 registros. La comparación completa de diecinueve columnas y el checkpoint de lotes de 10,000 se reutilizan desde `evidence/pipeline/monthly-ingestion.json`. No se vuelve a descargar ni insertar el mes para cambiar su evidencia.

Publicación real: 2,963,720 viajes, 2,964,624 filas de calidad y 904 rechazos; total firmado USD 79411248.8500. Gold y originales conservados. Evidencia: `evidence/pipeline/monthly-publication.json` y `evidence/final/delivery.json`.

Análisis persistido del mes: 580,320 buckets/regla, 1,793 alertas; duración SQL registrada 228.191 s. La nueva medición de referencia de solo lectura reprodujo exactamente los flags persistidos en 16.443 s, CPU de proceso 15.109 s y RSS máximo muestreado 97.74 MiB. No se modificaron reglas, datos ni explicaciones y no hubo llamadas al proveedor.

Equipo: 12 CPU lógicas, RAM física 31.64 GiB y disco libre 183.73 GiB al registrar la medición; Windows 11, Python 3.14.7, SQL Server 2022 Docker. El refresh HTML/SQL real está medido en `evidence/bi/refresh.json`.

Límites: RSS se muestrea cada 50 ms y corresponde al proceso Python medido, no a todo SQL Server/Power BI. La medición de referencia no sustituye ni inventa el pico de memoria de la carga histórica. El tiempo de persistencia original y el nuevo tiempo de cálculo se informan por separado; no se suman como si fueran una sola ejecución. No se promete el mismo rendimiento en otro equipo.
