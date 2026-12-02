let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT pickup_date_key,pickup_time_key,pickup_zone_key,dropoff_zone_key,is_accepted,has_quality_issue FROM gold.vw_fact_quality WHERE snapshot_id=@SnapshotId",[SnapshotId=SnapshotId],[EnableFolding=true])
in Data
