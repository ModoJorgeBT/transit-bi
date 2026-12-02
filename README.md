# TRANSIT BI

Plataforma académica para analizar NYC Yellow Taxi por mes. Entrega visual principal **HTML**, con modelo dimensional, consultas M y DAX conservados. Contrato 5.2.0; decisiones [ADR-0013](docs/adr/0013-html-primary-bi.md) y [ADR-0014](docs/adr/0014-multimonth.md).

## Abrir la solución

En el equipo configurado: [http://127.0.0.1:8000/](http://127.0.0.1:8000/). Dentro de VS Code: `Ctrl+Shift+P` → **Simple Browser: Show** → pegar esa dirección. Conectar con `API_READER_TOKEN` de `.env`; no usar la contraseña de SQL Server. El token permanece en memoria.

- **Estratégico:** volumen, importes elegibles, distancia/duración, tendencia, día de semana/hora, zonas/rutas y pagos/propinas.
- **Operativo:** matriz día/hora, conciliación y calidad por archivo, alertas por regla/severidad/estado, hipótesis y comprobaciones de explicaciones persistidas.
- El filtro final de fecha es exclusivo. Alertas no responden a destino/pago; calidad por regla conserva el alcance del archivo. Los límites están visibles.

## Incorporar otro mes

Coloca `yellow_tripdata_YYYY-MM.parquet` en `data/raw/` y envía `POST /api/v1/ingestions` autenticado con el token de operador e `Idempotency-Key` único para la operación:

```json
{"service":"yellow","period":"YYYY-MM","source_mode":"local","local_filename":"yellow_tripdata_YYYY-MM.parquet"}
```

Sustituye `YYYY-MM` por el mes calendario del archivo. Para descargar desde la fuente oficial usa `"source_mode":"official"` y omite `local_filename`. El servidor construye la URL autorizada. Consulta `GET /api/v1/jobs/{job_id}` hasta su finalización; `GET /api/v1/publications?period=YYYY-MM` devuelve el snapshot publicado. La API valida esquema, período, calidad e idempotencia antes de publicar. No es necesario modificar SQL ni reglas por cada mes compatible.

Recarga el dashboard y selecciona el mes publicado. Los límites de fecha se ajustan al calendario, incluyendo febrero bisiesto y cambio de año. Cada selección consulta su propio snapshot; no suma meses. Un archivo con columnas o tipos nuevos requiere revisar su contrato. La mera copia del archivo no dispara una carga. El detector se ejecuta explícitamente con `POST /api/v1/analyses` y el `snapshot_id` del mes; las explicaciones IA permanecen deshabilitadas.

## Meses publicados — T-086

| Mes | Bronze/Silver | Aceptados en Gold | Rechazados de Gold |
| --- | ---: | ---: | ---: |
| 2024-01 | 2.964.624 | 2.963.720 | 904 |
| 2024-02 | 3.007.526 | 3.006.696 | 830 |

Enero conserva su snapshot y métricas. Febrero usa su propio snapshot, con 911.091 filas observadas por calidad; las observaciones se conservan y pueden coexistir. El análisis determinista de febrero no se ha solicitado: el dashboard distingue ese estado de la ausencia de anomalías. La prueba SQL aislada sí verifica el detector en diciembre de 2032, sin llamadas IA.

## Baseline verificado de enero

Bronze/Silver conservan **2.964.624** filas; Gold contiene **2.963.720** aceptadas y **904** rechazadas. El detector produjo **580.320 evaluaciones** y **1.793 alertas**. Siete explicaciones reales existentes cubren tres reglas en alza/caída; consultar el producto no genera llamadas nuevas.

La entrega inicial acredita **330 pruebas unitarias**, SQL Server real en CI, respaldo/restauración con checksum, reinicio con persistencia, revisión de Edge y **17 medidas DAX ejecutadas en el motor nativo**. T-086 amplía a **350 unitarias y 19 migraciones**, con pruebas de aislamiento mensual en SQL Server. Modelo: diez tablas/catorce relaciones. El descriptor PBIP vacío no se presenta como reporte terminado. Evidencia multimes: [T-086](docs/evidence/T-086/evidence.md).

Trazabilidad: [plan](plan.md), [matriz](docs/validation.md), [estado CSV](docs/task-status.csv), [desglose por tarea](docs/task-reconciliation.md) y [acta](docs/acceptance.md). Fuentes vigentes en [evidencias finales](docs/evidence/final/README.md); las anteriores se conservan como históricas.

## Operación y entrega

- [Runbook](docs/runbook.md): arranque, migraciones, roles, refresh, reintentos y backup/restore. No hay reset de datos al arrancar.
- [Demostración de las ocho preguntas](docs/demo.md), [benchmark](docs/benchmark.md) y [recorrido integral](docs/end-to-end-validation.md).
- [Documento técnico](docs/entregables/documento-tecnico-final.docx), [manual/runbook](docs/entregables/manual-usuario-y-runbook.docx), [presentación ejecutiva](docs/entregables/presentacion-comite-ejecutivo.pptx) y [guion](docs/entregables/guion-exposicion.md).
- [Modelo y DAX](powerbi/README.md), [validación BI](docs/powerbi-validation.md), [proveedor IA](docs/ai-provider.md) y [revisión real](docs/ai-review.md).

La clave Azure no fue rotada por decisión expresa del usuario; el riesgo está aceptado y no remediado. El cierre dejó el worker con IA deshabilitada para evitar gasto. No ejecutar scripts de llamadas reales ni activar nuevos trabajos de explicación sin autorización. `.env`, originales, cachés, entornos y backups no se versionan.

Los importes no son utilidad, las propinas solo cubren tarjeta, las anomalías no confirman fraude/causalidad y un mes no acredita estacionalidad anual.
