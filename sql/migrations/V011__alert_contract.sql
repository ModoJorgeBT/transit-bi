-- T-021 / IA-012: deterministic evidence fields, separate from explanation attempts.
-- The platform evaluation tables are new and empty in this phase; never invent
-- metrics/supports for existing evaluations during a later upgrade.
IF EXISTS(SELECT 1 FROM gold.FactAnomalyEvaluation)
 THROW 50110,'Migrate existing evaluation evidence explicitly before adding required fields.',1;
ALTER TABLE gold.FactAnomalyEvaluation ADD
 metric VARCHAR(80) NOT NULL,
 unit VARCHAR(30) NOT NULL,
 reference_support BIGINT NOT NULL CHECK(reference_support>=0),
 thresholds_json NVARCHAR(MAX) NOT NULL CHECK(ISJSON(thresholds_json)=1),
 bucket_end_local AS DATEADD(HOUR,1,bucket_start_local) PERSISTED;
GO
CREATE OR ALTER VIEW ops.v_alert_evidence AS
SELECT a.alert_id,a.analysis_id,r.snapshot_id,a.rule_id,r.rules_version AS ruleset_version,
 e.bucket_start_local,e.bucket_end_local,e.pickup_zone_key,e.pickup_zone_key AS location_id,
 e.metric,e.unit,e.observed_value,e.median_value AS baseline_median,e.mad AS baseline_mad,
 e.score AS robust_score,e.absolute_deviation,e.relative_deviation,
 e.support_count AS observed_support,e.reference_support,e.reference_count AS reference_bucket_count,
 e.thresholds_json,e.direction,a.severity,
 CAST('N1' AS VARCHAR(2)) AS attention_level,CAST('retrospective' AS VARCHAR(20)) AS analysis_mode,
 a.created_at_utc,COALESCE(x.state,'pending') AS explanation_state,
 e.reference_bucket_dates,e.reference_values,e.eligible_population,e.evidence_json,e.decision_reason
FROM ops.Alert a
JOIN ops.AnalysisRun r ON r.analysis_id=a.analysis_id
JOIN gold.FactAnomalyEvaluation e ON e.analysis_id=a.analysis_id AND e.rule_id=a.rule_id
 AND e.bucket_start_local=a.bucket_start_local AND e.pickup_zone_key=a.pickup_zone_key
OUTER APPLY(SELECT TOP(1) state FROM ops.AlertExplanation x WHERE x.alert_id=a.alert_id
 ORDER BY x.created_at_utc DESC,x.explanation_id DESC) x;
GO
GRANT SELECT ON OBJECT::ops.v_alert_evidence TO transit_api_role;
