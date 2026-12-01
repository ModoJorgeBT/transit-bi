"""T-030 / OB-001 / DAT-003, DAT-004, SEG-005: immutable local input."""

from pathlib import Path
import re


def resolve_local(directory, filename):
    if not isinstance(filename, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*\.parquet", filename):
        raise ValueError("Expected a Parquet basename")
    root = Path(directory).resolve(strict=True)
    candidate = (root / filename).resolve(strict=True)
    if not candidate.is_relative_to(root) or not candidate.is_file():
        raise ValueError("Source must stay within the input directory")
    return candidate
