let
 Source=Sql.Database(SqlServer,Database),
 Data=Value.NativeQuery(Source,"SELECT date_key,calendar_date,calendar_year,calendar_month,iso_weekday FROM gold.vw_dim_date",null,[EnableFolding=true])
in Data
