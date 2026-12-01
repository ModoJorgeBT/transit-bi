-- T-047: ALLSELECTED-style populations retain the other effective filters.
-- #selected_zones and #selected_payments contain allowed selected natural keys.
WITH population AS (
 SELECT i.* FROM #metric_input i
 WHERE i.is_eligible=1 AND pickup_date>=? AND pickup_date<=?
 AND (? IS NULL OR dropoff_zone_key=?)
 AND EXISTS(SELECT 1 FROM #selected_zones z WHERE z.zone_key=i.pickup_zone_key)
 AND EXISTS(SELECT 1 FROM #selected_payments p WHERE p.payment_key=i.payment_type)
), grouped AS (
 SELECT pickup_zone_key,payment_type,COUNT_BIG(*) AS trips FROM population GROUP BY pickup_zone_key,payment_type
)
SELECT pickup_zone_key,payment_type,trips,
 CONVERT(DECIMAL(28,10),SUM(trips) OVER(PARTITION BY pickup_zone_key))/NULLIF(SUM(trips) OVER(),0) AS origin_share,
 CONVERT(DECIMAL(28,10),SUM(trips) OVER(PARTITION BY payment_type))/NULLIF(SUM(trips) OVER(),0) AS payment_share
FROM grouped;
