# Vistas analíticas y control de integridad

Contrato vigente: spec.md 4.1.0, DW-016/DW-017 y ADR-0007. `04_views.sql` y `05_validate.sql` se ejecutan completos y sin cambios respecto del ZIP.

| Vista | Grano | Propósito |
| --- | --- | --- |
| `gold.v_daily_kpi` | Día local de inicio | Volumen, importe firmado, promedios y registros con algún componente negativo |
| `gold.v_hourly_zone` | Día, hora y zona de origen | Demanda observada por grupos que sí tienen registros |
| `gold.v_routes` | Zona origen / zona destino | Volumen e importe firmado de rutas de todo Gold |
| `audit.v_reconciliation` | Archivo registrado | Conciliación de capas y vigencia de ejecución Gold respecto de Silver |

## Semántica de los indicadores

- `trip_records` cuenta registros elegibles del archivo, no identificadores únicos de viajes TLC.
- `signed_total_amount_usd` conserva el signo e ignora NULL al sumar. Si todo el grupo es NULL, el resultado sigue NULL, no cero. No es utilidad ni reemplaza el KPI BI-005 que filtra importes no elegibles.
- `records_with_amount` cuenta totales no nulos; es el denominador del importe promedio diario. No sustituirlo por todos los registros cuando haya NULL.
- Duración promedio está expresada en minutos; distancia en millas. Los promedios de las vistas se calculan desde hechos; para agregar otros niveles usar los hechos o sumas/denominadores adecuados, nunca un promedio simple de promedios.
- `negative_records` cuenta el flag `has_negative_amount`: puede señalar cualquier componente monetario, aunque el total del registro no sea negativo.

La vista horaria no rellena una rejilla de fechas/horas/zonas. Ausencia de fila no demuestra demanda cero sin comprobar cobertura completa. Tampoco contiene el denominador monetario no nulo necesario para ciertas métricas de anomalía; la extracción enriquecida sigue pendiente.

La vista de rutas no tiene fecha, hora, proveedor ni método de pago; no puede responder esos filtros sola. El modelo dimensional permanece disponible para consultas con esos ejes. No relacionar y sumar estas tres agregaciones como si fueran hechos independientes, porque representan los mismos registros a distinto grano.

## Conciliación y auditoría

`audit.v_reconciliation` devuelve OK si expected_rows = Bronze = Silver total, Gold = Silver elegible y hay una ejecución Gold posterior a la última Silver. Silver total = elegibles + rechazados; los rechazados permanecen almacenados.

La igualdad de conteos/sumas no prueba por sí sola fidelidad de valores. Dos alteraciones opuestas pueden cancelar un total y una distancia puede cambiar sin afectar importes. Por eso la ejecución completa del script 05 se complementa con comparación de claves, conversiones, flags, elegibilidad y valores entre capas.

## Permisos y ejecución

`transit_analytics_reader` tiene SELECT en las cuatro vistas, sin permisos DML. Se asignó al usuario ETL existente; ese usuario conserva otros roles y no debe presentarse como cuenta de solo lectura. La identidad dedicada de Power BI/API se configurará en sus tareas respectivas.

Desde PowerShell, en la raíz:

```powershell
.\.venv\Scripts\python.exe tests/integration/validate_analytics_views.py
```

El verificador necesita lectura de las capas y se ejecuta con la identidad ETL, no con un consumidor limitado a vistas. Drena todos los resultados de 05 sin omitir consultas; guarda metadatos/agregaciones y omite valores de registros individuales de las consultas diagnósticas. Procesa los resultados agrupados por bloques y no materializa millones de registros en Python.

Consulta manual adicional: `sql/views/validate_views.sql`. Evidencias y límites de las pruebas: `docs/evidence/views/README.md`.
