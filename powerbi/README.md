# Artefactos semánticos y visualización

La entrega visual principal autorizada es HTML: abrir http://127.0.0.1:8000/ o Simple Browser de VS Code. Ver [entorno y formato](../docs/powerbi-environment.md) y [validación](../docs/powerbi-validation.md).

`model/model.bim`: diez tablas y catorce relaciones 1:* unidireccionales. `queries/`: consultas M con SnapshotId/AnalysisId fijos. `measures/`: diecisiete medidas DAX contractuales, ejecutadas sobre el motor real con oráculo, filtro de dimensión y BLANK/vacío. Evidencia: `../docs/evidence/bi/dax.json`.

`transit-bi.pbip` tiene artifacts vacío y NO es un reporte terminado. Se conserva sin inventar referencias a reportes inexistentes. `medidas.dax` proviene del paquete inicial; las fórmulas vigentes son las de `measures/` y `model/measures.json`.

SQL de lectura: `tcp:127.0.0.1,14330`, TransitBI, usuario transit_powerbi y contraseña solo en .env. El refresh principal verificado es HTML/API/SQL; la creación de un reporte PBIP nativo es una mejora opcional fuera de esta entrega. Ningún dato importado ni caché .pbi se versiona.
