# Catálogos congelados de enero de 2024 — T-010

OB-002/OB-003; DQ-010, DW-009, DW-015 y DEC-005. Versión `codes-2024-v1`.

Se contrastaron **todos** los códigos del perfil completo de 2 964 624 viajes,
sin muestreo ni categorías truncadas. Las cuatro configuraciones bajo
`infra/docker/config/catalogs/` conservan código, etiqueta, conteo observado,
estado de validación y hashes del perfil y del diccionario. Los códigos no
observados pero definidos por la fuente tienen conteo cero.
El hash del perfil JSON usa UTF-8 con finales LF, explícito en cada catálogo,
para conservar identidad entre checkouts LF/CRLF. El XLSX y el CSV se comparan
por hash de sus bytes originales, sin normalización.

## Fuente y validez temporal

Se utiliza el diccionario XLSX adjunto al conjunto oficial
[2024 Yellow Taxi Trip Data](https://data.cityofnewyork.us/Transportation/2024-Yellow-Taxi-Trip-Data/rwwi-khbc),
publicado por NYC TLC/NYC Open Data. El enlace exacto, hash y las cuatro filas
relevantes del XLSX están en [dictionary-extract.json](evidence/T-010/dictionary-extract.json).
Los metadatos del portal están en [official-2024-metadata.json](evidence/T-010/official-2024-metadata.json).

Este conjunto fue publicado retrospectivamente en agosto de 2026. Por ello
`verified_retrospective_2024_source` significa que **el diccionario asociado por
la autoridad al conjunto de 2024** respalda la interpretación; no afirma que se
disponga de una copia archivada en enero de 2024. Esta asociación explícita al
año justifica usarlo frente al diccionario genérico actual, revisado en marzo
de 2025. No se deducen etiquetas históricas de la documentación genérica posterior.

## Resolución de códigos observados

| Campo | Códigos observados | Resolución |
| --- | --- | --- |
| VendorID | 1, 2, 6 | 1 y 2 respaldados por el XLSX de 2024; 6 no aparece y queda `historical_unknown`, etiqueta `Codigo 6` y WARN. |
| payment_type | 0, 1, 2, 3, 4 | Respaldados por el XLSX de 2024; 0 corresponde a la categoría Flex Fare, no al miembro técnico -1. |
| RatecodeID | 1, 2, 3, 4, 5, 6, 99 y NULL | Categorías respaldadas; 99 es desconocido declarado por TLC y conserva su clave; NULL usa -1. |
| store_and_fwd_flag | N, Y y NULL | Estados de almacenamiento/reenvío respaldados; NULL o un código nuevo emiten advertencia y se conservan. |

Proveedor 6 tiene **260 registros**; no se le asigna la identidad publicada en
el PDF genérico de 2025 sin evidencia histórica específica. No se excluyen
estos viajes. Los códigos futuros no nulos conservan el valor y etiqueta
genérica; NULL en dimensiones usa -1. Las zonas reales 264/265 conservan sus
claves y textos del CSV; no equivalen al miembro técnico -1.

## Diferencias frente al Gold local

`sql/03_gold.sql` conserva las etiquetas iniciales del ZIP. Proveedores 1/2
coinciden semánticamente; 6 permanece genérico. El pago 0 tiene actualmente
etiqueta genérica en ese SQL: el catálogo congelado incorpora su significado
respaldado. La tarifa 99 ya tiene etiqueta desconocida. **Esta tarea no actualiza
dimensiones ni hechos existentes**: adoptar estas configuraciones mediante
migraciones y emitir QualityIssue corresponde a T-019/T-038. No se declara
completo DQ-010 ni todo DW-009 por congelar las referencias.

DEC-005 queda resuelta para la congelación solicitada: cada código observado
tiene significado respaldado o desconocimiento explícito. Una fuente futura
que aclare el proveedor 6 exigirá nueva versión y evidencia; no reemplazará
silenciosamente `codes-2024-v1`.

## Reproducción

Descargar explícitamente el XLSX desde el enlace de la evidencia a una caché
ignorada y ejecutar `python docs/evidence/T-010/freeze_catalogs.py ruta.xlsx`.
La extracción usa ZIP/XML estándar, conserva referencias de celdas y no requiere
Excel. El binario no se versiona. Las pruebas comparan configuraciones con el
generador y reconcilian todos sus conteos con el perfil completo.
