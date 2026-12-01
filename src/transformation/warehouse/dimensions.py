"""T-042: deterministic catalogs and calendar, retaining natural keys."""

from datetime import timedelta


def populate(connection, rows, zones, catalogs):
    cursor = connection.cursor()
    for hour in range(24):
        part = "Madrugada" if hour<6 else "Manana" if hour<12 else "Tarde" if hour<18 else "Noche"
        cursor.execute("IF NOT EXISTS(SELECT 1 FROM gold.dim_time WHERE time_key=?) INSERT gold.dim_time VALUES(?,?,?)",hour,hour,f"{hour:02d}:00",part)
    dates = [r[k].date() for r in rows for k in ("pickup_at","dropoff_at") if r.get('is_eligible') and r[k] is not None and 2024 <= r[k].year <= 2025]
    if dates:
        day, end = min(dates).replace(day=1), max(dates)
        while day<=end:
            key = int(day.strftime("%Y%m%d"))
            cursor.execute("IF NOT EXISTS(SELECT 1 FROM gold.dim_date WHERE date_key=?) INSERT gold.dim_date VALUES(?,?,?,?,?,?,?)",key,key,day,day.year,day.month,day.day,day.isoweekday(),int(day.weekday()>4))
            day += timedelta(days=1)
    for key, zone in zones.items():
        cursor.execute("IF EXISTS(SELECT 1 FROM gold.dim_zone WHERE zone_key=?) UPDATE gold.dim_zone SET borough=?,zone_name=?,service_zone=? WHERE zone_key=? ELSE INSERT gold.dim_zone VALUES(?,?,?,?)",key,zone["Borough"],zone["Zone"],zone["service_zone"],key,key,zone["Borough"],zone["Zone"],zone["service_zone"])
    cursor.execute("IF NOT EXISTS(SELECT 1 FROM gold.dim_zone WHERE zone_key=-1) INSERT gold.dim_zone VALUES(-1,N'Desconocido',N'Desconocido',N'Desconocido')")
    for field,table,key,label,row_field in (("VendorID","dim_vendor","vendor_key","vendor_name","vendor_id"),("RatecodeID","dim_rate","rate_key","rate_name","rate_code"),("payment_type","dim_payment","payment_key","payment_name","payment_type")):
        codes = {-1,*(r[row_field] if r[row_field] is not None else -1 for r in rows)}
        for code in codes:
            name = "Desconocido" if code == -1 else catalogs[field].get(str(code),{}).get("label",f"Codigo {code}")
            cursor.execute(f"IF NOT EXISTS(SELECT 1 FROM gold.{table} WHERE {key}=?) INSERT gold.{table}({key},{label}) VALUES(?,?)",code,code,name)
