-- T-015 / OB-001, OB-008 / DAT-002, DAT-016, DAT-017, DAT-020, DW-001, DW-018.
CREATE TABLE ops.SourceFile (
 source_file_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY,
 source_type VARCHAR(20) NOT NULL CHECK(source_type IN ('yellow_trips','taxi_zones')),
 service VARCHAR(20) NOT NULL, period DATE NOT NULL CHECK(DAY(period)=1),
 source_version INT NOT NULL DEFAULT 1 CHECK(source_version>0),
 file_name NVARCHAR(255) NOT NULL, source_mode VARCHAR(10) NOT NULL CHECK(source_mode IN ('local','official')),
 provenance VARCHAR(30) NOT NULL CHECK(provenance IN ('local_unverified','official_download')),
 source_url NVARCHAR(1000) NULL, bytes BIGINT NOT NULL CHECK(bytes>0),
 sha256 CHAR(64) NOT NULL UNIQUE CHECK(sha256 NOT LIKE '%[^0-9a-f]%' COLLATE Latin1_General_100_BIN2),
 acquired_at_utc DATETIME2(6) NOT NULL, physical_schema NVARCHAR(MAX) NOT NULL CHECK(ISJSON(physical_schema)=1),
 expected_rows BIGINT NOT NULL CHECK(expected_rows>0), contract_version VARCHAR(80) NOT NULL,
 UNIQUE(source_type,service,period,source_version),
 CHECK((source_mode='local' AND provenance='local_unverified' AND source_url IS NULL)
    OR (source_mode='official' AND provenance='official_download' AND source_url LIKE 'https://%'))
);
CREATE TABLE ops.Job (
 job_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(),
 job_type VARCHAR(30) NOT NULL CHECK(job_type IN ('ingestion','analysis','explanation')),
 state VARCHAR(20) NOT NULL DEFAULT 'queued' CHECK(state IN ('queued','running','retry_wait','succeeded','failed')),
 parameters NVARCHAR(MAX) NOT NULL CHECK(ISJSON(parameters)=1), parameters_hash CHAR(64) NOT NULL,
 idempotency_key VARCHAR(200) NOT NULL UNIQUE,
 attempts INT NOT NULL DEFAULT 0 CHECK(attempts BETWEEN 0 AND 3),
 lease_owner UNIQUEIDENTIFIER NULL, lease_expires_at_utc DATETIME2(6) NULL,
 heartbeat_at_utc DATETIME2(6) NULL, available_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(),
 created_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(), started_at_utc DATETIME2(6) NULL,
 finished_at_utc DATETIME2(6) NULL, error_code VARCHAR(80) NULL, error_detail NVARCHAR(1000) NULL,
 CHECK((state='running' AND lease_owner IS NOT NULL AND lease_expires_at_utc IS NOT NULL)
       OR (state<>'running' AND lease_owner IS NULL AND lease_expires_at_utc IS NULL))
);
CREATE INDEX IX_Job_claim ON ops.Job(state,available_at_utc,created_at_utc) INCLUDE(attempts,lease_expires_at_utc);
CREATE TABLE ops.IngestionRun (
 run_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(),
 source_file_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.SourceFile(source_file_id),
 job_id UNIQUEIDENTIFIER NULL REFERENCES ops.Job(job_id),
 transformation_version VARCHAR(80) NOT NULL, quality_version VARCHAR(80) NOT NULL, code_commit VARCHAR(64) NOT NULL,
 state VARCHAR(20) NOT NULL CHECK(state IN ('running','succeeded','failed')),
 received_rows BIGINT NOT NULL DEFAULT 0 CHECK(received_rows>=0), silver_rows BIGINT NOT NULL DEFAULT 0 CHECK(silver_rows>=0),
 accepted_rows BIGINT NOT NULL DEFAULT 0 CHECK(accepted_rows>=0), rejected_rows BIGINT NOT NULL DEFAULT 0 CHECK(rejected_rows>=0),
 observed_rows BIGINT NOT NULL DEFAULT 0 CHECK(observed_rows>=0), gold_trip_rows BIGINT NOT NULL DEFAULT 0 CHECK(gold_trip_rows>=0),
 started_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(), finished_at_utc DATETIME2(6) NULL,
 CHECK(state<>'succeeded' OR (received_rows=accepted_rows+rejected_rows AND silver_rows=received_rows
       AND gold_trip_rows=accepted_rows AND observed_rows<=received_rows AND finished_at_utc IS NOT NULL))
);
CREATE UNIQUE INDEX UQ_Run_completed ON ops.IngestionRun(source_file_id,transformation_version,quality_version) WHERE state='succeeded';
CREATE TABLE ops.Publication (
 snapshot_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(),
 run_id UNIQUEIDENTIFIER NOT NULL UNIQUE REFERENCES ops.IngestionRun(run_id),
 service VARCHAR(20) NOT NULL, period DATE NOT NULL CHECK(DAY(period)=1),
 catalog_version VARCHAR(100) NOT NULL, is_active BIT NOT NULL DEFAULT 0,
 published_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE UNIQUE INDEX UQ_Publication_active ON ops.Publication(service,period) WHERE is_active=1;
