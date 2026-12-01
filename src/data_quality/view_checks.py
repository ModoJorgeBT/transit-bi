"""Independent, streamed comparisons of analytical views to fact-level data."""

from decimal import Decimal, localcontext


def collect_view_checks(connection):
    cursor = connection.cursor()
    global_count, global_total = cursor.execute("SELECT COUNT_BIG(*),SUM(total_amount) FROM gold.fact_trip").fetchone()
    labels = {
        row[0]: (row[1], row[2])
        for row in cursor.execute("SELECT zone_key,borough,zone_name FROM gold.dim_zone").fetchall()
    }
    queries = {
        "gold.v_daily_kpi": """
          WITH e AS (SELECT CONVERT(DATE,pickup_at) d,COUNT_BIG(*) n,COUNT_BIG(total_amount) amount_n,
             SUM(total_amount) total,SUM(duration_seconds) seconds,SUM(distance_miles) miles,
             COUNT_BIG(CASE WHEN has_negative_amount=1 THEN 1 END) negatives
             FROM gold.fact_trip GROUP BY CONVERT(DATE,pickup_at))
          SELECT e.d,e.n,e.amount_n,e.total,e.seconds,e.miles,e.negatives,
             v.calendar_date,v.trip_records,v.records_with_amount,v.signed_total_amount_usd,
             v.avg_total_amount_usd,v.avg_duration_minutes,v.avg_distance_miles,v.negative_records
          FROM e FULL OUTER JOIN gold.v_daily_kpi v ON v.calendar_date=e.d""",
        "gold.v_hourly_zone": """
          WITH e AS (SELECT CONVERT(DATE,pickup_at) d,DATEPART(HOUR,pickup_at) h,pickup_zone_key z,
             COUNT_BIG(*) n,SUM(total_amount) total,SUM(duration_seconds) seconds
             FROM gold.fact_trip GROUP BY CONVERT(DATE,pickup_at),DATEPART(HOUR,pickup_at),pickup_zone_key)
          SELECT e.d,e.h,e.z,e.n,e.total,e.seconds,v.calendar_date,v.pickup_hour,v.zone_key,
             v.borough,v.zone_name,v.trip_records,v.signed_total_amount_usd,v.avg_duration_minutes
          FROM e FULL OUTER JOIN gold.v_hourly_zone v ON v.calendar_date=e.d AND v.pickup_hour=e.h AND v.zone_key=e.z""",
        "gold.v_routes": """
          WITH e AS (SELECT pickup_zone_key p,dropoff_zone_key q,COUNT_BIG(*) n,SUM(total_amount) total
             FROM gold.fact_trip GROUP BY pickup_zone_key,dropoff_zone_key)
          SELECT e.p,e.q,e.n,e.total,v.pickup_zone_key,v.pickup_zone,v.dropoff_zone_key,
             v.dropoff_zone,v.trip_records,v.signed_total_amount_usd
          FROM e FULL OUTER JOIN gold.v_routes v ON v.pickup_zone_key=e.p AND v.dropoff_zone_key=e.q""",
    }
    results = {}
    tolerance = Decimal("0.000001")
    with localcontext() as context:
        context.prec = 50
        for view, query in queries.items():
            cursor.execute(query)
            groups = trips = 0
            amount = Decimal(0)
            non_null_amount_groups = 0
            max_error = Decimal(0)

            def require(condition, label):
                if not condition:
                    raise AssertionError(f"{view}: {label}")

            def average(observed, numerator, denominator, minutes=False):
                nonlocal max_error
                expected = (
                    None
                    if numerator is None or not denominator
                    else Decimal(numerator) / Decimal(denominator) / (60 if minutes else 1)
                )
                if expected is None:
                    require(observed is None, "NULL average was imputed")
                else:
                    require(observed is not None, "average missing")
                    error = abs(Decimal(observed) - expected)
                    max_error = max(max_error, error)
                    require(error <= tolerance, "average differs from the fact-level weighted reference")

            while True:
                batch = cursor.fetchmany(1000)
                if not batch:
                    break
                for row in batch:
                    groups += 1
                    if view == "gold.v_daily_kpi":
                        require(row[0] is not None and row[7] is not None, "missing or extra daily group")
                        require(
                            (row[1], row[2], row[3], row[6]) == (row[8], row[9], row[10], row[14]),
                            "daily count/sum mismatch",
                        )
                        average(row[11], row[3], row[2])
                        average(row[12], row[4], row[1], True)
                        average(row[13], row[5], row[1])
                        n, total = row[8], row[10]
                    elif view == "gold.v_hourly_zone":
                        require(row[0] is not None and row[6] is not None, "missing or extra hour/zone group")
                        require(tuple(row[:3]) == tuple(row[6:9]), "hour/zone key mismatch")
                        require((row[3], row[4]) == (row[11], row[12]), "hour/zone count/sum mismatch")
                        require(tuple(row[9:11]) == labels[row[2]], "hour/zone label mismatch")
                        average(row[13], row[5], row[3], True)
                        n, total = row[11], row[12]
                    else:
                        require(row[0] is not None and row[4] is not None, "missing or extra route group")
                        require((row[0], row[1]) == (row[4], row[6]), "route key mismatch")
                        require((row[2], row[3]) == (row[8], row[9]), "route count/sum mismatch")
                        require(row[5] == labels[row[0]][1] and row[7] == labels[row[1]][1], "route label mismatch")
                        n, total = row[8], row[9]
                    trips += n
                    if total is not None:
                        non_null_amount_groups += 1
                        amount += total
            rolled_total = amount if non_null_amount_groups else None
            require(trips == global_count, "rollup loses or duplicates facts")
            require(rolled_total == global_total, "rollup loses or duplicates signed amounts")
            results[view] = {
                "groups_checked": groups,
                "trip_records_rollup": trips,
                "signed_total_rollup_usd": str(rolled_total) if rolled_total is not None else None,
                "max_average_absolute_error": str(max_error),
                "average_tolerance": "0.000001",
                "all_groups_and_rollups_match": True,
            }
    return results
