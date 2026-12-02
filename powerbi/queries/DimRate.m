let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT rate_key,rate_name FROM gold.vw_dim_rate",null,[EnableFolding=true])
in Data
