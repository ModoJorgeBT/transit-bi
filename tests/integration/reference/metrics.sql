-- T-047 / OB-004 / BI-004..010, PR-015. Independent SQL reference.
-- #metric_input is a synthetic fixture or an explicitly fixed snapshot extract.
WITH filtered AS (
 SELECT * FROM #metric_input WHERE pickup_date>=? AND pickup_date<=?
 AND (? IS NULL OR pickup_zone_key=?) AND (? IS NULL OR dropoff_zone_key=?)
 AND is_eligible=1
), totals AS (
 SELECT COUNT_BIG(*) AS valid_trips,
 COUNT_BIG(CASE WHEN total_amount>=0 THEN 1 END) AS amount_records,
 SUM(CASE WHEN total_amount>=0 THEN total_amount END) AS amount_total,
 SUM(CASE WHEN distance_miles>=0 THEN distance_miles END) AS distance_sum,
 COUNT_BIG(CASE WHEN distance_miles>=0 THEN 1 END) AS distance_records,
 SUM(CASE WHEN duration_seconds>0 THEN CONVERT(DECIMAL(38,6),duration_seconds)/60 END) AS duration_sum,
 COUNT_BIG(CASE WHEN duration_seconds>0 THEN 1 END) AS duration_records,
 SUM(CASE WHEN total_amount>=0 AND distance_miles>0 THEN total_amount END) AS common_amount,
 SUM(CASE WHEN total_amount>=0 AND distance_miles>0 THEN distance_miles END) AS common_distance,
 SUM(CASE WHEN payment_type=1 AND tip_amount>=0 AND fare_amount>0 THEN tip_amount END) AS card_tips,
 SUM(CASE WHEN payment_type=1 AND tip_amount>=0 AND fare_amount>0 THEN fare_amount END) AS card_fares
 FROM filtered
)
SELECT valid_trips,amount_records,amount_total,amount_total/NULLIF(amount_records,0) AS amount_average,
 distance_sum/NULLIF(distance_records,0) AS distance_average,
 duration_sum/NULLIF(duration_records,0) AS duration_average,
 common_amount/NULLIF(common_distance,0) AS amount_per_mile,
 card_tips,card_tips/NULLIF(card_fares,0) AS card_tip_rate
FROM totals;
