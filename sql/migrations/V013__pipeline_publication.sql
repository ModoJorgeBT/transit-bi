-- T-040..T-045 / DAT-018..020: staging is disposable; Bronze/Silver rows are not.
SELECT TOP(0) * INTO ops.SilverStage FROM silver.yellow_trip;
ALTER TABLE ops.SilverStage ADD run_id UNIQUEIDENTIFIER NOT NULL;
CREATE INDEX IX_silver_stage_run ON ops.SilverStage(run_id,file_id,source_row);
GRANT SELECT,INSERT,DELETE ON OBJECT::ops.SilverStage TO transit_worker_role;
GO
CREATE OR ALTER PROCEDURE ops.usp_publish
 @run_id UNIQUEIDENTIFIER,@file_id BIGINT,@catalog_version VARCHAR(100),@inject_failure BIT=0,
 @job_id UNIQUEIDENTIFIER=NULL,@lease_owner UNIQUEIDENTIFIER=NULL
WITH EXECUTE AS OWNER
AS
BEGIN
 SET NOCOUNT ON; SET XACT_ABORT ON;
 BEGIN TRY
  BEGIN TRANSACTION;
  DECLARE @lock INT;
  EXEC @lock=sys.sp_getapplock @Resource='TransitBI_transform',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=15000;
  IF @lock<0 THROW 50202,'publication_lock',1;
  IF @job_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM ops.Job WHERE job_id=@job_id AND state='running' AND lease_owner=@lease_owner AND lease_expires_at_utc>SYSUTCDATETIME())
   THROW 50209,'lease_lost',1;
  IF EXISTS(SELECT 1 FROM ops.Publication WHERE run_id=@run_id)
  BEGIN COMMIT; RETURN; END;
  DECLARE @received BIGINT,@accepted BIGINT,@rejected BIGINT,@observed BIGINT,@source_id UNIQUEIDENTIFIER,@service VARCHAR(20),@period DATE;
  SELECT @source_id=r.source_file_id,@service=f.service,@period=f.period,@received=f.expected_rows
   FROM ops.IngestionRun r JOIN ops.SourceFile f ON f.source_file_id=r.source_file_id
   WHERE r.run_id=@run_id AND r.state='running';
  IF @source_id IS NULL THROW 50203,'invalid_run_state',1;
  IF NOT EXISTS(SELECT 1 FROM ops.SourceLegacyMap WHERE source_file_id=@source_id AND file_id=@file_id)
   THROW 50204,'source_mapping_mismatch',1;
  SELECT @accepted=COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END),
   @rejected=COUNT_BIG(CASE WHEN is_eligible=0 THEN 1 END),
   @observed=COUNT_BIG(CASE WHEN has_quality_issue=1 THEN 1 END)
   FROM silver.yellow_trip WHERE file_id=@file_id;
  IF @received<>@accepted+@rejected THROW 50205,'reconciliation_failed',1;
  IF CONVERT(DECIMAL(38,0),@rejected)*100>CONVERT(DECIMAL(38,0),@received)*5
   THROW 50206,'quality_gate_failed',1;
  EXEC gold.usp_build @file_id=@file_id;
  IF @inject_failure=1 THROW 50207,'synthetic_failure_after_gold_replace',1;
  IF (SELECT COUNT_BIG(*) FROM gold.fact_trip WHERE file_id=@file_id)<>@accepted
   THROW 50205,'reconciliation_failed',1;
  DECLARE @snapshot UNIQUEIDENTIFIER=NEWID();
  UPDATE ops.Publication SET is_active=0 WHERE service=@service AND period=@period AND is_active=1;
  INSERT ops.Publication(snapshot_id,run_id,service,period,catalog_version,is_active)
   VALUES(@snapshot,@run_id,@service,@period,@catalog_version,1);
  DECLARE @columns NVARCHAR(MAX),@sql NVARCHAR(MAX);
  SELECT @columns=STRING_AGG(CONVERT(NVARCHAR(MAX),QUOTENAME(name)),',') WITHIN GROUP(ORDER BY column_id)
   FROM sys.columns WHERE object_id=OBJECT_ID('gold.fact_trip');
  SET @sql=N'INSERT gold.FactTripSnapshot(snapshot_id,'+@columns+N') SELECT @snapshot,'+@columns+N' FROM gold.fact_trip WHERE file_id=@file';
  EXEC sp_executesql @sql,N'@snapshot UNIQUEIDENTIFIER,@file BIGINT',@snapshot,@file_id;
  INSERT gold.FactQualityRow(snapshot_id,file_id,source_row,pickup_date_key,pickup_time_key,pickup_zone_key,is_eligible,has_quality_issue,dropoff_zone_key)
   SELECT @snapshot,s.file_id,s.source_row,d.date_key,CASE WHEN d.date_key IS NOT NULL THEN DATEPART(HOUR,s.pickup_at) END,
    COALESCE(p.zone_key,-1),s.is_eligible,s.has_quality_issue,COALESCE(q.zone_key,-1)
   FROM silver.yellow_trip s LEFT JOIN gold.dim_date d ON d.calendar_date=CONVERT(DATE,s.pickup_at)
    LEFT JOIN gold.dim_zone p ON p.zone_key=s.pickup_zone_id LEFT JOIN gold.dim_zone q ON q.zone_key=s.dropoff_zone_id
   WHERE s.file_id=@file_id;
  UPDATE ops.IngestionRun SET state='succeeded',received_rows=@received,silver_rows=@received,
   accepted_rows=@accepted,rejected_rows=@rejected,observed_rows=@observed,gold_trip_rows=@accepted,finished_at_utc=SYSUTCDATETIME()
   WHERE run_id=@run_id;
  COMMIT;
 END TRY
 BEGIN CATCH
  IF @@TRANCOUNT>0 ROLLBACK;
  THROW;
 END CATCH
END;
GO
GRANT EXECUTE ON OBJECT::ops.usp_publish TO transit_worker_role;
