/* Read-only diagnostics for the six-dimension star; no dependency on 04/05. */
USE TransitBI;
GO
DECLARE @file_id BIGINT=1;

SELECT
    (SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw WHERE file_id=@file_id) AS bronze_rows,
    (SELECT COUNT_BIG(*) FROM silver.yellow_trip WHERE file_id=@file_id) AS silver_rows,
    (SELECT COUNT_BIG(*) FROM silver.yellow_trip WHERE file_id=@file_id AND is_eligible=1) AS silver_eligible,
    (SELECT COUNT_BIG(*) FROM gold.fact_trip WHERE file_id=@file_id) AS gold_rows;

SELECT 'dim_date' AS dimension_name,COUNT_BIG(*) AS dimension_rows FROM gold.dim_date
UNION ALL SELECT 'dim_time',COUNT_BIG(*) FROM gold.dim_time
UNION ALL SELECT 'dim_zone',COUNT_BIG(*) FROM gold.dim_zone
UNION ALL SELECT 'dim_vendor',COUNT_BIG(*) FROM gold.dim_vendor
UNION ALL SELECT 'dim_payment',COUNT_BIG(*) FROM gold.dim_payment
UNION ALL SELECT 'dim_rate',COUNT_BIG(*) FROM gold.dim_rate;

SELECT MIN(calendar_date) AS calendar_start,MAX(calendar_date) AS calendar_end,
       COUNT_BIG(*) AS days_in_calendar
FROM gold.dim_date;

-- Signed source amounts, not profit or a KPI that excludes negative amounts.
SELECT 'silver_eligible' AS layer,COUNT_BIG(*) AS record_count,
       COUNT_BIG(total_amount) AS records_with_total,SUM(total_amount) AS signed_total_usd
FROM silver.yellow_trip WHERE file_id=@file_id AND is_eligible=1
UNION ALL
SELECT 'gold',COUNT_BIG(*),COUNT_BIG(total_amount),SUM(total_amount)
FROM gold.fact_trip WHERE file_id=@file_id;

SELECT COUNT_BIG(CASE WHEN pickup_zone_key=-1 THEN 1 END) AS unmatched_pickup_zone,
       COUNT_BIG(CASE WHEN dropoff_zone_key=-1 THEN 1 END) AS unmatched_dropoff_zone
FROM gold.fact_trip WHERE file_id=@file_id;

SELECT name AS foreign_key_name,OBJECT_SCHEMA_NAME(referenced_object_id) AS referenced_schema,
       OBJECT_NAME(referenced_object_id) AS referenced_table,is_disabled,is_not_trusted
FROM sys.foreign_keys WHERE parent_object_id=OBJECT_ID(N'gold.fact_trip');

SELECT run_id,layer,processed_rows,eligible_rows,finished_at_utc
FROM audit.etl_run WHERE file_id=@file_id ORDER BY run_id;
GO
