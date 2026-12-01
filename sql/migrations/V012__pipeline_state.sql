-- T-028..T-045 / OB-001/002/003/004: additive execution metadata.
CREATE TABLE ops.SourceLegacyMap (
 source_file_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY REFERENCES ops.SourceFile(source_file_id),
 file_id BIGINT NOT NULL UNIQUE REFERENCES audit.ingestion_file(file_id)
);
CREATE TABLE ops.LoadCheckpoint (
 source_file_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY REFERENCES ops.SourceFile(source_file_id),
 last_source_row BIGINT NOT NULL DEFAULT 0 CHECK(last_source_row>=0),
 updated_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME()
);
CREATE TABLE bronze.SourceException (
 source_file_id UNIQUEIDENTIFIER NOT NULL, source_row_number BIGINT NOT NULL,
 original_json NVARCHAR(MAX) NOT NULL CHECK(ISJSON(original_json)=1),
 PRIMARY KEY(source_file_id,source_row_number),
 FOREIGN KEY(source_file_id,source_row_number) REFERENCES bronze.YellowTripRaw(source_file_id,source_row_number)
);
CREATE TABLE ops.QualityDiagnostic (
 run_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY REFERENCES ops.IngestionRun(run_id),
 error_code VARCHAR(80) NULL, diagnostic_json NVARCHAR(MAX) NOT NULL CHECK(ISJSON(diagnostic_json)=1),
 recorded_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME()
);
ALTER TABLE silver.yellow_trip ADD has_quality_issue BIT NOT NULL CONSTRAINT DF_silver_issue DEFAULT 0,
 is_amount_eligible BIT NOT NULL CONSTRAINT DF_silver_amount DEFAULT 0,
 is_distance_eligible BIT NOT NULL CONSTRAINT DF_silver_distance DEFAULT 0,
 is_duration_eligible BIT NOT NULL CONSTRAINT DF_silver_duration DEFAULT 0,
 is_amount_distance_eligible BIT NOT NULL CONSTRAINT DF_silver_amount_distance DEFAULT 0,
 is_tip_eligible BIT NOT NULL CONSTRAINT DF_silver_tip DEFAULT 0;
ALTER TABLE gold.FactQualityRow ADD dropoff_zone_key INT NOT NULL CONSTRAINT DF_quality_dropoff DEFAULT -1 REFERENCES gold.dim_zone(zone_key);
CREATE INDEX IX_bronze_content_hash ON bronze.YellowTripRaw(source_file_id,record_hash) INCLUDE(source_row_number);
GRANT SELECT,INSERT,UPDATE ON OBJECT::ops.SourceLegacyMap TO transit_worker_role;
GRANT SELECT,INSERT,UPDATE ON OBJECT::ops.LoadCheckpoint TO transit_worker_role;
GRANT SELECT,INSERT,UPDATE ON OBJECT::ops.QualityDiagnostic TO transit_worker_role;
GRANT SELECT ON SCHEMA::flyway_history TO transit_worker_role;
GRANT SELECT ON SCHEMA::flyway_history TO transit_api_role;
GRANT SELECT,INSERT,UPDATE ON OBJECT::audit.ingestion_file TO transit_worker_role;
GRANT SELECT,INSERT ON OBJECT::audit.etl_run TO transit_worker_role;
