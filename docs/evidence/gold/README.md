# Gold ? modelo dimensional construido y verificado

Fecha: 2026-12-01. Archivo: file_id=1; origen enero 2024.
Contrato t?cnico: spec.md 4.0.0, ADR-0006.

## Resultado

| Capa / conjunto | Registros |
| --- | --- |
| Bronze de viajes conservado | 2,964,624 |
| Silver total conservado | 2,964,624 |
| Silver elegible | 2,963,720 |
| gold.fact_trip, despu?s de dos construcciones | 2,963,720 |

Granularidad: un registro elegible del archivo original, con PK compuesta (file_id,source_row). No se deduplican filas por igualdad de valores ni se afirma un identificador de viaje TLC ?nico. Las 904 filas rechazadas anal?ticamente permanecen en Silver y no pasan al hecho.

| Dimensi?n f?sica | Filas |
| --- | --- |
| gold.dim_date | 32 |
| gold.dim_time | 24 |
| gold.dim_zone | 266 |
| gold.dim_vendor | 4 |
| gold.dim_payment | 8 |
| gold.dim_rate | 8 |

Las 32 fechas cubren 2024-01-01 a 2024-02-01, porque algunos viajes iniciados en enero terminan el 1 de febrero. Existen 24 horas y 265 zonas del CSV m?s el miembro desconocido -1. En este archivo, 0 or?genes y 0 destinos utilizan ese miembro t?cnico; los c?digos que el propio CSV etiqueta como desconocidos conservan su LocationID.

## Construcci?n ejecutada

Se ejecut? **03_gold.sql completo y sin cambios respecto del ZIP**, en 5 batches. Incluye seis dimensiones, hecho, PKs/FKs, ?ndice de demanda, cat?logos y procedimiento. Hash del original:

```text
c2abcdad23f18fc797b050410474037a50f3ca09f5a0cfb8c74b2a3bb9037fcd
```

Se carg? el CSV oficial a bronze.taxi_zone_raw mediante INSERT de IDs faltantes, sin DELETE ni sobrescritura. Filas insertadas: 265; hash fuente: 1a99e105092230f8620f301edcca7f80d3080642ff404d28ed957d3fa222c8ed. El archivo original permanece excluido de Git.

DDL y permisos se prepararon mediante sa; la carga de cat?logo, construcci?n y validaci?n se hicieron con transit_app. El rol transit_gold_builder concede EXECUTE del procedimiento, SELECT del modelo y SELECT/INSERT del cat?logo; no concede sysadmin, db_owner ni DELETE directo sobre hechos o cat?logo.

Comando real ejecutado dos veces:

```powershell
.\.venv\Scripts\python.exe src/dw.py gold --file-id 1
```

Primera construcci?n: 49.67 segundos; repetici?n: 68.761 segundos. No incluyen preparaci?n/pruebas/validaci?n ni constituyen SLA. Se conservaron los conteos de hechos, dimensiones y todas las sumas/conteos de medidas. Hay 2 ejecuciones Gold auditadas, no hechos duplicados; ?ltima run_id=4.

## Verificaciones

- 20 comprobaciones sint?ticas aprobadas sobre 38 registros en base aislada, con 26 elegibles. Incluyen c?digos/zonas NULL o nuevos, negativos y NULL monetarios, calendario y weekday sin depender del idioma/DATEFIRST, igualdad de hechos al repetir y rollback ante un error de inserci?n posterior al DELETE. El fallo revirti? hechos y etiquetas dimensionales y no agreg? una auditor?a exitosa. La base temporal se elimin?.
- 23 comprobaciones del mes real aprobadas: todas las posiciones elegibles y ninguna rechazada, PK compuesta, nueve FKs dimensionales y una FK compuesta a Bronze habilitadas/confiables, seis dimensiones, calendario continuo, ?ndice de demanda, CSV preservado, permisos y hash original.
- Comparaci?n de todas las medidas, flags y nueve asignaciones dimensionales de cada hecho con Silver: 0 filas diferentes. Comparaci?n de sumas firmadas y valores no nulos de los nueve importes, distancia y duraci?n: igualdad exacta.
- Importe total registrado firmado de conciliaci?n: USD 79411248.8500. Conserva negativos y NULL; no es utilidad, ingreso neto ni el KPI filtrado de BI-005. Los NULL de componentes se preservan, no se imputan a cero.

Evidencias: [casos sint?ticos](rule-tests.json), [bootstrap](bootstrap.json), [primera carga](build-output.txt), [baseline anterior al reproceso](before-replay.json), [reproceso](replay-output.txt), [validaci?n final](validation.json) y [hashes de artefactos](artifacts.json).

Consulta manual de solo lectura: `sql/warehouse/validate_gold.sql`. Modelo y roles de dimensiones: `docs/data_dictionary/gold-star.md`.

## Alcance y pendientes

La sustituci?n transaccional DELETE/INSERT se limita a hechos Gold del archivo autorizado. Bronze/Silver no se borran. Una lectura puede esperar bloqueos; no usar NOLOCK para eludirlos. La dimensi?n geogr?fica es tipo 1: no conserva historia de etiquetas. C?digos nuevos se conservan con nombre gen?rico; las etiquetas originales del paquete no acreditan la validaci?n hist?rica DEC-005.

No se ejecutaron 04_views.sql ni 05_validate.sql, ni se construy? el PBIP. Snapshots hist?ricos, hechos complementarios de calidad/alertas, migraciones versionadas, API y agente mantienen sus tareas pendientes. Este informe verifica el n?cleo dimensional solicitado, no todo el MVP ni todas las pruebas de concurrencia/plataforma de PR-004/PR-005.
