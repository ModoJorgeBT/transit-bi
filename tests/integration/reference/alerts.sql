-- T-047 / BI-011: explanations never multiply deterministic alert rows.
SELECT COUNT_BIG(*) AS alerts_n1,COUNT_BIG(CASE WHEN severity='high' THEN 1 END) AS alerts_high
FROM ops.Alert WHERE analysis_id=?;
