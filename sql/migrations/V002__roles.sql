-- T-014 / SEG-002: login provisioning is separate, passwords never in SQL files.
IF DATABASE_PRINCIPAL_ID(N'transit_worker_role') IS NULL CREATE ROLE transit_worker_role;
IF DATABASE_PRINCIPAL_ID(N'transit_api_role') IS NULL CREATE ROLE transit_api_role;
IF DATABASE_PRINCIPAL_ID(N'transit_powerbi_role') IS NULL CREATE ROLE transit_powerbi_role;
