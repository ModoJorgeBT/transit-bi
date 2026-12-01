# EV-T-007 — perfil completo del Parquet local

- Fecha local: 2026-12-01. OB-001/OB-002; DAT-003, DAT-008, DAT-010 y DEC-001. Dependencias T-003/T-004 completas.
- Código: src/ingestion/profile.py. Comando: `.\.venv\Scripts\python.exe src/ingestion/profile.py data/raw/yellow_tripdata_2024-01.parquet --batch-size 10000`.
- Entrada: archivo local enero 2024; SHA-256 c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510. Salida: [profile.json](profile.json) y [data-profile.md](../../data-profile.md).
- Esperado/obtenido: 2 964 624 filas, 19 columnas, metadatos/tipos/códigos/nulos/rangos por bloques acotados; conteos coinciden y hash original sin cambios. Reporte sin filas individuales y categorías con límite/truncamiento explícito. Pruebas sintéticas cubren NULL/NaN/Inf, categorías acotadas, timestamp fuera del rango datetime de Python y cambio de hash durante lectura.
- Procedencia: `local_unverified`; no se descargó otra copia ni se comparó contra bytes oficiales. El perfil no verifica etiquetas históricas, no limpia registros ni sustituye pruebas SQL/DAX.
- Fecha UTC, versiones, comandos y hashes de artefactos en [validation.json](validation.json). Estado: terminada una vez registradas las comprobaciones de perfil y pruebas.
