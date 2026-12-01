-- T-016 / DAT-004, DW-002, DW-003. Includes resolve to original canonical source.
-- @include sql/01_bronze.sql
CREATE TABLE bronze.YellowTripRaw (
 source_file_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.SourceFile(source_file_id),
 source_row_number BIGINT NOT NULL CHECK(source_row_number>0),
 VendorID INT NULL, tpep_pickup_datetime DATETIME2(6) NULL, tpep_dropoff_datetime DATETIME2(6) NULL,
 passenger_count BIGINT NULL, trip_distance FLOAT NULL, RatecodeID BIGINT NULL,
 store_and_fwd_flag NVARCHAR(20) NULL, PULocationID INT NULL, DOLocationID INT NULL, payment_type BIGINT NULL,
 fare_amount FLOAT NULL, extra FLOAT NULL, mta_tax FLOAT NULL, tip_amount FLOAT NULL, tolls_amount FLOAT NULL,
 improvement_surcharge FLOAT NULL, total_amount FLOAT NULL, congestion_surcharge FLOAT NULL, Airport_fee FLOAT NULL,
 record_hash BINARY(32) NOT NULL, loaded_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(),
 PRIMARY KEY(source_file_id,source_row_number)
);
CREATE TABLE bronze.ZoneRaw (
 catalog_version VARCHAR(100) NOT NULL,
 source_file_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.SourceFile(source_file_id),
 LocationID INT NOT NULL CHECK(LocationID>0), Borough NVARCHAR(100) NOT NULL,
 Zone NVARCHAR(200) NOT NULL, service_zone NVARCHAR(100) NOT NULL,
 loaded_at_utc DATETIME2(6) NOT NULL DEFAULT SYSUTCDATETIME(),
 PRIMARY KEY(catalog_version,LocationID)
);
