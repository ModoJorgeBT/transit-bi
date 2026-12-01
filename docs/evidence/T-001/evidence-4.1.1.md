# EV-T-001 — conciliación documental parcial

- Fecha local: 2026-12-01; fecha UTC exacta y versiones de entorno en [validation.json](../reconciliation/validation.json).
- Objetivo: OB-008. Requisitos: SDD-001 a SDD-005. Tareas: T-001; insumo parcial para T-085. Ningún CA aceptado.
- Baseline: intent sin cambios; spec 4.1.0; plan documental 4.1.1. [Hashes de entrada y commit de referencia](../reconciliation/baseline.json). Los hashes de salida identifican los archivos actuales; no se crea un commit como parte de la conciliación.
- Artefactos: [matriz](../../validation.md), [relaciones CSV](../../traceability.csv), [registro de tareas](../../task-status.csv), [desglose](../../task-reconciliation.md), [plantilla](../template.md).
- Comando: `.\.venv\Scripts\python.exe docs/evidence/reconciliation/reconcile.py` desde la raíz.
- Entrada: 85 tareas de plan.md, 188 requisitos y 6 decisiones de spec.md, reportes y manifiestos históricos de entorno/Bronze/Silver/Gold/vistas/Power BI/perfiles.
- Esperado: IDs conocidos y cubiertos, 85 filas únicas, dependencias válidas, enlaces existentes, estados sin cierres prematuros y código de evidencias históricas identificable por hash.
- Resultado obtenido: [reporte de comprobación documental](../reconciliation/validation.json). La aprobación estructural no acredita la implementación de 194 IDs ni la ejecución completa de pruebas PR.
- Alcance: inspección actual de archivos/reportes; no se ejecutaron SQL, cargas, Power BI, Copilot, API, IA ni CI. Los reportes históricos se conservan intactos y se distinguen de resultados nuevos.
- Estado: en_curso. Falta revisión semántica completa de relaciones y resolución de discrepancias abiertas. No se declara completada T-085 ni el MVP.
