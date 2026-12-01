/* Read-only analytical rollups. Execute after complete 04_views.sql / 05_validate.sql.
   Signed totals preserve negatives; never AVG already aggregated averages. */
USE TransitBI;
GO
SELECT * FROM audit.v_reconciliation ORDER BY source_month;
GO
WITH totals AS (
    SELECT 'gold.fact_trip' AS source_name,COUNT_BIG(*) AS trip_records,
           SUM(total_amount) AS signed_total_amount_usd FROM gold.fact_trip
    UNION ALL
    SELECT 'gold.v_daily_kpi',SUM(trip_records),SUM(signed_total_amount_usd) FROM gold.v_daily_kpi
    UNION ALL
    SELECT 'gold.v_hourly_zone',SUM(trip_records),SUM(signed_total_amount_usd) FROM gold.v_hourly_zone
    UNION ALL
    SELECT 'gold.v_routes',SUM(trip_records),SUM(signed_total_amount_usd) FROM gold.v_routes
)
SELECT source_name,trip_records,signed_total_amount_usd FROM totals ORDER BY source_name;
GO
SELECT COUNT_BIG(*) AS daily_groups FROM gold.v_daily_kpi;
SELECT COUNT_BIG(*) AS hourly_zone_groups FROM gold.v_hourly_zone;
SELECT COUNT_BIG(*) AS route_groups FROM gold.v_routes;
GO
-- Deeper row-level and per-group checks, including averages/NULLs:
-- .venv/Scripts/python.exe tests/integration/validate_analytics_views.py
