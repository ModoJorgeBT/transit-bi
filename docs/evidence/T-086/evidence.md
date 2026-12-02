# T-086 — Soporte multimes

Objetivos: OB-001 a OB-006 y OB-008. Requisitos: RF-001 a RF-003, DAT-001 a DAT-006, DQ-003, API-002/009/013/014 y BI-001/014. Contrato 5.2.0, ADR-0014.

La implementación recibe un período calendario `YYYY-MM`. Construye límites inclusivo/exclusivo, URL oficial, manifiesto y versión de calidad; aísla cachés, publicaciones y filtros por período. El catálogo geográfico se reutiliza por hash. El mismo archivo de viajes no puede registrarse como otro mes. No se modifican migraciones aplicadas; V019 es aditiva.

## Verificaciones

- `python -m pytest tests/unit -q`: 350 aprobadas. Incluye febrero de años bisiestos/no bisiestos, límites de siglo, cambio de año, manifiesto, nombre y URL incompatibles.
- `python tests/integration/test_multimonth.py`: SQL Server real, base aislada y datos sintéticos. 39 controles: enero 2024, febrero 2024 y diciembre 2032, fin de mes, idempotencia, caché por período, snapshots distintos, cursor y conflicto hash/período; detector de diciembre 2032 con 2.232 evaluaciones y límites mensuales exactos. Resultado: `integration.json`.
- `python infra/bi/verify_runtime.py`: imagen actual, 19 migraciones, servicios API/worker y persistencia de enero tras reinicio. Resultado: `runtime.json`. El informe original de la entrega 5.1 se conserva en `../final/runtime.json`.
- `python infra/bi/verify_multimonth.py 2024-02`: carga explícita del archivo local, conciliación por run, hash antes/después, repetición de clave y comparación exacta de métricas/snapshot de enero. Resultado final: `real-month.json`.
- `python tests/integration/test_browser_multimonth.py`: navegador Edge real, selección enero/febrero, límites bisiestos, datos reconciliados y retorno a enero. Resultado: `browser.json`, capturas estratégica y operativa.
- `python docs/evidence/T-001/validate_sdd.py`: inventario y dependencias actuales, salida separada `sdd.json` sin reemplazar la evidencia histórica T-001.

`validation.json` distingue el cierre verificado de esta ampliación. Los resultados que aún no existan no se consideran aprobados.

## Operación y límites

Enviar la ingesta autenticada como se explica en README; copiar el archivo no dispara el pipeline. Recargar el dashboard para descubrir los meses publicados y elegir uno. No se agregan varios meses ni se realizan comparaciones intermensuales en esta ampliación. El modelo/DAX se conserva y consume snapshots seleccionados explícitamente; no se afirma un PBIP visual terminado.

El esquema físico debe ser compatible con el contrato Yellow existente. Un mes con nuevas columnas/tipos/catálogos requiere revisión contractual; no se interpreta automáticamente. Las horas son locales de origen y no distinguen las dos ocurrencias de una hora durante el cambio de horario. Las anomalías se calculan por snapshot con una solicitud explícita de análisis; la carga no implica análisis ni explicaciones IA nuevas. No se realizaron llamadas pagadas ni se publicaron datos originales.

## Resultado real

Febrero: 3.007.526 recibidos y conservados en Bronze/Silver; 3.006.696 aceptados, 830 rechazados de Gold y 911.091 observados. Snapshot `35b208ba-4583-4553-a2bc-572513df2845`. Las métricas y snapshot de enero coinciden exactamente antes/después. Repetición con la misma clave reutilizada sin duplicados. Edge aprobó siete controles de navegación mensual. El análisis real de febrero queda como operación explícita del usuario, no como trabajo ejecutado.
