-- T-020 / DW-010, DW-011, DW-014, DW-018.
-- @snapshot_fact
CREATE TABLE gold.FactQualityRow (
 snapshot_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.Publication(snapshot_id),
 file_id BIGINT NOT NULL, source_row BIGINT NOT NULL,
 pickup_date_key INT NULL REFERENCES gold.dim_date(date_key),
 pickup_time_key TINYINT NULL REFERENCES gold.dim_time(time_key),
 pickup_zone_key INT NOT NULL DEFAULT -1 REFERENCES gold.dim_zone(zone_key),
 is_eligible BIT NOT NULL, has_quality_issue BIT NOT NULL,
 PRIMARY KEY(snapshot_id,file_id,source_row),
 FOREIGN KEY(file_id,source_row) REFERENCES bronze.yellow_trip_raw(file_id,source_row)
);
CREATE INDEX IX_quality_snapshot_date_zone ON gold.FactQualityRow(snapshot_id,pickup_date_key,pickup_zone_key);
