-- T-017 / DAT-010..015, DW-004, DW-005.
-- @include sql/02_silver.sql
CREATE TABLE silver.QualityIssue (
 run_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.IngestionRun(run_id),
 source_row_number BIGINT NOT NULL CHECK(source_row_number>0),
 rule_id VARCHAR(40) NOT NULL, rule_version VARCHAR(80) NOT NULL,
 field_name VARCHAR(100) NULL, severity VARCHAR(10) NOT NULL CHECK(severity IN ('WARN','REJECT')),
 reason NVARCHAR(1000) NOT NULL, action VARCHAR(80) NOT NULL,
 recorded_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(),
 PRIMARY KEY(run_id,source_row_number,rule_id)
);
