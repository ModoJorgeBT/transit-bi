"""T-034 / DAT-006, DQ-012: hashes exclude physical position; retain all rows."""

from datetime import datetime
from decimal import Decimal
import hashlib
import json
import math

IDENTITY = {"file_id", "source_row", "source_file_id", "source_row_number", "loaded_at_utc", "record_hash"}


def _value(value):
    if value is None:
        return ["null"]
    if isinstance(value, bool):
        return ["bool", value]
    if isinstance(value, int):
        return ["int", str(value)]
    if isinstance(value, float):
        return ["float", value.hex() if math.isfinite(value) else str(value)]
    if isinstance(value, Decimal):
        return ["decimal", str(value)]
    if isinstance(value, datetime):
        return ["datetime", value.isoformat(timespec="microseconds")]
    if isinstance(value, str):
        return ["str", value]
    raise ValueError("Unsupported source value")


def record_hash(row):
    content = [(name, _value(row[name])) for name in sorted(row) if name not in IDENTITY]
    return hashlib.sha256(json.dumps(content, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).digest()


def duplicate_positions(hashes):
    groups = {}
    for position, digest in enumerate(hashes, 1):
        groups.setdefault(digest, []).append(position)
    return [position for positions in groups.values() if len(positions) > 1 for position in positions]
