"""Read-only verification of the full local Bronze load against its Parquet.

Run explicitly after the load and replay checks; no database objects are changed.
"""

from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]


def main():
    spec = importlib.util.spec_from_file_location("transit_bronze_cli", ROOT / "src/dw.py")
    dw = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dw)
    source = ROOT / "data/raw/yellow_tripdata_2024-01.parquet"
    parquet = pq.ParquetFile(source)
    expected_rows = parquet.metadata.num_rows
    fingerprint = dw.sha256(source)
    checks = []

    def check(name, condition):
        checks.append({"name": name, "passed": bool(condition)})
        if not condition:
            raise AssertionError(name)

    check(
        "exact_19_column_parquet_contract", set(parquet.schema_arrow.names) == set(dw.COLUMNS) and len(dw.COLUMNS) == 19
    )
    manifest = json.loads((ROOT / "docs/imports/TRANSIT_BI_DataWarehouse/manifest.json").read_text(encoding="utf-8"))
    check("original_parquet_sha256_unchanged", fingerprint == manifest["preserved_parquet_sha256"])

    connection = dw.connect(autocommit=True)
    try:
        cursor = connection.cursor()
        registry = cursor.execute(
            "SELECT file_id, file_name, source_month, expected_rows, loaded_rows "
            "FROM audit.ingestion_file WHERE sha256 = ?",
            fingerprint,
        ).fetchall()
        check("one_registry_record_for_source_hash", len(registry) == 1)
        file = registry[0]
        file_id = int(file.file_id)
        check("registered_source_month", file.source_month.isoformat() == "2024-01-01")
        check("registered_filename", file.file_name == source.name)
        check("registry_expected_and_loaded_match_parquet", file.expected_rows == file.loaded_rows == expected_rows)

        aggregate = cursor.execute(
            "SELECT COUNT_BIG(*), MIN(source_row), MAX(source_row) FROM bronze.yellow_trip_raw WHERE file_id = ?",
            file_id,
        ).fetchone()
        check("bronze_count_matches_parquet", aggregate[0] == expected_rows)
        check("source_row_bounds", aggregate[1] == 1 and aggregate[2] == expected_rows)
        keys = [
            row[0]
            for row in cursor.execute(
                "SELECT c.name FROM sys.indexes i "
                "JOIN sys.index_columns ic ON i.object_id=ic.object_id AND i.index_id=ic.index_id "
                "JOIN sys.columns c ON ic.object_id=c.object_id AND ic.column_id=c.column_id "
                "WHERE i.object_id=OBJECT_ID(N'bronze.yellow_trip_raw') "
                "AND i.is_primary_key=1 AND i.is_unique=1 AND i.is_disabled=0 "
                "AND ic.key_ordinal>0 ORDER BY ic.key_ordinal"
            ).fetchall()
        ]
        check("unique_composite_primary_key", keys == ["file_id", "source_row"])
        # The unique integer PK, count N and interval [1,N] jointly prove continuity.
        check(
            "source_positions_contiguous_without_duplicates",
            keys == ["file_id", "source_row"] and aggregate[0] == aggregate[2] and aggregate[1] == 1,
        )
        raw_columns = [
            row[0]
            for row in cursor.execute(
                "SELECT name FROM sys.columns WHERE object_id=OBJECT_ID(N'bronze.yellow_trip_raw') ORDER BY column_id"
            ).fetchall()
        ]
        check("bronze_retains_all_original_columns", raw_columns == ["file_id", "source_row", *dw.COLUMNS])
        foreign_keys = cursor.execute(
            "SELECT is_disabled, is_not_trusted FROM sys.foreign_keys "
            "WHERE parent_object_id=OBJECT_ID(N'bronze.yellow_trip_raw') "
            "AND referenced_object_id=OBJECT_ID(N'audit.ingestion_file')"
        ).fetchall()
        check(
            "enabled_and_trusted_file_foreign_key",
            len(foreign_keys) == 1 and not foreign_keys[0][0] and not foreign_keys[0][1],
        )
        orphan_count = cursor.execute(
            "SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw b "
            "LEFT JOIN audit.ingestion_file a ON b.file_id=a.file_id WHERE a.file_id IS NULL"
        ).fetchone()[0]
        check("no_orphan_file_references", orphan_count == 0)
        runs = cursor.execute(
            "SELECT processed_rows FROM audit.etl_run WHERE file_id=? AND layer='bronze'",
            file_id,
        ).fetchall()
        check("one_successful_bronze_run_after_cli_replay", len(runs) == 1 and runs[0][0] == expected_rows)
        permissions = cursor.execute(
            "SELECT IS_SRVROLEMEMBER('sysadmin'), IS_ROLEMEMBER('db_owner'), "
            "HAS_PERMS_BY_NAME(NULL,NULL,'CREATE ANY DATABASE'), ORIGINAL_LOGIN()"
        ).fetchone()
        check(
            "loader_is_not_admin_or_database_owner", permissions[0] == 0 and permissions[1] == 0 and permissions[2] == 0
        )

        positions = {1, min(10000, expected_rows), min(10001, expected_rows), expected_rows}
        start = 1
        for group in range(parquet.metadata.num_row_groups):
            end = start + parquet.metadata.row_group(group).num_rows - 1
            positions.update((start, end))
            start = end + 1
        positions = sorted(positions)
        expected_samples = {}
        offset = 0
        for batch in parquet.iter_batches(batch_size=10000, columns=dw.COLUMNS):
            for position in positions:
                if offset < position <= offset + batch.num_rows:
                    row = batch.slice(position - offset - 1, 1).to_pylist()[0]
                    expected_samples[position] = tuple(row[column] for column in dw.COLUMNS)
            offset += batch.num_rows
        columns_sql = ",".join(f"[{column}]" for column in dw.COLUMNS)
        placeholders = ",".join("?" for _ in positions)
        samples = cursor.execute(
            f"SELECT source_row,{columns_sql} FROM bronze.yellow_trip_raw "
            f"WHERE file_id=? AND source_row IN ({placeholders}) ORDER BY source_row",
            file_id,
            *positions,
        ).fetchall()
        check("all_requested_source_positions_present", [row[0] for row in samples] == positions)
        mismatches = []
        for row in samples:
            expected = expected_samples[row[0]]
            for column, original, loaded in zip(dw.COLUMNS, expected, tuple(row)[1:]):
                if original != loaded:
                    mismatches.append({"source_row": row[0], "column": column})
        check("sampled_19_field_values_match_original", not mismatches)
        zones = cursor.execute("SELECT COUNT_BIG(*) FROM bronze.taxi_zone_raw").fetchone()[0]
    finally:
        connection.close()

    check("source_file_hash_still_unchanged_after_validation", dw.sha256(source) == fingerprint)
    result = {
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "database": "TransitBI",
        "file_id": file_id,
        "source_month": file.source_month.isoformat(),
        "source_sha256": fingerprint,
        "expected_rows": expected_rows,
        "bronze_rows": aggregate[0],
        "min_source_row": aggregate[1],
        "max_source_row": aggregate[2],
        "primary_key": keys,
        "successful_bronze_audit_runs": len(runs),
        "sampled_source_positions": positions,
        "sampled_fields_per_row": len(dw.COLUMNS),
        "sample_value_mismatches": len(mismatches),
        "loader_login": permissions[3],
        "zone_rows": zones,
        "silver_gold_executed": False,
        "checks": checks,
        "all_checks_passed": all(item["passed"] for item in checks),
        "validation_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    }
    destination = ROOT / "docs/evidence/bronze/validation.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
