let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT time_key,hour_label,day_part FROM gold.vw_dim_hour",null,[EnableFolding=true])
in Data
