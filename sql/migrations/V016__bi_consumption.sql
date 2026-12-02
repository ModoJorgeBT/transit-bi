-- T-069..076 / OB-003..005 / BI-001..014: snapshot-scoped semantic interfaces.
CREATE OR ALTER VIEW gold.vw_fact_trip AS
 SELECT f.*,CONVERT(DECIMAL(28,10),f.duration_seconds)/60 AS duration_minutes,
 CAST(CASE WHEN total_amount>=0 THEN 1 ELSE 0 END AS BIT) AS is_amount_eligible,
 CAST(CASE WHEN distance_miles>=0 THEN 1 ELSE 0 END AS BIT) AS is_distance_eligible,
 CAST(CASE WHEN duration_seconds>0 THEN 1 ELSE 0 END AS BIT) AS is_duration_eligible,
 CAST(CASE WHEN total_amount>=0 AND distance_miles>0 THEN 1 ELSE 0 END AS BIT) AS is_amount_distance_eligible,
 CAST(CASE WHEN payment_key=1 AND tip_amount>=0 AND fare_amount>0 THEN 1 ELSE 0 END AS BIT) AS is_tip_eligible
 FROM gold.FactTripSnapshot f;
GO
CREATE OR ALTER VIEW gold.vw_fact_quality AS SELECT *,is_eligible AS is_accepted FROM gold.FactQualityRow;
GO
CREATE OR ALTER VIEW gold.vw_fact_alert AS
 SELECT a.*,CAST(CONVERT(CHAR(8),bucket_start_local,112) AS INT) AS pickup_date_key,
 DATEPART(HOUR,bucket_start_local) AS pickup_time_key
 FROM ops.v_alert_evidence a;
GO
CREATE OR ALTER VIEW gold.vw_dim_zone AS SELECT * FROM gold.dim_zone;
GO
CREATE OR ALTER VIEW gold.vw_dim_date AS SELECT * FROM gold.dim_date;
GO
CREATE OR ALTER VIEW gold.vw_dim_hour AS SELECT * FROM gold.dim_time;
GO
CREATE OR ALTER VIEW gold.vw_dim_payment AS SELECT * FROM gold.dim_payment;
GO
CREATE OR ALTER VIEW gold.vw_dim_vendor AS SELECT * FROM gold.dim_vendor;
GO
CREATE OR ALTER VIEW gold.vw_dim_rate AS SELECT * FROM gold.dim_rate;
GO
GRANT SELECT ON OBJECT::gold.vw_fact_trip TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_fact_quality TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_fact_alert TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_dim_zone TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_dim_date TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_dim_hour TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_dim_payment TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_dim_vendor TO transit_api_role,transit_powerbi_role;
GRANT SELECT ON OBJECT::gold.vw_dim_rate TO transit_api_role,transit_powerbi_role;
