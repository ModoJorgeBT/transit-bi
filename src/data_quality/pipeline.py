"""T-036..040 / DQ-001..016: all causes preserved, one incidence per rule/row."""

from ingestion.periods import bounds

from data_quality.amount_check import check_amount
from data_quality.eligibility import predicates
from transformation.canonical import MONEY, canonicalize, negative


def evaluate(source, zones, catalogs, *, duplicate=False,period='2024-01'):
    row = canonicalize(source)
    causes = {}
    def issue(rule, field, severity, reason):
        item = causes.setdefault(rule, {"rule_id": rule, "field_name": field, "severity": severity, "reason": reason, "action": "exclude_gold" if severity == "REJECT" else "retain"})
        if reason not in item["reason"]:
            item["reason"] += ";" + reason
    start, end, duration = row["pickup_at"], row["dropoff_at"], row["duration_seconds"]
    if start is None or end is None:
        issue("DQ-001", "pickup_at/dropoff_at", "REJECT", "MISSING_DATETIME")
    if duration is not None and duration <= 0:
        issue("DQ-002", "duration_seconds", "REJECT", "NONPOSITIVE_DURATION")
    month_start,month_end=bounds(period)
    if start is not None and not month_start <= start < month_end:
        issue("DQ-003", "pickup_at", "REJECT", "OUTSIDE_SOURCE_MONTH")
    if duration is not None and duration > 86400:
        issue("DQ-004", "duration_seconds", "REJECT", "DURATION_GT_24H")
    distance = row["distance_miles"]
    if distance is None or negative(source.get("trip_distance")):
        issue("DQ-005", "distance_miles", "REJECT", "INVALID_DISTANCE")
    if distance is not None and (distance == 0 or distance > 200):
        issue("DQ-006", "distance_miles", "WARN", "ZERO_OR_EXTREME_DISTANCE")
    if row["total_amount"] is None or negative(source.get("total_amount")):
        issue("DQ-007", "total_amount", "WARN", "INVALID_OR_NEGATIVE_TOTAL")
    for name in MONEY:
        if name == "total_amount":
            continue
        if row[name] is None or negative(source.get("Airport_fee" if name == "airport_fee" else name)):
            issue("DQ-008", name, "WARN", "INVALID_OR_NEGATIVE_COMPONENT:"+name)
    for name in ("pickup_zone_id", "dropoff_zone_id"):
        row[name.replace("_id", "_key")] = row[name] if row[name] in zones else -1
        if row[name] not in zones:
            issue("DQ-009", name, "WARN", "UNKNOWN_ZONE:"+name)
    for source_name, name in (("VendorID","vendor_id"),("RatecodeID","rate_code"),("payment_type","payment_type"),("store_and_fwd_flag","store_and_fwd_flag")):
        entry = catalogs[source_name].get(str(row[name]))
        if row[name] is None or entry is None or entry.get("status") == "historical_unknown" or (name,row[name]) in {("rate_code",99),("payment_type",5)}:
            issue("DQ-010", name, "WARN", "UNKNOWN_CODE:"+name)
    if row["has_passenger_issue"]:
        issue("DQ-011", "passenger_count", "WARN", "IRREGULAR_PASSENGERS")
    if duplicate:
        issue("DQ-012", "record_hash", "WARN", "DUPLICATE_CONTENT")
    amount = check_amount(row)
    row['amount_check_available']=amount['available']
    if amount["warning"]:
        issue("DQ-013", "total_amount", "WARN", "AMOUNT_COMPONENT_MISMATCH")
    row["is_eligible"] = not any(v["severity"] == "REJECT" for v in causes.values())
    row["dq_reason"] = "".join(v["reason"]+";" for v in causes.values() if v["severity"] == "REJECT")
    row["has_quality_issue"] = bool(causes)
    row.update(predicates(row))
    return row, list(causes.values())
