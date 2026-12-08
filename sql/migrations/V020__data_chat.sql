-- T-087 / OB-004, OB-007, OB-008 / CHAT-002..005: additive chat queue and bounded spend.
DECLARE @check SYSNAME;
SELECT @check=name FROM sys.check_constraints WHERE parent_object_id=OBJECT_ID('ops.Job') AND definition LIKE '%job_type%';
IF @check IS NULL THROW 50310,'job_type_constraint_missing',1;
EXEC('ALTER TABLE ops.Job DROP CONSTRAINT '+@check);
ALTER TABLE ops.Job ADD CONSTRAINT CK_Job_type CHECK(job_type IN ('ingestion','analysis','explanation','chat'));
CREATE TABLE ops.ChatQuestion (
 job_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY REFERENCES ops.Job(job_id),
 snapshot_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.Publication(snapshot_id),
 created_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(),
 attempt_started_at_utc DATETIME2(6) NULL,
 result_json NVARCHAR(MAX) NULL CHECK(result_json IS NULL OR ISJSON(result_json)=1),
 model VARCHAR(100) NULL, prompt_version VARCHAR(30) NOT NULL DEFAULT 'chat-v1',
 input_tokens INT NULL, output_tokens INT NULL
);
CREATE INDEX IX_ChatQuestion_budget ON ops.ChatQuestion(created_at_utc);
GRANT SELECT ON OBJECT::ops.ChatQuestion TO transit_api_role;
GRANT SELECT,UPDATE ON OBJECT::ops.ChatQuestion TO transit_worker_role;
GO
CREATE OR ALTER PROCEDURE ops.usp_chat_enqueue
 @key_hash CHAR(64),@body_hash CHAR(64),@parameters NVARCHAR(MAX),@snapshot_id UNIQUEIDENTIFIER
WITH EXECUTE AS OWNER AS
BEGIN
 SET NOCOUNT ON; SET XACT_ABORT ON;
 BEGIN TRY
 BEGIN TRANSACTION;
 DECLARE @lock INT,@job UNIQUEIDENTIFIER,@cached BIT=0;
 EXEC @lock=sys.sp_getapplock @Resource='TransitBI_chat_enqueue',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=15000;
 IF @lock<0 THROW 50300,'queue_unavailable',1;
 IF ISJSON(@parameters)<>1 THROW 50301,'invalid_job',1;
 SELECT @job=job_id FROM ops.ApiIdempotency WHERE key_hash=@key_hash;
 IF @job IS NOT NULL
 BEGIN
  IF EXISTS(SELECT 1 FROM ops.ApiIdempotency WHERE key_hash=@key_hash AND body_hash<>@body_hash) THROW 50302,'idempotency_conflict',1;
  SET @cached=1;
 END
 ELSE
 BEGIN
  IF NOT EXISTS(SELECT 1 FROM ops.Publication WHERE snapshot_id=@snapshot_id) THROW 50303,'snapshot_not_published',1;
  IF (SELECT COUNT_BIG(*) FROM ops.ChatQuestion WHERE created_at_utc>=CONVERT(DATE,SYSUTCDATETIME()))>=20 THROW 50311,'chat_daily_budget',1;
  SET @job=NEWID();
  INSERT ops.Job(job_id,job_type,parameters,parameters_hash,idempotency_key) VALUES(@job,'chat',@parameters,@body_hash,@key_hash);
  INSERT ops.ChatQuestion(job_id,snapshot_id) VALUES(@job,@snapshot_id);
  INSERT ops.ApiIdempotency(key_hash,body_hash,job_id) VALUES(@key_hash,@body_hash,@job);
 END;
 SELECT j.job_id,j.state AS status,@cached AS reused FROM ops.Job j WHERE j.job_id=@job;
 COMMIT;
 END TRY
 BEGIN CATCH
  IF @@TRANCOUNT>0 ROLLBACK;
  THROW;
 END CATCH;
END;
GO
GRANT EXECUTE ON OBJECT::ops.usp_chat_enqueue TO transit_api_role;
