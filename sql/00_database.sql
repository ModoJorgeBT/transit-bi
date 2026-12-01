/* 00 | Ejecutar conectado a master. No elimina bases existentes. */
IF DB_ID(N'TransitBI') IS NULL
    EXEC(N'CREATE DATABASE TransitBI');
GO
USE TransitBI;
GO
-- Cada esquema representa una responsabilidad lógica de la plataforma.
IF SCHEMA_ID(N'audit') IS NULL EXEC(N'CREATE SCHEMA audit');
IF SCHEMA_ID(N'bronze') IS NULL EXEC(N'CREATE SCHEMA bronze');
IF SCHEMA_ID(N'silver') IS NULL EXEC(N'CREATE SCHEMA silver');
IF SCHEMA_ID(N'gold') IS NULL EXEC(N'CREATE SCHEMA gold');
GO
