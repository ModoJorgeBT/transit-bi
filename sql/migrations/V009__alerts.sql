-- T-021 / OB-006, OB-007 / DW-012, DW-013, AN-012, AN-013, IA-008, IA-012.
CREATE TABLE ops.AnalysisRun (
 analysis_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(),
 snapshot_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.Publication(snapshot_id),
 rules_version VARCHAR(80) NOT NULL, config_hash CHAR(64) NOT NULL, config_json NVARCHAR(MAX) NOT NULL CHECK(ISJSON(config_json)=1),
 state VARCHAR(20) NOT NULL CHECK(state IN ('running','succeeded','failed')),
 started_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(), finished_at_utc DATETIME2(6) NULL,
 UNIQUE(snapshot_id,config_hash)
);
CREATE TABLE gold.FactAnomalyEvaluation (
 analysis_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.AnalysisRun(analysis_id),
 rule_id VARCHAR(40) NOT NULL, bucket_start_local DATETIME2(0) NOT NULL,
 pickup_zone_key INT NOT NULL REFERENCES gold.dim_zone(zone_key),
 state VARCHAR(20) NOT NULL CHECK(state IN ('normal','anomalous','not_evaluable')),
 support_count BIGINT NOT NULL CHECK(support_count>=0), reference_count INT NOT NULL CHECK(reference_count>=0),
 observed_value DECIMAL(28,10) NULL, reference_value DECIMAL(28,10) NULL, median_value DECIMAL(28,10) NULL,
 mad DECIMAL(28,10) NULL, score DECIMAL(28,10) NULL, absolute_deviation DECIMAL(28,10) NULL, relative_deviation DECIMAL(28,10) NULL,
 threshold DECIMAL(28,10) NULL, direction VARCHAR(10) NULL CHECK(direction IN ('increase','decrease')),
 severity VARCHAR(10) NULL CHECK(severity IN ('medium','high')),
 reference_bucket_dates NVARCHAR(MAX) NOT NULL CHECK(ISJSON(reference_bucket_dates)=1),
 reference_values NVARCHAR(MAX) NOT NULL CHECK(ISJSON(reference_values)=1),
 eligible_population NVARCHAR(MAX) NOT NULL CHECK(ISJSON(eligible_population)=1),
 evidence_json NVARCHAR(MAX) NOT NULL CHECK(ISJSON(evidence_json)=1),
 decision_reason NVARCHAR(1000) NOT NULL, rules_version VARCHAR(80) NOT NULL,
 PRIMARY KEY(analysis_id,rule_id,bucket_start_local,pickup_zone_key)
);
CREATE TABLE ops.Alert (
 alert_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(), analysis_id UNIQUEIDENTIFIER NOT NULL,
 rule_id VARCHAR(40) NOT NULL, bucket_start_local DATETIME2(0) NOT NULL, pickup_zone_key INT NOT NULL,
 severity VARCHAR(10) NOT NULL CHECK(severity IN ('medium','high')),
 created_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(),
 UNIQUE(analysis_id,rule_id,bucket_start_local,pickup_zone_key),
 FOREIGN KEY(analysis_id,rule_id,bucket_start_local,pickup_zone_key)
 REFERENCES gold.FactAnomalyEvaluation(analysis_id,rule_id,bucket_start_local,pickup_zone_key)
);
CREATE TABLE ops.AlertExplanation (
 explanation_id UNIQUEIDENTIFIER NOT NULL PRIMARY KEY DEFAULT NEWID(),
 alert_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.Alert(alert_id),
 provider VARCHAR(80) NOT NULL, model VARCHAR(150) NOT NULL,
 prompt_version VARCHAR(80) NOT NULL, prompt_hash CHAR(64) NOT NULL, package_hash CHAR(64) NOT NULL,
 state VARCHAR(30) NOT NULL CHECK(state IN ('pending','pending_budget','succeeded','failed','skipped_disabled')),
 created_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(), latency_ms BIGINT NULL CHECK(latency_ms>=0),
 input_tokens INT NULL CHECK(input_tokens>=0), output_tokens INT NULL CHECK(output_tokens>=0),
 explanation_json NVARCHAR(MAX) NULL CHECK(explanation_json IS NULL OR ISJSON(explanation_json)=1),
 error_code VARCHAR(80) NULL
);
CREATE UNIQUE INDEX UQ_Explanation_valid ON ops.AlertExplanation(alert_id,prompt_hash,model,package_hash) WHERE state='succeeded';
