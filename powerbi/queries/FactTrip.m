let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT file_id,source_row,pickup_date_key,pickup_time_key,pickup_zone_key,dropoff_zone_key,payment_key,vendor_key,rate_key,total_amount,distance_miles,duration_minutes,tip_amount,fare_amount,is_amount_eligible,is_distance_eligible,is_duration_eligible,is_amount_distance_eligible,is_tip_eligible FROM gold.vw_fact_trip WHERE snapshot_id=@SnapshotId",[SnapshotId=SnapshotId],[EnableFolding=true])
in Data
