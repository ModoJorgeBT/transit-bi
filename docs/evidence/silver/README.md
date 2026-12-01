# Silver ? ejecuci?n y calidad verificadas

Fecha: 2026-12-01. Archivo: file_id=1, mes 2024-01-01.
Contrato: spec.md 3.0.0; pol?ticas silver-mvp-v2; ADR-0005.

## Conciliaci?n

| Resultado | Registros |
| --- | --- |
| Bronze conservado | 2,964,624 |
| Silver total | 2,964,624 |
| Elegibles para Gold | 2,963,720 |
| Rechazados anal?ticamente, conservados en Silver | 904 |
| Tasa de rechazo | 0.030493 % |
| Filas con alguna de las cuatro advertencias | 240,537 |

Bronze = Silver total = elegibles + rechazados. Ning?n registro se elimin? de Bronze o Silver. Las advertencias no causan rechazo por s? solas; pueden coexistir con otros problemas.

## Conteos por regla

| Regla | Causa | Registros |
| --- | --- | --- |
| DQ-01 | Fecha ausente | 0 |
| DQ-02 | Inicio fuera del mes | 18 |
| DQ-03 | Duraci?n no positiva | 870 |
| DQ-04 | M?s de 24 horas | 16 |
| DQ-05 | Distancia inv?lida | 0 |
| DQ-06 | Importe negativo | 37,578 |
| DQ-07 | Pasajeros irregulares | 171,687 |
| DQ-08 | Total NULL | 0 |
| DQ-09 | Distancia cero | 60,371 |

Los conteos por regla no son excluyentes. En este mes no coincidieron varias causas cr?ticas en una misma fila, pero los casos sint?ticos verificaron su concatenaci?n. Las advertencias s? pueden solaparse: no sumar sus conteos como filas distintas. DQ-10 queda para Gold; Silver conserva todos los c?digos originales de zona sin rechazarlos.

## Implementaci?n ejecutada

Se aplic? completo `sql/02_silver.sql` adaptado, con 6 batches: tabla, procedimiento y tres vistas de calidad. El original exacto del ZIP se conserva en `docs/imports/TRANSIT_BI_DataWarehouse/02_silver.original.sql`. Los cambios se hicieron para respetar la petici?n expl?cita de no eliminar filas: UPDATE/INSERT transaccional, sin DELETE de tablas persistentes. Si existe Gold del archivo, el procedimiento bloquea el reproceso hasta disponer de publicaci?n versionada, sin borrarlo.

Los importes y distancia usan DECIMAL(19,4); duraci?n en segundos con DATEDIFF_BIG. Se conservan todas las causas cr?ticas en dq_reason y cuatro flags de advertencia. El signo negativo original se comprueba antes del redondeo. El rango 1?6 pasajeros y el l?mite de 86 400 segundos son decisiones del MVP, no normas oficiales TLC. Un valor de 86 400 segundos pasa; 86 401 rechaza. NULL de distancia no equivale a cero.

Bootstrap ejecut? DDL y permisos con sa. La transformaci?n real se ejecut? con transit_app y el rol transit_silver_transformer (EXECUTE del procedimiento y SELECT de tabla/vistas). La cuenta no tiene sysadmin, db_owner ni DELETE directo de Silver.

Comando aplicado desde la ra?z:

```powershell
.\.venv\Scripts\python.exe src/dw.py silver --file-id 1
```

Duraci?n observada de transformaci?n: 17.927 segundos; no incluye pruebas, bootstrap ni validaci?n, y no constituye SLA. Auditor?a exitosa: audit.etl_run.run_id=2.

## Verificaci?n

- 34 casos sint?ticos aprobados sobre SQL Server en una base temporal aislada, despu?s eliminada. Cubren valores NULL/cero, l?mites temporales, cada componente negativo, pasajeros 6/7, overflow/redondeo y causas m?ltiples. Se prob? reproceso con triggers que impiden DELETE y se comprob? conservaci?n de Bronze y protecci?n de Gold sint?tico. Datos reales no usados en estos casos.
- 19 comprobaciones del mes real aprobadas. Comparaci?n de los 19 campos transformados y duraci?n en todas las filas: 0 diferencias; elegibilidad: 0 diferencias; flags: 0 diferencias. Validaci?n de solo lectura.
- PK/FK, posiciones, vistas, conteos y auditor?a comprobados; hash del archivo original conservado: c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510.

Comando reproducible de validaci?n:

```powershell
.\.venv\Scripts\python.exe tests/integration/validate_silver.py --file-id 1
```

Consulta manual de conteos y causas: `sql/silver/validate_silver.sql`. No ejecutar a?n `05_validate.sql`: depende tambi?n de Gold.

## Evidencias y l?mites

- [rule-tests.json](rule-tests.json): casos sint?ticos, conservaci?n y reproceso.
- [bootstrap.json](bootstrap.json): script aplicado y permisos.
- [build-output.txt](build-output.txt), [build-metrics.json](build-metrics.json): comando real y resultado.
- [validation.json](validation.json): resultados, 19 comprobaciones y combinaciones de rechazo.
- [artifacts.json](artifacts.json): hashes de artefactos; identifican el c?digo sin afirmar un commit inexistente.

No se construy? Gold ni se carg? el CSV de zonas. El umbral de rechazo del 5 % del contrato resulta satisfecho num?ricamente, pero no se ejecut? ninguna publicaci?n Gold. Cat?logos, incidencias adicionales del contrato, m?tricas por KPI, snapshots, migraciones versionadas y plataforma completa mantienen sus tareas pendientes. Las pol?ticas actuales sustituyen los tratamientos anteriores de duraci?n/distancia de spec.md, sin renumerar IDs; su correspondencia est? en la secci?n 6.1.
