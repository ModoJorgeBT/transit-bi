/* 03 | Gold: esquema estrella. Grano: un registro elegible de TLC.
   Dimensiones con claves naturales estables; -1 = no informado/inválido. */
USE TransitBI;
GO
IF OBJECT_ID(N'gold.dim_date',N'U') IS NULL
CREATE TABLE gold.dim_date (
 date_key INT PRIMARY KEY, calendar_date DATE NOT NULL UNIQUE,
 calendar_year SMALLINT NOT NULL, calendar_month TINYINT NOT NULL,
 day_of_month TINYINT NOT NULL, iso_weekday TINYINT NOT NULL, is_weekend BIT NOT NULL
);
IF OBJECT_ID(N'gold.dim_time',N'U') IS NULL
CREATE TABLE gold.dim_time (
 time_key TINYINT PRIMARY KEY, hour_label CHAR(5) NOT NULL, day_part VARCHAR(20) NOT NULL
);
IF OBJECT_ID(N'gold.dim_zone',N'U') IS NULL
CREATE TABLE gold.dim_zone (
 zone_key INT PRIMARY KEY, borough NVARCHAR(100) NOT NULL,
 zone_name NVARCHAR(200) NOT NULL, service_zone NVARCHAR(100) NOT NULL
);
IF OBJECT_ID(N'gold.dim_vendor',N'U') IS NULL
CREATE TABLE gold.dim_vendor (vendor_key INT PRIMARY KEY, vendor_name NVARCHAR(100) NOT NULL);
IF OBJECT_ID(N'gold.dim_payment',N'U') IS NULL
CREATE TABLE gold.dim_payment (payment_key BIGINT PRIMARY KEY, payment_name NVARCHAR(100) NOT NULL);
IF OBJECT_ID(N'gold.dim_rate',N'U') IS NULL
CREATE TABLE gold.dim_rate (rate_key BIGINT PRIMARY KEY, rate_name NVARCHAR(100) NOT NULL);
GO
IF OBJECT_ID(N'gold.fact_trip',N'U') IS NULL
CREATE TABLE gold.fact_trip (
 file_id BIGINT NOT NULL, source_row BIGINT NOT NULL,
 pickup_date_key INT NOT NULL REFERENCES gold.dim_date(date_key),
 pickup_time_key TINYINT NOT NULL REFERENCES gold.dim_time(time_key),
 dropoff_date_key INT NOT NULL REFERENCES gold.dim_date(date_key),
 dropoff_time_key TINYINT NOT NULL REFERENCES gold.dim_time(time_key),
 pickup_zone_key INT NOT NULL REFERENCES gold.dim_zone(zone_key),
 dropoff_zone_key INT NOT NULL REFERENCES gold.dim_zone(zone_key),
 vendor_key INT NOT NULL REFERENCES gold.dim_vendor(vendor_key),
 payment_key BIGINT NOT NULL REFERENCES gold.dim_payment(payment_key),
 rate_key BIGINT NOT NULL REFERENCES gold.dim_rate(rate_key),
 pickup_at DATETIME2(6) NOT NULL, dropoff_at DATETIME2(6) NOT NULL,
 passenger_count BIGINT NULL, distance_miles DECIMAL(19,4) NOT NULL,
 duration_seconds BIGINT NOT NULL, store_and_fwd_flag NVARCHAR(20) NULL,
 fare_amount DECIMAL(19,4) NULL, extra DECIMAL(19,4) NULL, mta_tax DECIMAL(19,4) NULL,
 tip_amount DECIMAL(19,4) NULL, tolls_amount DECIMAL(19,4) NULL,
 improvement_surcharge DECIMAL(19,4) NULL, total_amount DECIMAL(19,4) NULL,
 congestion_surcharge DECIMAL(19,4) NULL, airport_fee DECIMAL(19,4) NULL,
 has_negative_amount BIT NOT NULL, has_missing_total BIT NOT NULL,
 has_passenger_issue BIT NOT NULL, has_zero_distance BIT NOT NULL,
 CONSTRAINT PK_gold_trip PRIMARY KEY CLUSTERED(file_id,source_row),
 CONSTRAINT FK_gold_raw FOREIGN KEY(file_id,source_row) REFERENCES bronze.yellow_trip_raw(file_id,source_row)
);
GO
-- Índice para consultas de demanda por fecha/hora/zona. Ajustar con planes reales.
IF NOT EXISTS(SELECT 1 FROM sys.indexes WHERE object_id=OBJECT_ID(N'gold.fact_trip') AND name=N'IX_fact_demand')
CREATE INDEX IX_fact_demand ON gold.fact_trip(pickup_date_key,pickup_time_key,pickup_zone_key)
 INCLUDE(total_amount,duration_seconds,distance_miles);
