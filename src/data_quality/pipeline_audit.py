"""Read-only lineage checks and execution of the complete package SQL audit."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
MONEY = (
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "airport_fee",
)


def run_original_validation(connection, target_database=None):
    sql = (ROOT / "sql/05_validate.sql").read_text(encoding="utf-8")
    if target_database is not None:
        if not re.fullmatch(r"TransitBI_ViewsTest_[a-f0-9]{32}", target_database):
            raise ValueError("Unexpected isolated test database.")
        sql = sql.replace("USE TransitBI;", f"USE [{target_database}];")
    batches = [batch for batch in re.split(r"^\s*GO\s*$", sql, flags=re.I | re.M) if batch.strip()]
    result_sets = []
    messages = []
    cursor = connection.cursor()
    for batch in batches:
        cursor.execute(batch)
        messages.extend(str(message[1]) for message in cursor.messages)
        while True:
            if cursor.description:
                columns = [column[0] for column in cursor.description]
                count = 0
                preview = []
                # Drain all results, but never save individual source/trip records.
                include_preview = "source_row" not in columns
                while True:
                    rows = cursor.fetchmany(512)
                    if not rows:
                        break
                    count += len(rows)
                    if include_preview and len(preview) < 50:
                        preview.extend(list(row) for row in rows[: 50 - len(preview)])
                result_sets.append(
                    {
                        "columns": columns,
                        "row_count": count,
                        "preview": preview,
                        "trip_row_values_omitted": not include_preview,
                    }
                )
            if not cursor.nextset():
                break
            messages.extend(str(message[1]) for message in cursor.messages)
    if len(result_sets) != 10:
        raise AssertionError("Unexpected diagnostic result-set contract.")
    if result_sets[-1]["row_count"] != 0:
        raise AssertionError("Gold contains invalid duration/distance records.")
    return {
        "batches_executed": len(batches),
        "result_sets": result_sets,
        "messages": messages,
        "automatic_sql_guards_passed": True,
        "invalid_gold_rows": result_sets[-1]["row_count"],
    }


def collect_lineage_violations(connection):
    """Counts inconsistencies that aggregate sums alone cannot detect."""
    cursor = connection.cursor()
    queries = {
        "bronze_orphan_file_rows": "SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw b LEFT JOIN audit.ingestion_file a ON a.file_id=b.file_id WHERE a.file_id IS NULL",
        "bronze_positions_missing_in_silver": "SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw b LEFT JOIN silver.yellow_trip s ON s.file_id=b.file_id AND s.source_row=b.source_row WHERE s.source_row IS NULL",
        "silver_positions_without_bronze": "SELECT COUNT_BIG(*) FROM silver.yellow_trip s LEFT JOIN bronze.yellow_trip_raw b ON b.file_id=s.file_id AND b.source_row=s.source_row WHERE b.source_row IS NULL",
        "eligible_positions_missing_in_gold": "SELECT COUNT_BIG(*) FROM silver.yellow_trip s LEFT JOIN gold.fact_trip f ON f.file_id=s.file_id AND f.source_row=s.source_row WHERE s.is_eligible=1 AND f.source_row IS NULL",
        "gold_positions_without_eligible_silver": "SELECT COUNT_BIG(*) FROM gold.fact_trip f LEFT JOIN silver.yellow_trip s ON s.file_id=f.file_id AND s.source_row=f.source_row WHERE s.source_row IS NULL OR s.is_eligible<>1",
    }
    silver_mapping = [
        ("vendor_id", "b.VendorID"),
        ("pickup_at", "b.tpep_pickup_datetime"),
        ("dropoff_at", "b.tpep_dropoff_datetime"),
        ("passenger_count", "b.passenger_count"),
        ("distance_miles", "TRY_CONVERT(DECIMAL(19,4),b.trip_distance)"),
        ("rate_code", "b.RatecodeID"),
        ("store_and_fwd_flag", "UPPER(LTRIM(RTRIM(b.store_and_fwd_flag)))"),
        ("pickup_zone_id", "b.PULocationID"),
        ("dropoff_zone_id", "b.DOLocationID"),
        ("payment_type", "b.payment_type"),
    ]
    silver_mapping.extend(
        (name, f"TRY_CONVERT(DECIMAL(19,4),b.[{'Airport_fee' if name == 'airport_fee' else name}])") for name in MONEY
    )
    silver_mapping.append(("duration_seconds", "DATEDIFF_BIG(SECOND,b.tpep_pickup_datetime,b.tpep_dropoff_datetime)"))
    observed = ",".join("s.[" + name + "]" for name, _ in silver_mapping)
    expected = ",".join(expression for _, expression in silver_mapping)
    queries["silver_payload_mismatch_rows"] = (
        "SELECT COUNT_BIG(*) FROM silver.yellow_trip s JOIN bronze.yellow_trip_raw b ON b.file_id=s.file_id AND b.source_row=s.source_row "
        f"WHERE EXISTS(SELECT {observed} EXCEPT SELECT {expected})"
    )
    invalid = (
        "b.tpep_pickup_datetime IS NULL OR b.tpep_dropoff_datetime IS NULL "
        "OR b.tpep_pickup_datetime<a.source_month OR b.tpep_pickup_datetime>=DATEADD(MONTH,1,a.source_month) "
        "OR DATEDIFF_BIG(SECOND,b.tpep_pickup_datetime,b.tpep_dropoff_datetime)<=0 "
        "OR DATEDIFF_BIG(SECOND,b.tpep_pickup_datetime,b.tpep_dropoff_datetime)>86400 "
        "OR TRY_CONVERT(DECIMAL(19,4),b.trip_distance) IS NULL OR b.trip_distance<0"
    )
    queries["silver_eligibility_mismatch_rows"] = (
        "SELECT COUNT_BIG(*) FROM silver.yellow_trip s JOIN bronze.yellow_trip_raw b ON b.file_id=s.file_id AND b.source_row=s.source_row "
        f"JOIN audit.ingestion_file a ON a.file_id=s.file_id WHERE s.is_eligible<>CASE WHEN {invalid} THEN 0 ELSE 1 END "
        "OR (s.is_eligible=1 AND s.dq_reason<>'') OR (s.is_eligible=0 AND s.dq_reason='')"
    )
    negative = " OR ".join("b.[" + ("Airport_fee" if name == "airport_fee" else name) + "]<0" for name in MONEY)
    queries["silver_warning_mismatch_rows"] = (
        "SELECT COUNT_BIG(*) FROM silver.yellow_trip s JOIN bronze.yellow_trip_raw b ON b.file_id=s.file_id AND b.source_row=s.source_row "
        f"WHERE s.has_negative_amount<>CASE WHEN {negative} THEN 1 ELSE 0 END "
        "OR s.has_missing_total<>CASE WHEN TRY_CONVERT(DECIMAL(19,4),b.total_amount) IS NULL THEN 1 ELSE 0 END "
        "OR s.has_passenger_issue<>CASE WHEN b.passenger_count IS NULL OR b.passenger_count<=0 OR b.passenger_count>6 THEN 1 ELSE 0 END "
        "OR s.has_zero_distance<>CASE WHEN TRY_CONVERT(DECIMAL(19,4),b.trip_distance)=0 THEN 1 ELSE 0 END"
    )
    payload = (
        "pickup_at",
        "dropoff_at",
        "passenger_count",
        "distance_miles",
        "duration_seconds",
        "store_and_fwd_flag",
        *MONEY,
        "has_negative_amount",
        "has_missing_total",
        "has_passenger_issue",
        "has_zero_distance",
    )
    gold_mapping = [(name, "s.[" + name + "]") for name in payload]
    gold_mapping.extend(
        (
            ("pickup_date_key", "CONVERT(INT,CONVERT(CHAR(8),s.pickup_at,112))"),
            ("pickup_time_key", "DATEPART(HOUR,s.pickup_at)"),
            ("dropoff_date_key", "CONVERT(INT,CONVERT(CHAR(8),s.dropoff_at,112))"),
            ("dropoff_time_key", "DATEPART(HOUR,s.dropoff_at)"),
            ("pickup_zone_key", "COALESCE(p.zone_key,-1)"),
            ("dropoff_zone_key", "COALESCE(q.zone_key,-1)"),
            ("vendor_key", "COALESCE(s.vendor_id,-1)"),
            ("payment_key", "COALESCE(s.payment_type,-1)"),
            ("rate_key", "COALESCE(s.rate_code,-1)"),
        )
    )
    observed = ",".join("f.[" + name + "]" for name, _ in gold_mapping)
    expected = ",".join(expression for _, expression in gold_mapping)
    queries["gold_payload_mismatch_rows"] = (
        "SELECT COUNT_BIG(*) FROM gold.fact_trip f JOIN silver.yellow_trip s ON s.file_id=f.file_id AND s.source_row=f.source_row "
        "LEFT JOIN gold.dim_zone p ON p.zone_key=s.pickup_zone_id LEFT JOIN gold.dim_zone q ON q.zone_key=s.dropoff_zone_id "
        f"WHERE EXISTS(SELECT {observed} EXCEPT SELECT {expected})"
    )
    return {name: cursor.execute(query).fetchone()[0] for name, query in queries.items()}
