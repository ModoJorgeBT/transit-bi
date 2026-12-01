# ADR-0006 — Núcleo Gold con seis dimensiones físicas

- Fecha: 2026-12-01
- Estado: aceptada por solicitud explícita del usuario
- Contrato: spec.md 4.0.0
- Tareas: T-018, T-019, T-020, T-042, T-044, T-045, T-077

## Contexto y decisión

El usuario solicita ejecutar `03_gold.sql` completo y modelar una fila de hechos por registro Silver elegible del archivo original. Se adopta la PK `(file_id,source_row)` con seis dimensiones físicas: fecha, hora, zona, proveedor, pago y tarifa. Fecha/hora/zona se reutilizan en los roles de origen y destino.

Se conserva completo y sin cambios el script del paquete. Usa claves naturales, miembro desconocido -1, calendario continuo, 24 horas y etiquetas geográficas tipo 1. Importes, NULL y flags se copian de Silver sin imputar valores ni filtrar advertencias. La conciliación monetaria compara importes firmados, no rentabilidad ni los futuros KPI con filtros específicos.

Para preparar el catálogo, el cargador añade IDs faltantes sin DELETE ni sobrescritura de Bronze; una etiqueta fuente que difiera exige revisión/versionado explícito. El CSV original y su hash permanecen conservados. Los códigos no catalogados de proveedor/pago/tarifa se preservan con etiqueta genérica; las descripciones iniciales son las del paquete y no acreditan todavía DEC-005.

## Alternativas y consecuencias

La especificación anterior proponía snapshots en el hecho y versiones geográficas. Para este núcleo se adopta el reemplazo transaccional por archivo pedido por el usuario: DELETE/INSERT solo de hechos Gold, dimensiones y auditoría dentro de la misma transacción. Bronze/Silver no se borran; un fallo revierte el reemplazo. Las lecturas pueden esperar bloqueos; no prometer historial de hechos/nombres ni disponibilidad no bloqueante sin implementar esas capacidades posteriores.

Snapshots, tablas de calidad/alertas, vistas analíticas, modelo semántico y Power BI no se consideran implementados por esta carga. Los IDs de requisitos se conservan y la especificación se versiona por el cambio de contrato físico.

## Validación requerida

Probar en base sintética aislada: zonas desconocidas, códigos nuevos/NULL, negativos/NULL financieros, cruce a febrero, calendario ISO, 24 horas, seis dimensiones, idempotencia y rollback forzando un error de inserción después del DELETE. Después ejecutar el archivo real, repetir la construcción y comprobar Gold = Silver elegible, nueve referencias dimensionales, medidas/flags y ausencia de pérdidas en Bronze/Silver.
