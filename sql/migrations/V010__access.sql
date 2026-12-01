-- T-014/T-022: consumers keep original Power BI objects; no raw access for API/BI.
-- @include sql/04_views.sql
GRANT SELECT, INSERT ON SCHEMA::bronze TO transit_worker_role;
DENY UPDATE, DELETE ON SCHEMA::bronze TO transit_worker_role;
GRANT SELECT, INSERT, UPDATE ON SCHEMA::silver TO transit_worker_role;
DENY DELETE ON SCHEMA::silver TO transit_worker_role;
GRANT SELECT, INSERT, UPDATE ON SCHEMA::ops TO transit_worker_role;
GRANT SELECT, INSERT ON SCHEMA::gold TO transit_worker_role;
GRANT UPDATE ON OBJECT::gold.dim_zone TO transit_worker_role;
GRANT EXECUTE ON OBJECT::silver.usp_build TO transit_worker_role;
GRANT EXECUTE ON OBJECT::gold.usp_build TO transit_worker_role;
DENY UPDATE, DELETE ON OBJECT::gold.FactAnomalyEvaluation TO transit_worker_role;
DENY UPDATE, DELETE ON OBJECT::ops.Alert TO transit_worker_role;
GRANT SELECT ON OBJECT::ops.Job TO transit_api_role;
GRANT SELECT ON OBJECT::ops.Publication TO transit_api_role;
GRANT SELECT ON OBJECT::ops.AnalysisRun TO transit_api_role;
GRANT SELECT ON OBJECT::ops.Alert TO transit_api_role;
GRANT SELECT ON OBJECT::ops.AlertExplanation TO transit_api_role;
-- @consumer_grants
