let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT zone_key,zone_name,borough FROM gold.vw_dim_zone",null,[EnableFolding=true])
in Data