GO
CREATE OR ALTER PROCEDURE gold.usp_build @file_id BIGINT
AS
BEGIN
 SET NOCOUNT ON; SET XACT_ABORT ON;
 BEGIN TRY
  BEGIN TRANSACTION;
  DECLARE @lock INT;
  EXEC @lock=sys.sp_getapplock @Resource=N'TransitBI_transform', @LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=60000;
  IF @lock<0 THROW 50011,'No se obtuvo bloqueo ETL.',1;
  DECLARE @expected BIGINT,@actual_silver BIGINT,@eligible BIGINT;
  SELECT @expected=expected_rows FROM audit.ingestion_file WHERE file_id=@file_id AND expected_rows=loaded_rows;
  SELECT @actual_silver=COUNT_BIG(*),@eligible=COUNT_BIG(CASE WHEN is_eligible=1 THEN 1 END) FROM silver.yellow_trip WHERE file_id=@file_id;
  IF @expected IS NULL OR @expected<>@actual_silver THROW 50012,'Primero ejecutar Silver.',1;
  IF NOT EXISTS(SELECT 1 FROM bronze.taxi_zone_raw) THROW 50013,'Primero cargar el catálogo de zonas.',1;
  -- 24 franjas horarias, sin dependencia del idioma de sesión.
  ;WITH h AS (SELECT 0 AS n UNION ALL SELECT n+1 FROM h WHERE n<23)
  INSERT gold.dim_time(time_key,hour_label,day_part)
  SELECT n,RIGHT('0'+CONVERT(VARCHAR(2),n),2)+':00',
   CASE WHEN n<6 THEN 'Madrugada' WHEN n<12 THEN 'Manana' WHEN n<18 THEN 'Tarde' ELSE 'Noche' END
  FROM h WHERE NOT EXISTS(SELECT 1 FROM gold.dim_time d WHERE d.time_key=h.n);
  -- Calendario continuo para todos los meses cargados, incluyendo fechas de destino.
  DECLARE @first DATE,@last DATE;
  SELECT @first=MIN(source_month),@last=EOMONTH(MAX(source_month)) FROM audit.ingestion_file;
  DECLARE @last_dropoff DATE;
  SELECT @last_dropoff=MAX(CONVERT(DATE,dropoff_at)) FROM silver.yellow_trip WHERE is_eligible=1;
  IF @last_dropoff>@last SET @last=@last_dropoff;
  ;WITH dates AS (SELECT @first AS d UNION ALL SELECT DATEADD(DAY,1,d) FROM dates WHERE d<@last)
  INSERT gold.dim_date(date_key,calendar_date,calendar_year,calendar_month,day_of_month,iso_weekday,is_weekend)
  SELECT CONVERT(INT,CONVERT(CHAR(8),d,112)),d,YEAR(d),MONTH(d),DAY(d),
   ((DATEDIFF(DAY,CONVERT(DATE,'19000101'),d)%7+7)%7)+1,
   CASE WHEN ((DATEDIFF(DAY,CONVERT(DATE,'19000101'),d)%7+7)%7)>=5 THEN 1 ELSE 0 END
  FROM dates WHERE NOT EXISTS(SELECT 1 FROM gold.dim_date x WHERE x.calendar_date=dates.d)
  OPTION(MAXRECURSION 0);
  -- Actualizar nombres geográficos sin cambiar las claves referenciadas por hechos.
  IF NOT EXISTS(SELECT 1 FROM gold.dim_zone WHERE zone_key=-1)
   INSERT gold.dim_zone VALUES(-1,N'Desconocido',N'Desconocido',N'Desconocido');
  UPDATE d SET borough=COALESCE(z.Borough,N'Desconocido'),zone_name=COALESCE(z.Zone,N'Desconocido'),service_zone=COALESCE(z.service_zone,N'Desconocido')
   FROM gold.dim_zone d JOIN bronze.taxi_zone_raw z ON d.zone_key=z.LocationID;
  INSERT gold.dim_zone
   SELECT LocationID,COALESCE(Borough,N'Desconocido'),COALESCE(Zone,N'Desconocido'),COALESCE(service_zone,N'Desconocido')
   FROM bronze.taxi_zone_raw z WHERE NOT EXISTS(SELECT 1 FROM gold.dim_zone d WHERE d.zone_key=z.LocationID);
  -- Catálogos con códigos conocidos. Códigos nuevos se conservan con etiqueta explícita.
  INSERT gold.dim_vendor SELECT v.k,v.n FROM (VALUES(-1,N'Desconocido'),(1,N'Creative Mobile Technologies'),(2,N'VeriFone')) v(k,n)
   WHERE NOT EXISTS(SELECT 1 FROM gold.dim_vendor d WHERE d.vendor_key=v.k);
  INSERT gold.dim_payment SELECT v.k,v.n FROM (VALUES(-1,N'Desconocido'),(1,N'Tarjeta'),(2,N'Efectivo'),(3,N'Sin cargo'),(4,N'Disputa'),(5,N'Desconocido TLC'),(6,N'Viaje anulado')) v(k,n)
   WHERE NOT EXISTS(SELECT 1 FROM gold.dim_payment d WHERE d.payment_key=v.k);
  INSERT gold.dim_rate SELECT v.k,v.n FROM (VALUES(-1,N'Desconocido'),(1,N'Estandar'),(2,N'JFK'),(3,N'Newark'),(4,N'Nassau o Westchester'),(5,N'Negociada'),(6,N'Viaje grupal'),(99,N'Desconocido TLC')) v(k,n)
   WHERE NOT EXISTS(SELECT 1 FROM gold.dim_rate d WHERE d.rate_key=v.k);
  INSERT gold.dim_vendor SELECT DISTINCT s.vendor_id,CONCAT(N'Codigo ',s.vendor_id) FROM silver.yellow_trip s
   WHERE s.file_id=@file_id AND s.vendor_id IS NOT NULL AND NOT EXISTS(SELECT 1 FROM gold.dim_vendor d WHERE d.vendor_key=s.vendor_id);
  INSERT gold.dim_payment SELECT DISTINCT s.payment_type,CONCAT(N'Codigo ',s.payment_type) FROM silver.yellow_trip s
   WHERE s.file_id=@file_id AND s.payment_type IS NOT NULL AND NOT EXISTS(SELECT 1 FROM gold.dim_payment d WHERE d.payment_key=s.payment_type);
  INSERT gold.dim_rate SELECT DISTINCT s.rate_code,CONCAT(N'Codigo ',s.rate_code) FROM silver.yellow_trip s
   WHERE s.file_id=@file_id AND s.rate_code IS NOT NULL AND NOT EXISTS(SELECT 1 FROM gold.dim_rate d WHERE d.rate_key=s.rate_code);
  -- Reemplazo transaccional por archivo: ejecutar dos veces no duplica hechos.
  DELETE gold.fact_trip WHERE file_id=@file_id;
  INSERT gold.fact_trip (
    file_id,source_row,pickup_date_key,pickup_time_key,dropoff_date_key,dropoff_time_key,
    pickup_zone_key,dropoff_zone_key,vendor_key,payment_key,rate_key,pickup_at,dropoff_at,
    passenger_count,distance_miles,duration_seconds,store_and_fwd_flag,fare_amount,extra,mta_tax,
    tip_amount,tolls_amount,improvement_surcharge,total_amount,congestion_surcharge,airport_fee,
    has_negative_amount,has_missing_total,has_passenger_issue,has_zero_distance)
  SELECT s.file_id,s.source_row,CONVERT(INT,CONVERT(CHAR(8),s.pickup_at,112)),DATEPART(HOUR,s.pickup_at),
    CONVERT(INT,CONVERT(CHAR(8),s.dropoff_at,112)),DATEPART(HOUR,s.dropoff_at),
    COALESCE(p.zone_key,-1),COALESCE(q.zone_key,-1),COALESCE(s.vendor_id,-1),COALESCE(s.payment_type,-1),COALESCE(s.rate_code,-1),
    s.pickup_at,s.dropoff_at,s.passenger_count,s.distance_miles,s.duration_seconds,s.store_and_fwd_flag,
    s.fare_amount,s.extra,s.mta_tax,s.tip_amount,s.tolls_amount,s.improvement_surcharge,s.total_amount,s.congestion_surcharge,s.airport_fee,
    s.has_negative_amount,s.has_missing_total,s.has_passenger_issue,s.has_zero_distance
  FROM silver.yellow_trip s
  LEFT JOIN gold.dim_zone p ON p.zone_key=s.pickup_zone_id
  LEFT JOIN gold.dim_zone q ON q.zone_key=s.dropoff_zone_id
  WHERE s.file_id=@file_id AND s.is_eligible=1;
  DECLARE @actual BIGINT;
  SELECT @actual=COUNT_BIG(*) FROM gold.fact_trip WHERE file_id=@file_id;
  IF @actual<>@eligible THROW 50014,'Gold no reconcilia con Silver elegible.',1;
  INSERT audit.etl_run(file_id,layer,processed_rows,eligible_rows) VALUES(@file_id,'gold',@actual,@eligible);
  COMMIT;
 END TRY
 BEGIN CATCH
  IF @@TRANCOUNT>0 ROLLBACK;
  THROW;
 END CATCH;
END;
GO
