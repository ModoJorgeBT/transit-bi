/* 05 | Ejecutar luego de construir Gold. Consultas de diagnóstico y prueba. */
USE TransitBI;
GO
SELECT * FROM audit.v_reconciliation ORDER BY source_month;
SELECT * FROM audit.etl_run ORDER BY run_id;
SELECT * FROM silver.v_quality_summary ORDER BY records DESC;
SELECT TOP (20) * FROM silver.v_trip_rejected ORDER BY file_id,source_row;
SELECT TOP (31) * FROM gold.v_daily_kpi ORDER BY calendar_date;
SELECT TOP (20) * FROM gold.v_routes ORDER BY trip_records DESC;
-- Las sumas monetarias de Gold deben coincidir con Silver elegible.
SELECT 'silver' AS layer,COUNT_BIG(*) AS rows,SUM(total_amount) AS signed_total FROM silver.yellow_trip WHERE is_eligible=1
UNION ALL SELECT 'gold',COUNT_BIG(*),SUM(total_amount) FROM gold.fact_trip;
-- Códigos que no encontraron correspondencia geográfica.
SELECT COUNT_BIG(*) AS unknown_pickup FROM gold.fact_trip WHERE pickup_zone_key=-1;
SELECT COUNT_BIG(*) AS unknown_dropoff FROM gold.fact_trip WHERE dropoff_zone_key=-1;
-- La consulta debe devolver cero registros para una carga terminada.
SELECT * FROM gold.fact_trip WHERE duration_seconds<=0 OR duration_seconds>86400 OR distance_miles<0;
GO
-- Prueba automatizable de reconciliación y montos por archivo.
IF NOT EXISTS(SELECT 1 FROM audit.ingestion_file) THROW 50020,'No hay archivos cargados.',1;
IF EXISTS(SELECT 1 FROM audit.v_reconciliation WHERE status<>'OK') THROW 50021,'Reconciliacion fallida o incompleta.',1;
IF EXISTS(
 SELECT file_id,COUNT_BIG(total_amount),SUM(total_amount) FROM silver.yellow_trip WHERE is_eligible=1 GROUP BY file_id
 EXCEPT SELECT file_id,COUNT_BIG(total_amount),SUM(total_amount) FROM gold.fact_trip GROUP BY file_id
) THROW 50022,'Diferencia de importes entre Silver y Gold.',1;
PRINT 'Validaciones de reconciliacion correctas.';
GO
