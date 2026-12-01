"""T-035 / DAT-010..015: SQL-compatible decimal and local second boundaries."""

from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
import math
import re

MONEY = ("fare_amount", "extra", "mta_tax", "tip_amount", "tolls_amount", "improvement_surcharge", "total_amount", "congestion_surcharge", "airport_fee")
RENAMES = {"VendorID": "vendor_id", "tpep_pickup_datetime": "pickup_at", "tpep_dropoff_datetime": "dropoff_at", "trip_distance": "distance_miles", "RatecodeID": "rate_code", "PULocationID": "pickup_zone_id", "DOLocationID": "dropoff_zone_id", "Airport_fee": "airport_fee"}
BITS = {"vendor_id": 32, "pickup_zone_id": 32, "dropoff_zone_id": 32, "passenger_count": 64, "rate_code": 64, "payment_type": 64}


def decimal_value(value):
    if value is None or isinstance(value, bool):
        return None
    try:
        with localcontext() as context:
            context.prec = 50
            number = Decimal(str(value))
            if not number.is_finite():
                return None
            rounded = number.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP)
            return rounded if abs(rounded) < Decimal("1000000000000000") else None
    except (InvalidOperation, ValueError, TypeError):
        return None


def integer_value(value, bits):
    if value is None or isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    if isinstance(value, float) and (not math.isfinite(value) or not value.is_integer()):
        return None
    return int(value) if -(2 ** (bits-1)) <= value < 2 ** (bits-1) else None


def local_datetime(value):
    # Arrow refuses sub-microsecond ns scalars without pandas. The batch reader
    # retains their exact integer representation for hashing; round once to the
    # declared datetime2(6) storage precision without adding a timezone.
    if isinstance(value,str):
        match=re.fullmatch(r'unrepresentable:(-?\d+):timestamp\[ns\]',value)
        if match:
            try:
                value=datetime(1970,1,1)+timedelta(microseconds=(int(match[1])+500)//1000)
            except OverflowError:
                return None
    return value if isinstance(value, datetime) and value.tzinfo is None and 1 <= value.year <= 9999 else None


def negative(value):
    try:
        number = Decimal(str(value))
        return number.is_finite() and number < 0
    except (InvalidOperation, ValueError):
        return False


def canonicalize(source):
    row = {RENAMES.get(name, name): value for name, value in source.items()}
    for name, bits in BITS.items():
        row[name] = integer_value(row.get(name), bits)
    for name in ("distance_miles", *MONEY):
        row[name] = decimal_value(row.get(name))
    for name in ("pickup_at", "dropoff_at"):
        row[name] = local_datetime(row.get(name))
    flag = row.get("store_and_fwd_flag")
    row["store_and_fwd_flag"] = flag.strip().upper() if isinstance(flag, str) else None
    start, end = row["pickup_at"], row["dropoff_at"]
    row["duration_seconds"] = int((end.replace(microsecond=0)-start.replace(microsecond=0)).total_seconds()) if start and end else None
    row["has_negative_amount"] = any(negative(source.get("Airport_fee" if n == "airport_fee" else n)) for n in MONEY)
    row["has_missing_total"] = row["total_amount"] is None
    row["has_passenger_issue"] = row["passenger_count"] is None or not 1 <= row["passenger_count"] <= 6
    row["has_zero_distance"] = row["distance_miles"] == 0
    return row
