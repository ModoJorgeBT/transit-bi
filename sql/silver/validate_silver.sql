/* Read-only checks, before building Gold. Policy IDs are mapped in spec.md 6.1. */
USE TransitBI;
GO
DECLARE @file_id BIGINT=1;

SELECT file_id,
    COUNT_BIG(*) AS total_silver,
    COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END) AS eligible_records,
    COUNT_BIG(CASE WHEN is_eligible=0 THEN 1 END) AS rejected_records,
    COUNT_BIG(CASE WHEN has_negative_amount=1 THEN 1 END) AS negative_amount_records,
    COUNT_BIG(CASE WHEN has_missing_total=1 THEN 1 END) AS missing_total_records,
    COUNT_BIG(CASE WHEN has_passenger_issue=1 THEN 1 END) AS irregular_passenger_records,
    COUNT_BIG(CASE WHEN has_zero_distance=1 THEN 1 END) AS zero_distance_records
FROM silver.yellow_trip
WHERE file_id=@file_id
GROUP BY file_id;

-- A record can have multiple causes; do not add these counts as unique rows.
SELECT rule_id,records
FROM silver.v_quality_rule_counts
WHERE file_id=@file_id
ORDER BY rule_id;

SELECT dq_reason,records
FROM silver.v_quality_summary
WHERE file_id=@file_id
ORDER BY records DESC,dq_reason;

SELECT run_id,file_id,layer,processed_rows,eligible_rows,finished_at_utc
FROM audit.etl_run
WHERE file_id=@file_id AND layer='silver'
ORDER BY run_id;
GO
