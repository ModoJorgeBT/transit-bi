let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT payment_key,payment_name FROM gold.vw_dim_payment",null,[EnableFolding=true])
in Data
