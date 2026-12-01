"""Apply the full reviewed Silver script; grant EXECUTE/SELECT, never run Gold."""

from datetime import datetime, timezone
import hashlib
import json

from sql_support import ROOT, connect_database, execute_batches, grant_silver_access


def main():
    sql_path = ROOT / "sql/02_silver.sql"
    sql = sql_path.read_text(encoding="utf-8")
    connection = connect_database(bootstrap=True)
    try:
        before = connection.cursor().execute("SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw").fetchone()[0]
        batches = execute_batches(connection, sql)
        grant_silver_access(connection)
        after = connection.cursor().execute("SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw").fetchone()[0]
        if before != after:
            raise AssertionError("Bronze row count changed during Silver DDL bootstrap.")
    finally:
        connection.close()
    result = {
        "applied_at_utc": datetime.now(timezone.utc).isoformat(),
        "script": "sql/02_silver.sql",
        "sha256": hashlib.sha256(sql_path.read_bytes()).hexdigest(),
        "ruleset": "silver-mvp-v2", "spec_version": "3.0.0",
        "batches_executed": batches, "bronze_rows_before": before,
        "bronze_rows_after": after, "role": "transit_silver_transformer",
        "application_access": "EXECUTE procedure and SELECT Silver table/views",
        "gold_executed": False,
    }
    target = ROOT / "docs/evidence/silver/bootstrap.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
