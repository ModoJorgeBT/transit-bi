# TRANSIT BI

Plataforma académica para analizar NYC Yellow Taxi de enero de 2024. Entrega visual principal **HTML**, con modelo dimensional, consultas M y DAX conservados. Contrato 5.1.0 y decisión [ADR-0013](docs/adr/0013-html-primary-bi.md).

## Abrir la solución

En el equipo configurado: [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Dentro de VS Code: `Ctrl+Shift+P` → **Simple Browser: Show** → pegar esa dirección. Conectar con `API_READER_TOKEN` de `.env`; no usar la contraseña de SQL Server. El token permanece en memoria.

- **Estratégico:** volumen, importes elegibles, distancia/duración, tendencia, día de semana/hora, zonas/rutas y pagos/propinas.
- **Operativo:** matriz día/hora, conciliación y calidad por archivo, alertas por regla/severidad/estado, hipótesis y comprobaciones de explicaciones persistidas.
- El filtro final de fecha es exclusivo. Alertas no responden a destino/pago; calidad por regla conserva el alcance del archivo. Los límites están visibles.

## Estado verificado

Bronze/Silver conservan **2.964.624** filas; Gold contiene **2.963.720** aceptadas y **904** rechazadas. El detector produjo **580.320 evaluaciones** y **1.793 alertas**. Siete explicaciones reales existentes cubren tres reglas en alza/caída; consultar el producto no genera llamadas nuevas.

**330 pruebas unitarias**, SQL Server real en CI, **18 migraciones**, respaldo/restauración con checksum, reinicio con persistencia, revisión de Edge y **17 medidas DAX ejecutadas en el motor nativo**. Modelo: diez tablas/catorce relaciones. El descriptor PBIP vacío no se presenta como reporte terminado.

Trazabilidad: [plan](plan.md), [matriz](docs/validation.md), [estado CSV](docs/task-status.csv), [desglose por tarea](docs/task-reconciliation.md) y [acta](docs/acceptance.md). Fuentes vigentes en [evidencias finales](docs/evidence/final/README.md); las anteriores se conservan como históricas.

## Operación y entrega

- [Runbook](docs/runbook.md): arranque, migraciones, roles, refresh, reintentos y backup/restore. No hay reset de datos al arrancar.
- [Demostración de las ocho preguntas](docs/demo.md), [benchmark](docs/benchmark.md) y [recorrido integral](docs/end-to-end-validation.md).
- [Documento técnico](docs/entregables/documento-tecnico-final.docx), [manual/runbook](docs/entregables/manual-usuario-y-runbook.docx), [presentación ejecutiva](docs/entregables/presentacion-comite-ejecutivo.pptx) y [guion](docs/entregables/guion-exposicion.md).
- [Modelo y DAX](powerbi/README.md), [validación BI](docs/powerbi-validation.md), [proveedor IA](docs/ai-provider.md) y [revisión real](docs/ai-review.md).

La clave Azure no fue rotada por decisión expresa del usuario; el riesgo está aceptado y no remediado. El cierre dejó el worker con IA deshabilitada para evitar gasto. No ejecutar scripts de llamadas reales ni activar nuevos trabajos de explicación sin autorización. `.env`, originales, cachés, entornos y backups no se versionan.

Los importes no son utilidad, las propinas solo cubren tarjeta, las anomalías no confirman fraude/causalidad y un mes no acredita estacionalidad anual.
