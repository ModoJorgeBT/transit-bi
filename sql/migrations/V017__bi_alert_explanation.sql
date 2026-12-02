-- T-073 / BI-011: one row per alert, prefer a valid explanation over later failures.
CREATE OR ALTER VIEW gold.vw_fact_alert AS
 SELECT a.alert_id,a.analysis_id,a.snapshot_id,a.rule_id,a.ruleset_version,
 a.bucket_start_local,a.bucket_end_local,a.pickup_zone_key,a.location_id,a.metric,a.unit,
 a.observed_value,a.baseline_median,a.baseline_mad,a.robust_score,a.absolute_deviation,a.relative_deviation,
 a.observed_support,a.reference_support,a.reference_bucket_count,a.thresholds_json,a.direction,a.severity,
 a.attention_level,a.analysis_mode,a.created_at_utc,COALESCE(x.state,a.explanation_state) AS explanation_state,
 JSON_VALUE(x.explanation_json,'$.origin') AS explanation_origin,
 JSON_VALUE(x.explanation_json,'$.summary') AS explanation_text,
 CAST(CONVERT(CHAR(8),a.bucket_start_local,112) AS INT) AS pickup_date_key,
 DATEPART(HOUR,a.bucket_start_local) AS pickup_time_key
 FROM ops.v_alert_evidence a
 OUTER APPLY(SELECT TOP(1) state,explanation_json FROM ops.AlertExplanation e WHERE e.alert_id=a.alert_id
 ORDER BY CASE WHEN e.state='succeeded' THEN 0 ELSE 1 END,e.created_at_utc DESC,e.explanation_id DESC)x;
