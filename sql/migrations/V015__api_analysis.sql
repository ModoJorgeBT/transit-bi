-- T-026..T-061: narrow API commands, semantic read interfaces and analysis metadata.
ALTER TABLE ops.Job ADD phase VARCHAR(40) NULL;
ALTER TABLE ops.AnalysisRun ADD job_id UNIQUEIDENTIFIER NULL REFERENCES ops.Job(job_id),
 summary_json NVARCHAR(MAX) NULL CHECK(summary_json IS NULL OR ISJSON(summary_json)=1),
 unknown_zone_trips BIGINT NULL CHECK(unknown_zone_trips>=0);
CREATE TABLE ops.ApiIdempotency (
 key_hash CHAR(64) NOT NULL PRIMARY KEY,body_hash CHAR(64) NOT NULL,
 job_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.Job(job_id),created_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE INDEX IX_evaluation_summary ON gold.FactAnomalyEvaluation(analysis_id,state);
CREATE INDEX IX_alert_cursor ON ops.Alert(analysis_id,created_at_utc,alert_id) INCLUDE(severity,rule_id,bucket_start_local,pickup_zone_key);
GO
CREATE OR ALTER VIEW ops.v_run_manifest AS
 SELECT r.*,f.file_name,f.sha256,f.source_type,f.service,f.period,f.provenance,f.bytes,f.contract_version,
 p.snapshot_id,p.is_active,p.published_at_utc,p.catalog_version
 FROM ops.IngestionRun r JOIN ops.SourceFile f ON f.source_file_id=r.source_file_id
 LEFT JOIN ops.Publication p ON p.run_id=r.run_id;
GO
CREATE OR ALTER VIEW gold.v_metric_source AS SELECT *,payment_key AS payment_type FROM gold.FactTripSnapshot;
GO
CREATE OR ALTER VIEW gold.v_metric_quality AS SELECT q.*,d.calendar_date AS pickup_date
 FROM gold.FactQualityRow q LEFT JOIN gold.dim_date d ON d.date_key=q.pickup_date_key;
GO
CREATE OR ALTER PROCEDURE ops.usp_api_enqueue
 @key_hash CHAR(64),@body_hash CHAR(64),@kind VARCHAR(30),@parameters NVARCHAR(MAX),
 @snapshot_id UNIQUEIDENTIFIER=NULL,@config_hash CHAR(64)=NULL,@rules_version VARCHAR(80)=NULL,@config_json NVARCHAR(MAX)=NULL
WITH EXECUTE AS OWNER AS
BEGIN
 SET NOCOUNT ON; SET XACT_ABORT ON;
 BEGIN TRY
 BEGIN TRANSACTION;
 DECLARE @lock INT,@job UNIQUEIDENTIFIER,@analysis UNIQUEIDENTIFIER,@cached BIT=0;
 EXEC @lock=sys.sp_getapplock @Resource='TransitBI_api_enqueue',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=15000;
 IF @lock<0 THROW 50300,'queue_unavailable',1;
 IF @kind NOT IN ('ingestion','analysis') OR ISJSON(@parameters)<>1 THROW 50301,'invalid_job',1;
 IF EXISTS(SELECT 1 FROM ops.ApiIdempotency WHERE key_hash=@key_hash)
 BEGIN
  IF EXISTS(SELECT 1 FROM ops.ApiIdempotency WHERE key_hash=@key_hash AND body_hash<>@body_hash) THROW 50302,'idempotency_conflict',1;
  SELECT @job=job_id FROM ops.ApiIdempotency WHERE key_hash=@key_hash;
  SET @cached=1;
 END
 ELSE
 BEGIN
  IF @kind='analysis'
  BEGIN
   IF NOT EXISTS(SELECT 1 FROM ops.Publication WHERE snapshot_id=@snapshot_id) THROW 50303,'snapshot_not_published',1;
   SELECT @analysis=analysis_id FROM ops.AnalysisRun WHERE snapshot_id=@snapshot_id AND config_hash=@config_hash;
   SELECT @job=a.job_id FROM ops.AnalysisRun a JOIN ops.Job j ON j.job_id=a.job_id
    WHERE a.analysis_id=@analysis AND j.state IN ('queued','running','retry_wait','succeeded');
   IF EXISTS(SELECT 1 FROM ops.AnalysisRun WHERE analysis_id=@analysis AND state='succeeded') SET @cached=1;
   IF @job IS NOT NULL SET @cached=1;
  END;
  IF @kind='ingestion' AND JSON_VALUE(@parameters,'$.source_mode')='official'
  BEGIN
   SELECT TOP(1) @job=r.job_id FROM ops.IngestionRun r JOIN ops.SourceFile f ON f.source_file_id=r.source_file_id
    JOIN ops.Publication p ON p.run_id=r.run_id JOIN ops.Job j ON j.job_id=r.job_id AND j.state='succeeded'
    WHERE f.service='yellow' AND f.period='20240101' AND f.source_type='yellow_trips' AND f.provenance='official_download'
    AND r.transformation_version='canonical-v1' AND r.quality_version='quality-v1' AND r.state='succeeded'
    ORDER BY r.finished_at_utc DESC;
   IF @job IS NOT NULL SET @cached=1;
  END;
  IF @job IS NULL
  BEGIN
   SET @job=NEWID();
   INSERT ops.Job(job_id,job_type,parameters,parameters_hash,idempotency_key,state,finished_at_utc)
    VALUES(@job,@kind,@parameters,@body_hash,@key_hash,CASE WHEN @cached=1 THEN 'succeeded' ELSE 'queued' END,CASE WHEN @cached=1 THEN SYSUTCDATETIME() END);
   IF @kind='analysis'
   BEGIN
    IF @analysis IS NULL
    BEGIN
     SET @analysis=NEWID();
     INSERT ops.AnalysisRun(analysis_id,snapshot_id,rules_version,config_hash,config_json,state,job_id)
      VALUES(@analysis,@snapshot_id,@rules_version,@config_hash,@config_json,'running',@job);
    END
    ELSE UPDATE ops.AnalysisRun SET job_id=@job,state=CASE WHEN @cached=1 THEN state ELSE 'running' END,finished_at_utc=CASE WHEN @cached=1 THEN finished_at_utc END WHERE analysis_id=@analysis;
   END;
  END;
  INSERT ops.ApiIdempotency(key_hash,body_hash,job_id) VALUES(@key_hash,@body_hash,@job);
 END;
 SELECT j.job_id,j.state,@cached AS reused,
  (SELECT TOP(1) run_id FROM ops.IngestionRun WHERE job_id=j.job_id ORDER BY started_at_utc DESC) AS run_id,
  (SELECT TOP(1) analysis_id FROM ops.AnalysisRun WHERE job_id=j.job_id ORDER BY started_at_utc DESC) AS analysis_id
 FROM ops.Job j WHERE j.job_id=@job;
 COMMIT;
 END TRY
 BEGIN CATCH
  IF @@TRANCOUNT>0 ROLLBACK;
  THROW;
 END CATCH;
END;
GO
GRANT EXECUTE ON OBJECT::ops.usp_api_enqueue TO transit_api_role;
GRANT SELECT ON OBJECT::ops.v_run_manifest TO transit_api_role;
GRANT SELECT ON OBJECT::gold.v_metric_source TO transit_api_role;
GRANT SELECT ON OBJECT::gold.v_metric_quality TO transit_api_role;
GRANT SELECT ON OBJECT::silver.QualityIssue TO transit_api_role;
GRANT SELECT ON OBJECT::gold.dim_zone TO transit_api_role;
GRANT SELECT ON OBJECT::gold.FactAnomalyEvaluation TO transit_api_role;
