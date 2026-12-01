# Arquitectura

La imagen [Arquitectura Proyecto.jpeg](Arquitectura%20Proyecto.jpeg) conserva el diseño de referencia. Los contratos están en `../../spec.md`; su estado de implementación se verificará mediante `../../plan.md`.

| Responsabilidad | Ruta |
| --- | --- |
| Adquisición y Bronze | `src/ingestion/` |
| Normalización y carga/publicación dimensional | `src/transformation/` |
| Calidad y conciliación | `src/data_quality/` |
| Control HTTP y autenticación | `src/api/` |
| Worker, observabilidad y anomalías | `src/monitoring/` |
| Explicación IA | `src/ai_agent/` |
| Bronze / Silver / Gold / vistas | `sql/staging/`, `sql/silver/`, `sql/warehouse/`, `sql/views/` |
| Aplicación ordenada de cambios SQL | `sql/migrations/` |
| Servicios locales | `docker-compose.yml`, `infra/docker/` |
| Decisiones y consecuencias | `docs/adr/` |

Las rutas identifican responsabilidades. El núcleo SQL Bronze/Silver/Gold y el CLI de carga ya se ejecutaron y verificaron; la API, worker persistente, agente y dashboards siguen pendientes. El modelo físico Gold actual está documentado en `../data_dictionary/gold-star.md` y su evidencia en `../evidence/gold/README.md`. La imagen conserva el diseño de referencia y su hash original.
