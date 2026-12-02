let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT alert_id,pickup_date_key,pickup_time_key,pickup_zone_key,severity,rule_id,observed_value,baseline_median,explanation_state,explanation_origin,explanation_text FROM gold.vw_fact_alert WHERE analysis_id=@AnalysisId",[AnalysisId=AnalysisId],[EnableFolding=true])
in Data
