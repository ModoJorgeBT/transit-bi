"""T-039 / DQ-013: never infer zero for unknown monetary components."""

from decimal import Decimal

COMPONENTS = ("fare_amount", "extra", "mta_tax", "tip_amount", "tolls_amount",
              "improvement_surcharge", "congestion_surcharge", "airport_fee")


def check_amount(row):
    values = [row.get(name) for name in (*COMPONENTS, "total_amount")]
    if any(value is None for value in values):
        return {"available": False, "warning": False, "difference": None}
    if not all(isinstance(value, Decimal) and value.is_finite() for value in values):
        raise ValueError("Expected canonical finite decimals")
    difference = abs(values[-1] - sum(values[:-1], Decimal(0)))
    return {"available": True, "warning": difference > Decimal("0.02"), "difference": difference}
