# Organización de SQL

| Carpeta | Responsabilidad |
| --- | --- |
| `staging/` | Definiciones de la capa Bronze: originales y trazabilidad. El esquema SQL se llama `bronze`. |
| `silver/` | Tablas y transformaciones canónicas, reglas e incidencias. |
| `warehouse/` | Dimensiones, hechos e integridad de Gold; el esquema se llama `gold`. |
| `views/` | Vistas de consumo Gold para indicadores, anomalías y Power BI. |
| `migrations/` | Secuencia versionada que aplica cambios, incluidos objetos `ops`, roles y permisos. |

Todavía no se han implementado las migraciones. Definir una sola fuente efectiva de cada cambio al implementar T-011: los scripts por capa podrán ser referenciados por la migración, evitando mantener copias divergentes. Conservar historial y checksums de migraciones aplicadas.
