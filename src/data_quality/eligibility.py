"""T-039 / OB-002, OB-004 / DQ-016: KPI populations from canonical Silver."""


def predicates(row):
    accepted = row.get("is_eligible") == 1
    amount = row.get("total_amount")
    distance = row.get("distance_miles")
    duration = row.get("duration_seconds")
    tip, fare = row.get("tip_amount"), row.get("fare_amount")
    amount_ok = accepted and amount is not None and amount >= 0
    return {
        "is_amount_eligible": amount_ok,
        "is_distance_eligible": accepted and distance is not None and distance >= 0,
        "is_duration_eligible": accepted and duration is not None and duration > 0,
        "is_amount_distance_eligible": amount_ok and distance is not None and distance > 0,
        "is_tip_eligible": accepted and row.get("payment_type") == 1 and tip is not None
        and tip >= 0 and fare is not None and fare > 0,
    }
