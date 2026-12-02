let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT vendor_key,vendor_name FROM gold.vw_dim_vendor",null,[EnableFolding=true])
in Data
