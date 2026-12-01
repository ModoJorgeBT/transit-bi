# T-010 — Referencias de códigos de 2024

OB-002/OB-003; DQ-010, DW-009, DW-015, DEC-005.

Se congelaron cuatro catálogos con cobertura de todas las categorías observadas
del perfil T-007, incluyendo NULL y conteos cero para categorías documentadas
no observadas. Fuente oficial, límite temporal, discrepancias frente a Gold
y decisión están en [catalog-decisions.md](../../catalog-decisions.md).

El diccionario adjunto al conjunto específico de 2024 respalda los proveedores
1/2 y categorías de pago/tarifa/store-forward. Proveedor 6, 260 viajes, queda
históricamente desconocido y conserva su código genérico. La fuente es
retrospectiva (portal de 2026), no una captura contemporánea de enero de 2024.
No se asignan identidades del PDF genérico de 2025.

`src/data_quality/catalogs.py` es una función de consulta de referencias, no el
pipeline de incidencias. No modifica hechos, etiquetas SQL ni reglas de
elegibilidad. T-019/T-038 siguen pendientes de adopción formal/QualityIssue.

La extracción XLSX usa ZIP/XML y guarda solo las cuatro filas pertinentes y
proveniencia; el XLSX binario permanece ignorado en `.cache/`. El generador es
[freeze_catalogs.py](freeze_catalogs.py). El verificador común es
`python docs/evidence/T-009/verify_catalogs.py`; registra resultados y hashes
en [validation.json](validation.json), además de ejecutar pruebas sintéticas
de cobertura, desconocidos y conservación de claves.

La misma versión de código pasó CI real con 186 pruebas, lint, build y escaneo
de secretos: [run 46757680093](https://github.com/ModoJorgeBT/transit-bi/actions/runs/46757680093).
Resultado y artefactos sanitizados registrados en
[T-009/github-run.json](../T-009/github-run.json) y
[su resumen](../T-009/github-artifact-summary.json).
