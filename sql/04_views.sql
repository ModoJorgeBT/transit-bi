/* 04 | Vistas para BI y futuro monitoreo. Sin duplicar importes por joins. */
USE TransitBI;
GO
CREATE OR ALTER VIEW gold.v_daily_kpi AS
SELECT d.calendar_date, COUNT_BIG(*) AS trip_records,
 COUNT_BIG(total_amount) AS records_with_amount,
 SUM(total_amount) AS signed_total_amount_usd,
 AVG(total_amount) AS avg_total_amount_usd,
 AVG(CAST(duration_seconds AS DECIMAL(19,4)))/60.0 AS avg_duration_minutes,
 AVG(distance_miles) AS avg_distance_miles,
 COUNT_BIG(CASE WHEN has_negative_amount=1 THEN 1 END) AS negative_records
FROM gold.fact_trip f JOIN gold.dim_date d ON f.pickup_date_key=d.date_key
GROUP BY d.calendar_date;
GO
-- Grano: fecha de origen, hora de origen y zona de origen. No rellena horas sin registros.
CREATE OR ALTER VIEW gold.v_hourly_zone AS
SELECT d.calendar_date,t.time_key AS pickup_hour,z.zone_key,z.borough,z.zone_name,
 COUNT_BIG(*) AS trip_records,SUM(f.total_amount) AS signed_total_amount_usd,
 AVG(CAST(f.duration_seconds AS DECIMAL(19,4)))/60.0 AS avg_duration_minutes
FROM gold.fact_trip f JOIN gold.dim_date d ON f.pickup_date_key=d.date_key
 JOIN gold.dim_time t ON f.pickup_time_key=t.time_key
 JOIN gold.dim_zone z ON f.pickup_zone_key=z.zone_key
GROUP BY d.calendar_date,t.time_key,z.zone_key,z.borough,z.zone_name;
GO
-- Origen y destino son dos roles de la misma dimensión física.
CREATE OR ALTER VIEW gold.v_routes AS
SELECT f.pickup_zone_key,p.zone_name AS pickup_zone,f.dropoff_zone_key,q.zone_name AS dropoff_zone,
 COUNT_BIG(*) AS trip_records,SUM(f.total_amount) AS signed_total_amount_usd
FROM gold.fact_trip f JOIN gold.dim_zone p ON p.zone_key=f.pickup_zone_key
 JOIN gold.dim_zone q ON q.zone_key=f.dropoff_zone_key
GROUP BY f.pickup_zone_key,p.zone_name,f.dropoff_zone_key,q.zone_name;
GO
CREATE OR ALTER VIEW audit.v_reconciliation AS
WITH b AS (SELECT file_id,COUNT_BIG(*) AS n FROM bronze.yellow_trip_raw GROUP BY file_id),
 s AS (SELECT file_id,COUNT_BIG(*) AS n,COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END) AS eligible FROM silver.yellow_trip GROUP BY file_id),
 g AS (SELECT file_id,COUNT_BIG(*) AS n FROM gold.fact_trip GROUP BY file_id)
SELECT a.file_id,a.file_name,a.source_month,a.expected_rows,COALESCE(b.n,0) AS bronze_rows,
 COALESCE(s.n,0) AS silver_rows,COALESCE(s.eligible,0) AS silver_eligible,
 COALESCE(s.n-s.eligible,0) AS silver_rejected,COALESCE(g.n,0) AS gold_rows,
 CASE WHEN a.expected_rows=COALESCE(b.n,0) AND b.n=s.n AND COALESCE(s.eligible,0)=COALESCE(g.n,0)
 AND EXISTS(SELECT 1 FROM audit.etl_run r WHERE r.file_id=a.file_id AND r.layer='gold'
 AND r.run_id>(SELECT COALESCE(MAX(run_id),0) FROM audit.etl_run WHERE file_id=a.file_id AND layer='silver'))
 THEN 'OK' ELSE 'PENDING_OR_MISMATCH' END AS status
FROM audit.ingestion_file a LEFT JOIN b ON a.file_id=b.file_id LEFT JOIN s ON a.file_id=s.file_id LEFT JOIN g ON a.file_id=g.file_id;
GO
