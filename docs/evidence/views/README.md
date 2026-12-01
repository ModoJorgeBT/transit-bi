# Vistas anal?ticas, auditor?a y validaci?n del pipeline

Fecha: 2026-12-01. Contrato: spec.md 4.1.0, ADR-0007.
Estado: cuatro vistas creadas y auditor?a real/sint?tica aprobada; consumidores posteriores pendientes.

## Resultado de la conciliaci?n

| Medida | Resultado |
| --- | --- |
| Archivo / per?odo | file_id=1 / 2024-01-01 |
| Registros esperados / Bronze / Silver | 2,964,624 / 2,964,624 / 2,964,624 |
| Silver elegible / rechazada | 2,963,720 / 904 |
| Gold | 2,963,720 |
| audit.v_reconciliation.status | OK |
| Comprobaciones reales / sint?ticas aprobadas | 25 / 21 |

No se insertaron, actualizaron ni eliminaron datos reales durante la validaci?n. Los conteos de las tres capas, el n?mero de eventos ETL y la ?ltima run_id se conservaron antes/despu?s. El script 04 aplica definiciones de vistas/permisos; el 05 y los verificadores reales solo consultan.

## Vistas creadas y rollups

| Vista anal?tica | Grupos revisados | Registros al reagrupar | Importe firmado USD |
| --- | --- | --- | --- |
| gold.v_daily_kpi | 31 | 2,963,720 | 79411248.8500 |
| gold.v_hourly_zone | 77,504 | 2,963,720 | 79411248.8500 |
| gold.v_routes | 26,308 | 2,963,720 | 79411248.8500 |

La cuarta vista es audit.v_reconciliation, con 1 archivo registrado y estado OK. Se contrastaron todos los grupos, no solo TOP o muestras. Las tres vistas representan los mismos hechos a diferente granularidad: no sumarlas entre s?.

Los conteos e importes firmados coinciden exactamente con Gold. Los promedios se compararon con sumas/denominadores del hecho a precisi?n decimal alta; el error m?ximo observado fue menor que 1e-6, dentro de PR-016. Se verificaron NULL, etiquetas y ausencia de grupos perdidos/duplicados. El verificador lee grupos por bloques de 1 000 y no carga millones de registros fuente en Python.

## Ejecuci?n completa de los archivos originales

Se aplic? 04_views.sql completo, sin cambios respecto del ZIP: 5 batches. Se ejecut? 05_validate.sql completo, tambi?n intacto: 3 batches y 10 conjuntos de resultados, incluyendo diagn?sticos y guardas finales. No se omitieron consultas. La salida con registros individuales se dren?, pero sus valores no se guardan en la evidencia; solo metadatos/conteos. Los agregados guardan una vista previa limitada.

SHA-256 de los originales:

```text
04_views.sql: 89e47e276d3228779dce14e2cc33de563d72b055cd078179ca107c818ba69b93
05_validate.sql: 283008a88c7159bfb8fde276f42f7ff917215a53c92979b0122d0ba68a3d0d85
```

Adem?s de las guardas originales se verificaron posiciones, conversiones, elegibilidad, flags y contenido entre capas:

| Control adicional | Diferencias |
| --- | --- |
| bronze_orphan_file_rows | 0 |
| bronze_positions_missing_in_silver | 0 |
| silver_positions_without_bronze | 0 |
| eligible_positions_missing_in_gold | 0 |
| gold_positions_without_eligible_silver | 0 |
| silver_payload_mismatch_rows | 0 |
| silver_eligibility_mismatch_rows | 0 |
| silver_warning_mismatch_rows | 0 |
| gold_payload_mismatch_rows | 0 |

Una suma global correcta no prueba que cada registro sea correcto. Las pruebas aislaron dos importes alterados en sentidos opuestos, que pasan las sumas originales pero son detectados por la comparaci?n de valores. Tambi?n se prob? una distancia alterada sin afectar importes, un join duplicador y un promedio incorrecto de promedios. No se modific? 05 para atribuirle controles que no contiene: estos controles son complementarios.

## Pruebas de fallo y permisos

Se usaron 42 registros sint?ticos en una base SQL aislada que despu?s se elimin?. Las 21 comprobaciones cubren: archivo ausente, solo Bronze, solo Silver, diferencias monetarias, corrupci?n compensada, campo operativo alterado, Gold desactualizado, p?rdida de un hecho, archivo completo sin elegibles, NULL, ponderaci?n de promedios y duplicaci?n de joins. Los controles SQL esperados emitieron 50020/50021/50022 seg?n el caso; el pipeline restaurado termin? correcto.

La preparaci?n de DDL/roles us? bootstrap. La validaci?n se ejecut? con transit_app, sin sysadmin ni db_owner. El nuevo rol transit_analytics_reader solo concede SELECT sobre las cuatro vistas. El usuario actual conserva roles ETL, por lo que no se presenta como identidad exclusivamente de lectura. El usuario dedicado Power BI/API sigue pendiente.

## Reproducci?n y evidencia

```powershell
.\.venv\Scripts\python.exe tests/integration/validate_analytics_views.py
```

Este comando ejecuta 05 completo y los controles adicionales, sin DML. Consulta manual auxiliar: sql/views/validate_views.sql. Para repetir controles negativos usar tests/data_quality/validate_views_controls.py: crea/elimina exclusivamente una base sint?tica temporal y requiere bootstrap local.

- [bootstrap.json](bootstrap.json): DDL, hash y rol.
- [control-tests.json](control-tests.json): controles positivos/negativos, sin datos reales.
- [validation.json](validation.json): todos los resultados reales, metadatos del 05, previews agregados, conciliaci?n y errores.
- [artifacts.json](artifacts.json): hashes del c?digo y contrato probados, sin afirmar un commit inexistente.
- Contrato de grano/columnas y uso: docs/data_dictionary/analytical-views.md.

Las vistas tienen importes firmados, no utilidad ni KPI filtrado BI-005. La horaria no completa ceros ni ofrece denominador monetario no nulo; rutas no tiene eje temporal. Power BI, API, agente, extracci?n enriquecida de anomal?as, snapshots y CI completo no se consideran implementados por esta fase. Los datos originales y credenciales siguen excluidos de Git.
