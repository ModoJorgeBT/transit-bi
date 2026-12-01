/* 02 | Silver: una fila por registro Bronze, incluso si presenta errores.
   Revisión silver-mvp-v2: políticas del usuario, no reglas oficiales TLC.
   Reprocesamiento UPDATE/INSERT; nunca DELETE de Bronze, Silver o Gold.
   Original ZIP conservado en docs/imports/TRANSIT_BI_DataWarehouse/. */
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
WITH EXECUTE AS OWNER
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
        -- No invalidar ni borrar una publicación Gold existente al reprocesar.
        IF OBJECT_ID(N'gold.fact_trip',N'U') IS NOT NULL
        BEGIN
            DECLARE @has_gold BIT=0;
            EXEC sys.sp_executesql
                N'SELECT @found=CASE WHEN EXISTS(SELECT 1 FROM gold.fact_trip WHERE file_id=@id) THEN 1 ELSE 0 END',
                N'@id BIGINT,@found BIT OUTPUT',@id=@file_id,@found=@has_gold OUTPUT;
            IF @has_gold=1 THROW 50004,'Existe Gold para este archivo; se requiere una publicación versionada antes de modificar Silver.',1;
        END;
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
                CASE WHEN r.trip_distance<0 THEN 1 ELSE 0 END AS raw_negative_distance,
                CASE WHEN r.fare_amount<0 OR r.total_amount<0 OR r.tip_amount<0 OR r.extra<0
                    OR r.mta_tax<0 OR r.tolls_amount<0 OR r.improvement_surcharge<0
                    OR r.congestion_surcharge<0 OR r.Airport_fee<0 THEN 1 ELSE 0 END AS raw_negative_amount,
                DATEDIFF_BIG(SECOND,r.tpep_pickup_datetime,r.tpep_dropoff_datetime) AS duration_seconds
            FROM bronze.yellow_trip_raw r WHERE r.file_id=@file_id
        ), classified AS (
            SELECT *, CONCAT(
                CASE WHEN pickup_at IS NULL OR dropoff_at IS NULL THEN 'MISSING_DATETIME;' ELSE '' END,
                CASE WHEN pickup_at<@month OR pickup_at>=DATEADD(MONTH,1,@month) THEN 'OUTSIDE_SOURCE_MONTH;' ELSE '' END,
                CASE WHEN duration_seconds<=0 THEN 'NONPOSITIVE_DURATION;' ELSE '' END,
                CASE WHEN duration_seconds>86400 THEN 'DURATION_GT_24H;' ELSE '' END,
                CASE WHEN distance_miles IS NULL OR distance_miles<0 OR raw_negative_distance=1 THEN 'INVALID_DISTANCE;' ELSE '' END
            ) AS reason FROM typed
        )
        SELECT file_id,source_row,VendorID AS vendor_id,pickup_at,dropoff_at,passenger_count,distance_miles,
            RatecodeID AS rate_code,flag AS store_and_fwd_flag,PULocationID AS pickup_zone_id,
            DOLocationID AS dropoff_zone_id,payment_type,
            fare AS fare_amount,extra,mta_tax,tip AS tip_amount,tolls AS tolls_amount,
            improvement AS improvement_surcharge,total AS total_amount,
            congestion AS congestion_surcharge,airport AS airport_fee,duration_seconds,reason AS dq_reason,
            CONVERT(BIT,CASE WHEN reason='' THEN 1 ELSE 0 END) AS is_eligible,
            CONVERT(BIT,raw_negative_amount) AS has_negative_amount,
            CONVERT(BIT,CASE WHEN total IS NULL THEN 1 ELSE 0 END) AS has_missing_total,
            CONVERT(BIT,CASE WHEN passenger_count IS NULL OR passenger_count<=0 OR passenger_count>6 THEN 1 ELSE 0 END) AS has_passenger_issue,
            CONVERT(BIT,CASE WHEN distance_miles=0 THEN 1 ELSE 0 END) AS has_zero_distance
        INTO #silver_build
        FROM classified;
        IF @@ROWCOUNT<>@expected THROW 50003,'Silver no reconcilia con Bronze.',1;
        CREATE UNIQUE CLUSTERED INDEX IX_silver_build ON #silver_build(file_id,source_row);

        -- Conservar las filas persistentes existentes; actualizar su clasificación.
        UPDATE s SET
            vendor_id=b.vendor_id,pickup_at=b.pickup_at,dropoff_at=b.dropoff_at,
            passenger_count=b.passenger_count,distance_miles=b.distance_miles,
            rate_code=b.rate_code,store_and_fwd_flag=b.store_and_fwd_flag,
            pickup_zone_id=b.pickup_zone_id,dropoff_zone_id=b.dropoff_zone_id,payment_type=b.payment_type,
            fare_amount=b.fare_amount,extra=b.extra,mta_tax=b.mta_tax,tip_amount=b.tip_amount,
            tolls_amount=b.tolls_amount,improvement_surcharge=b.improvement_surcharge,total_amount=b.total_amount,
            congestion_surcharge=b.congestion_surcharge,airport_fee=b.airport_fee,
            duration_seconds=b.duration_seconds,dq_reason=b.dq_reason,is_eligible=b.is_eligible,
            has_negative_amount=b.has_negative_amount,has_missing_total=b.has_missing_total,
            has_passenger_issue=b.has_passenger_issue,has_zero_distance=b.has_zero_distance
        FROM silver.yellow_trip s
        JOIN #silver_build b ON s.file_id=b.file_id AND s.source_row=b.source_row;

        INSERT silver.yellow_trip (
            file_id,source_row,vendor_id,pickup_at,dropoff_at,passenger_count,distance_miles,
            rate_code,store_and_fwd_flag,pickup_zone_id,dropoff_zone_id,payment_type,
            fare_amount,extra,mta_tax,tip_amount,tolls_amount,improvement_surcharge,total_amount,
            congestion_surcharge,airport_fee,duration_seconds,dq_reason,is_eligible,
            has_negative_amount,has_missing_total,has_passenger_issue,has_zero_distance)
        SELECT b.* FROM #silver_build b
        WHERE NOT EXISTS(SELECT 1 FROM silver.yellow_trip s
            WHERE s.file_id=b.file_id AND s.source_row=b.source_row);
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
-- Conteos no excluyentes: una fila puede infringir varias reglas.
CREATE OR ALTER VIEW silver.v_quality_rule_counts AS
WITH counts AS (
    SELECT file_id,
        COUNT_BIG(CASE WHEN CHARINDEX('MISSING_DATETIME;',dq_reason)>0 THEN 1 END) AS dq01,
        COUNT_BIG(CASE WHEN CHARINDEX('OUTSIDE_SOURCE_MONTH;',dq_reason)>0 THEN 1 END) AS dq02,
        COUNT_BIG(CASE WHEN CHARINDEX('NONPOSITIVE_DURATION;',dq_reason)>0 THEN 1 END) AS dq03,
        COUNT_BIG(CASE WHEN CHARINDEX('DURATION_GT_24H;',dq_reason)>0 THEN 1 END) AS dq04,
        COUNT_BIG(CASE WHEN CHARINDEX('INVALID_DISTANCE;',dq_reason)>0 THEN 1 END) AS dq05,
        COUNT_BIG(CASE WHEN has_negative_amount=1 THEN 1 END) AS dq06,
        COUNT_BIG(CASE WHEN has_passenger_issue=1 THEN 1 END) AS dq07,
        COUNT_BIG(CASE WHEN has_missing_total=1 THEN 1 END) AS dq08,
        COUNT_BIG(CASE WHEN has_zero_distance=1 THEN 1 END) AS dq09
    FROM silver.yellow_trip GROUP BY file_id
)
SELECT file_id,v.rule_id,v.records FROM counts
CROSS APPLY(VALUES('DQ-01',dq01),('DQ-02',dq02),('DQ-03',dq03),('DQ-04',dq04),('DQ-05',dq05),
    ('DQ-06',dq06),('DQ-07',dq07),('DQ-08',dq08),('DQ-09',dq09)) v(rule_id,records);
GO
