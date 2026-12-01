"""T-041 / DAT-018, DQ-014: exact publication gate, no SQL effects."""


def reconcile(received, accepted, rejected, silver, gold):
    values = (received, accepted, rejected, silver, gold)
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in values):
        raise ValueError("Counts must be nonnegative integers")
    if received != accepted + rejected or silver != received or gold != accepted:
        return {"passed": False, "error_code": "reconciliation_failed"}
    if rejected * 100 > received * 5:
        return {"passed": False, "error_code": "quality_gate_failed"}
    return {"passed": True, "error_code": None}
