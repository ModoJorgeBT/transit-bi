/* 02 | Silver: una fila por registro Bronze, incluso si presenta errores.
   Las reglas son políticas propuestas del MVP, no definiciones oficiales TLC. */
USE TransitBI;
GO
IF OBJECT_ID(N'silver.yellow_trip',N'U') IS NULL
CREATE TABLE silver.yellow_trip (
    file_id BIGINT NOT NULL,
    source_row BIGINT NOT NULL,
    vendor_id INT NULL,
    pickup_at DATETIME2(6) NULL,
    dropoff_at DATETIME2(6) NULL,
    passenger_count BIGINT NULL,
    distance_miles DECIMAL(19,4) NULL,
    rate_code BIGINT NULL,
    store_and_fwd_flag NVARCHAR(20) NULL,
    pickup_zone_id INT NULL,
    dropoff_zone_id INT NULL,
    payment_type BIGINT NULL,
    fare_amount DECIMAL(19,4) NULL,
    extra DECIMAL(19,4) NULL,
    mta_tax DECIMAL(19,4) NULL,
    tip_amount DECIMAL(19,4) NULL,
    tolls_amount DECIMAL(19,4) NULL,
    improvement_surcharge DECIMAL(19,4) NULL,
    total_amount DECIMAL(19,4) NULL,
    congestion_surcharge DECIMAL(19,4) NULL,
    airport_fee DECIMAL(19,4) NULL,
    duration_seconds BIGINT NULL,
    dq_reason VARCHAR(250) NOT NULL, -- todas las causas críticas separadas por ;
    is_eligible BIT NOT NULL,
    has_negative_amount BIT NOT NULL,
    has_missing_total BIT NOT NULL,
    has_passenger_issue BIT NOT NULL,
    has_zero_distance BIT NOT NULL,
    CONSTRAINT PK_silver_trip PRIMARY KEY CLUSTERED(file_id,source_row),
    CONSTRAINT FK_silver_raw FOREIGN KEY(file_id,source_row)
        REFERENCES bronze.yellow_trip_raw(file_id,source_row)
);
GO
CREATE OR ALTER PROCEDURE silver.usp_build @file_id BIGINT
AS
BEGIN
    SET NOCOUNT ON; SET XACT_ABORT ON;
    BEGIN TRY
        BEGIN TRANSACTION;
        -- Bloqueo compartido por los procesos Silver y Gold: evita solapamientos.
        DECLARE @lock INT;
        EXEC @lock = sys.sp_getapplock @Resource=N'TransitBI_transform',
            @LockMode='Exclusive', @LockOwner='Transaction', @LockTimeout=60000;
        IF @lock<0 THROW 50001,'No se obtuvo bloqueo ETL.',1;
        DECLARE @month DATE, @expected BIGINT;
        SELECT @month=source_month,@expected=expected_rows
        FROM audit.ingestion_file WHERE file_id=@file_id AND loaded_rows=expected_rows;
        IF @month IS NULL THROW 50002,'Archivo no disponible o incompleto.',1;
        -- Reprocesar Silver invalida el Gold de ese archivo, si ya existe.
        IF OBJECT_ID(N'gold.fact_trip',N'U') IS NOT NULL
            EXEC sys.sp_executesql N'DELETE FROM gold.fact_trip WHERE file_id=@id',N'@id BIGINT',@id=@file_id;
        DELETE FROM silver.yellow_trip WHERE file_id=@file_id;
        ;WITH typed AS (
            SELECT r.file_id,r.source_row,r.VendorID,r.tpep_pickup_datetime AS pickup_at,
                r.tpep_dropoff_datetime AS dropoff_at,r.passenger_count,
                TRY_CONVERT(DECIMAL(19,4),r.trip_distance) AS distance_miles,
                r.RatecodeID,UPPER(LTRIM(RTRIM(r.store_and_fwd_flag))) AS flag,
                r.PULocationID,r.DOLocationID,r.payment_type,
                TRY_CONVERT(DECIMAL(19,4),r.fare_amount) AS fare,
                TRY_CONVERT(DECIMAL(19,4),r.extra) AS extra,
                TRY_CONVERT(DECIMAL(19,4),r.mta_tax) AS mta_tax,
                TRY_CONVERT(DECIMAL(19,4),r.tip_amount) AS tip,
                TRY_CONVERT(DECIMAL(19,4),r.tolls_amount) AS tolls,
                TRY_CONVERT(DECIMAL(19,4),r.improvement_surcharge) AS improvement,
                TRY_CONVERT(DECIMAL(19,4),r.total_amount) AS total,
                TRY_CONVERT(DECIMAL(19,4),r.congestion_surcharge) AS congestion,
                TRY_CONVERT(DECIMAL(19,4),r.Airport_fee) AS airport,
                DATEDIFF_BIG(SECOND,r.tpep_pickup_datetime,r.tpep_dropoff_datetime) AS duration_seconds
            FROM bronze.yellow_trip_raw r WHERE r.file_id=@file_id
        ), classified AS (
            SELECT *, CONCAT(
                CASE WHEN pickup_at IS NULL OR dropoff_at IS NULL THEN 'MISSING_DATETIME;' ELSE '' END,
                CASE WHEN pickup_at<@month OR pickup_at>=DATEADD(MONTH,1,@month) THEN 'OUTSIDE_SOURCE_MONTH;' ELSE '' END,
                CASE WHEN duration_seconds<=0 THEN 'NONPOSITIVE_DURATION;' ELSE '' END,
                CASE WHEN duration_seconds>86400 THEN 'DURATION_GT_24H;' ELSE '' END,
                CASE WHEN distance_miles IS NULL OR distance_miles<0 THEN 'INVALID_DISTANCE;' ELSE '' END
            ) AS reason FROM typed
        )
        INSERT silver.yellow_trip (
            file_id,source_row,vendor_id,pickup_at,dropoff_at,passenger_count,distance_miles,
            rate_code,store_and_fwd_flag,pickup_zone_id,dropoff_zone_id,payment_type,
            fare_amount,extra,mta_tax,tip_amount,tolls_amount,improvement_surcharge,total_amount,
            congestion_surcharge,airport_fee,duration_seconds,dq_reason,is_eligible,
            has_negative_amount,has_missing_total,has_passenger_issue,has_zero_distance)
        SELECT file_id,source_row,VendorID,pickup_at,dropoff_at,passenger_count,distance_miles,
            RatecodeID,flag,PULocationID,DOLocationID,payment_type,
            fare,extra,mta_tax,tip,tolls,improvement,total,congestion,airport,duration_seconds,reason,
            CASE WHEN reason='' THEN 1 ELSE 0 END,
            CASE WHEN fare<0 OR total<0 OR tip<0 OR extra<0 OR mta_tax<0 OR tolls<0
                OR improvement<0 OR congestion<0 OR airport<0 THEN 1 ELSE 0 END,
            CASE WHEN total IS NULL THEN 1 ELSE 0 END,
            CASE WHEN passenger_count IS NULL OR passenger_count<=0 OR passenger_count>6 THEN 1 ELSE 0 END,
            CASE WHEN distance_miles=0 THEN 1 ELSE 0 END
        FROM classified;
        DECLARE @actual BIGINT, @eligible BIGINT;
        SELECT @actual=COUNT_BIG(*),@eligible=COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END)
        FROM silver.yellow_trip WHERE file_id=@file_id;
        IF @actual<>@expected THROW 50003,'Silver no reconcilia con Bronze.',1;
        INSERT audit.etl_run(file_id,layer,processed_rows,eligible_rows)
            VALUES(@file_id,'silver',@actual,@eligible);
        COMMIT;
    END TRY
    BEGIN CATCH
        IF @@TRANCOUNT>0 ROLLBACK;
        THROW;
    END CATCH;
END;
GO
CREATE OR ALTER VIEW silver.v_trip_rejected AS
SELECT * FROM silver.yellow_trip WHERE is_eligible=0;
GO
-- Perfil de errores; una fila puede tener varias razones.
CREATE OR ALTER VIEW silver.v_quality_summary AS
SELECT file_id,dq_reason,COUNT_BIG(*) AS records
FROM silver.yellow_trip GROUP BY file_id,dq_reason;
GO
