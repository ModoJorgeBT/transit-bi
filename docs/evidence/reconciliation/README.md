# Conciliación de plan, matriz y evidencias

Fecha local: 2026-12-01. OB-008; SDD-001 a SDD-005, ARQ-009. La conciliación inicial 4.1.1 se conserva en [validation-4.1.1.json](validation-4.1.1.json), y el estado previo a autorizar la instalación en [validation-before-t003-completion.json](validation-before-t003-completion.json). Estado actual: spec 5.0.0, plan 5.0.7 y T-001 a T-061 verificadas por alcance. [Pipeline y mes original](../pipeline/README.md), [API/detector](../api-anomalies/README.md), 284 unitarias, 70 controles SQL/ASGI de fases G/H y runtime Docker con quince migraciones. La descarga oficial ya coincidió con el hash original. Ningún CA aceptado integralmente ni T-085 cerrada.

## Resultado y reproducción

Desde la raíz del repositorio:

```powershell
.\.venv\Scripts\python.exe docs/evidence/reconciliation/reconcile.py
```

El script de biblioteca estándar reconstruye [desglose por tarea](../../task-reconciliation.md), [registro CSV](../../task-status.csv), [matriz](../../validation.md) y [relaciones detalladas](../../traceability.csv) desde las tareas del plan y las valoraciones explícitas incluidas en el script. No instala dependencias, importa módulos del producto, inicia servicios ni accede a `.env` o SQL. Revisar las valoraciones si se incorporan nuevas evidencias antes de regenerar; no es un detector automático de implementación ni un reemplazo de la revisión técnica.

Esperado y comprobado en [validation.json](validation.json): inventario de 194 IDs (188 requisitos y 6 decisiones), 85 tareas únicas, todas las relaciones con IDs conocidos, cobertura por tareas, dependencias preservadas, enlaces locales existentes, hashes de código coincidentes con los cuatro manifiestos de capas y exclusiones Git de cuatro rutas locales. Se inspecciona que los reportes históricos indiquen aprobación; no se repiten sus pruebas.

[baseline.json](baseline.json) conserva los hashes anteriores a esta conciliación y el commit de referencia; validation.json identifica las salidas, evidencias de entrada, entorno/versiones y comando. No se altera ni se actualiza retroactivamente un resultado histórico. El manifiesto del perfil de agentes conserva su hash antiguo de plan.md: modificar el plan documental no implica volver a probar Copilot ni reescribir esa evidencia.

## Alcances diferenciados

- **Histórico SQL real:** cargas y validaciones de capas/vistas ejecutadas anteriormente, con sus fechas y hashes. No demuestra el estado vivo de SQL Server al leer este informe.
- **Histórico sintético:** límites de Silver, Gold y controles negativos de vistas en bases aisladas; no se ejecutan durante esta conciliación.
- **Confirmación humana:** el usuario abrió el Navegador de Power BI Desktop y vio tablas; no prueba importación, modelo ni refresh.
- **Actual estático/documental:** existencia y contenido de archivos, inventario, referencias, hashes y exclusiones Git acotadas. No equivale a escaneo integral de secretos ni ausencia de credenciales en todo el historial.
- **Pendiente:** sin evidencia funcional específica o alcance solo parcial; las pruebas PR asociadas son previstas, no aprobadas por asociación.

## Pendientes de decisión detectados

Las discrepancias iniciales se resolvieron por aprobación expresa del usuario: ADR-0008 usa -1 técnico también en detector/API y define PR-015 como fixture semántico aislado, sin cambiar el rechazo de distancia NULL en Silver. ADR-0009 selecciona Flyway para migrate. T-043 conserva fecha/hora inválida ausente y zonas sin correspondencia -1, sin crear fecha/hora ficticias. Los reportes históricos permanecen intactos.

La preparación inicial no reejecutaba CI; posteriormente T-006 terminó verde. Los reportes anteriores mantienen sus números/versiones históricas; las nuevas pruebas enlazan sus propias evidencias de ETL, SQL, API y worker. El generador documental no vuelve a ejecutar esas suites. Power BI/DAX, proveedor LLM y benchmark integral mantienen las verificaciones posteriores del plan. El generador no cierra tareas por existencia de archivos ni declara suites PR completas por probar una parte del sistema.
