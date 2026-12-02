# Entorno BI y formato de entrega

T-069–T-076; OB-003/004/005/007; ADR-0013.

Visual principal: `http://127.0.0.1:8000/`, disponible mediante Simple Browser de VS Code. Cuenta HTTP reader, SQL `transit_api`, vistas Gold y snapshot explícito. Se verificaron filtros y ambas páginas con Edge real, incluyendo móvil y explicaciones persistidas.

Artefacto semántico adicional: `powerbi/model/model.bim`, diez tablas y catorce relaciones unidireccionales 1:*, consultas `powerbi/queries/*.m` y diecisiete medidas `powerbi/measures/*.dax`. Las consultas fijan SnapshotId/AnalysisId; actualizar ambos parámetros coherentemente para otro entorno.

Power BI Desktop estaba disponible y se ejecutaron las diecisiete medidas contractuales con tablas sintéticas temporales en su motor nativo, conservando las tablas originales. El oráculo, los filtros de dimensión y BLANK/población vacía están acreditados en `docs/evidence/bi/dax.json`.

La cuenta `transit_powerbi` accede a las vistas semánticas y no tiene INSERT/UPDATE/DELETE ni db_owner. Evidencia vigente: `docs/evidence/bi/refresh.json`. SQL: `tcp:127.0.0.1,14330`, TransitBI, credencial exclusivamente en `.env`. Importación en Desktop es opcional para esta entrega; el descriptor `transit-bi.pbip` vacío no se presenta como reporte terminado ni como archivo refrescado.

El refresh probado corresponde al dashboard HTML/API/SQL. La carga del nuevo modelo BIM dentro de un reporte PBIP queda como mejora opcional, distinta de la validación DAX ya ejecutada.
