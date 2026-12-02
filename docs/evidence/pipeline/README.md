# Pipeline — cierre T-030 a T-047

T-030 a T-047 y dependencias T-023/T-024/T-025/T-028/T-029 verificadas.
T-026/T-027 mantienen autenticación y contratos HTTP de negocio pendientes.

| Evidencia real | Resultado |
| --- | --- |
| [Pipeline SQL y worker](integration.json) | 45 controles, fixtures completos, recuperación y concurrencia |
| [Ingesta mensual](monthly-ingestion.json) | 2964624 filas, 19 columnas, cero diferencias; lote máximo 10000 |
| [Publicación mensual](monthly-publication.json) | 2963720 viajes, 904 rechazos y 2964624 filas de calidad |
| [Adquisición oficial](official-download.json) | SHA-256 idéntico al original local |
| [Runtime](runtime.json) | API/worker reales en Compose, migraciones y fallo de arranque controlado |
| [Readiness](readiness.json) | 503 por base ausente/migración pendiente; recuperación a 200 |
| [Oráculo independiente](metric-oracle.json) | 4 viajes, USD 30, promedio USD 15, 5/3 millas, 25 minutos, USD 5/milla |
| [Vistas y 05](../views/validation.json) | 25 controles actuales aprobados |

Publicación activa: `D0C49243-CB28-4253-867D-8F69161C1BDB`. Run: `8DF4A0B2-A623-4223-89A0-D048E0E5C5B4`.
Código ejecutado: `818dee24740f9befe4727e32a78daf5cbb7e9d1b`. Se conservan conteos e importes
Gold originales. Las observaciones abarcan 869209 filas distintas;
las incidencias múltiples no multiplican el conteo de registros.

Los comandos, fecha UTC, versiones, digests y hashes por tarea están en cada
`T-NNN/validation.json`. Regenerar cierres con
`python docs/evidence/pipeline/close_tasks.py`; este proceso documental no ejecuta
ETL ni sustituye las pruebas. Las bases de fixtures se crean con nombres únicos,
sin resets del warehouse. Originales, Parquet, manifiestos locales y secretos
permanecen excluidos de Git.

El RSS se muestrea cada 50 ms e incluye memoria nativa Arrow/ODBC; no es un
benchmark integral de toda la plataforma. SQL/fixtures y Linux/Compose se
verificaron localmente sobre SQL Server real; CI ejecuta las unitarias y controles
estáticos sin credenciales ni datos mensuales.

No se certifican DAX en Desktop, endpoints de negocio pendientes ni agente IA por
este cierre. Las decisiones y convivencia con el núcleo inicial están en
[ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
