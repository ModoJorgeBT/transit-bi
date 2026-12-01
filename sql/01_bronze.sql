/* 01 | Bronze: conservar los 19 campos originales y registrar procedencia.
   Ejecutar en TransitBI. No se corrigen valores en esta capa. */
USE TransitBI;
GO
IF OBJECT_ID(N'audit.ingestion_file', N'U') IS NULL
CREATE TABLE audit.ingestion_file (
    file_id BIGINT IDENTITY(1,1) PRIMARY KEY,
    file_name NVARCHAR(260) NOT NULL,
    sha256 CHAR(64) NOT NULL UNIQUE, -- Identidad del contenido, no del nombre.
    source_month DATE NOT NULL CHECK (DAY(source_month)=1),
    expected_rows BIGINT NOT NULL,
    loaded_rows BIGINT NOT NULL DEFAULT 0,
    loaded_at_utc DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME(),
    -- Un archivo por mes en este MVP; las revisiones requieren procedimiento controlado.
    CONSTRAINT UQ_ingestion_month UNIQUE(source_month)
);
GO
IF OBJECT_ID(N'bronze.yellow_trip_raw',N'U') IS NULL
CREATE TABLE bronze.yellow_trip_raw (
    file_id BIGINT NOT NULL REFERENCES audit.ingestion_file(file_id),
    source_row BIGINT NOT NULL, -- posición 1-based; no es un ID de viaje de TLC.
    VendorID INT NULL,
    tpep_pickup_datetime DATETIME2(6) NULL,
    tpep_dropoff_datetime DATETIME2(6) NULL,
    passenger_count BIGINT NULL,
    trip_distance FLOAT NULL,
    RatecodeID BIGINT NULL,
    store_and_fwd_flag NVARCHAR(20) NULL,
    PULocationID INT NULL,
    DOLocationID INT NULL,
    payment_type BIGINT NULL,
    fare_amount FLOAT NULL,
    extra FLOAT NULL,
    mta_tax FLOAT NULL,
    tip_amount FLOAT NULL,
    tolls_amount FLOAT NULL,
    improvement_surcharge FLOAT NULL,
    total_amount FLOAT NULL,
    congestion_surcharge FLOAT NULL,
    Airport_fee FLOAT NULL,
    CONSTRAINT PK_bronze_trip PRIMARY KEY CLUSTERED(file_id,source_row)
);
GO
-- Catálogo auxiliar, procedente del CSV oficial, no del Parquet.
IF OBJECT_ID(N'bronze.taxi_zone_raw',N'U') IS NULL
CREATE TABLE bronze.taxi_zone_raw (
    LocationID INT PRIMARY KEY CHECK(LocationID>0),
    Borough NVARCHAR(100) NULL,
    Zone NVARCHAR(200) NULL,
    service_zone NVARCHAR(100) NULL
);
GO
-- Registro de ejecuciones exitosas por capa (los errores se muestran en el CLI).
IF OBJECT_ID(N'audit.etl_run',N'U') IS NULL
CREATE TABLE audit.etl_run (
    run_id BIGINT IDENTITY PRIMARY KEY,
    file_id BIGINT NOT NULL REFERENCES audit.ingestion_file(file_id),
    layer VARCHAR(10) NOT NULL,
    processed_rows BIGINT NOT NULL,
    eligible_rows BIGINT NULL,
    finished_at_utc DATETIME2(3) NOT NULL DEFAULT SYSUTCDATETIME()
);
GO
