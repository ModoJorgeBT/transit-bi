# EV-T-001 — base SDD verificada

- Fecha local: 2026-12-01; fecha UTC exacta y versión Python en [validation.json](validation.json).
- Objetivo: OB-008. Requisitos: SDD-001 a SDD-005. Tareas: T-001; insumo parcial para T-085. Ningún CA aceptado.
- Baseline inicial: intent sin cambios; spec 4.1.0/plan 4.1.1. Resultado actual: spec y plan 5.0.0, con decisiones expresamente aprobadas en ADR-0008/0009. [Hashes anteriores y commit de referencia](../reconciliation/baseline.json). El reporte propio identifica los bytes actuales; no se crea un commit en esta tarea.
- Artefactos: [matriz](../../validation.md), [relaciones CSV](../../traceability.csv), [registro de tareas](../../task-status.csv), [desglose](../../task-reconciliation.md), [plantilla](../template.md).
- Comandos desde la raíz: `.\.venv\Scripts\python.exe docs/evidence/T-001/validate_sdd.py`; después `.\.venv\Scripts\python.exe docs/evidence/reconciliation/reconcile.py` para actualizar matriz y registro.
- Entrada: 85 tareas de plan.md, 188 requisitos y 6 decisiones de spec.md, reportes y manifiestos históricos de entorno/Bronze/Silver/Gold/vistas/Power BI/perfiles.
- Esperado: IDs conocidos y cubiertos, 85 filas únicas, dependencias válidas, enlaces existentes, estados sin cierres prematuros y código de evidencias históricas identificable por hash.
- Resultado obtenido: aprobado en el [reporte T-001](validation.json) y la [matriz regenerada](../reconciliation/validation.json): 194 IDs conocidos, 85 tareas, ocho objetivos cubiertos y grafo de dependencias sin ciclos. Se revisa la separación entre evidencia parcial y aceptación, se resuelven zona -1/oráculo y se alinea Flyway con el migrador. La comprobación matemática del oráculo es documental, no ejecución DAX/SQL.
- Alcance: inspección actual de archivos/reportes; no se ejecutaron SQL, cargas, Power BI, Copilot, API, IA ni CI. Los reportes históricos se conservan intactos y se distinguen de resultados nuevos.
- Estado: terminada para el criterio de salida T-001: matriz, registro y plantilla disponibles, inventario/objetivos/dependencias coherentes, versiones y decisiones registradas. Las capacidades funcionales y el cierre T-085 permanecen pendientes. La versión parcial anterior se conserva en evidence-4.1.1.md.
