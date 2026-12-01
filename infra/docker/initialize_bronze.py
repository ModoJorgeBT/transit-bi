"""Apply the complete original 00/01 scripts and grant a scoped Bronze role.

Only performs the explicit database/Bronze bootstrap; never invokes dw.py init.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from dotenv import dotenv_values
import pyodbc

from bootstrap_local_login import odbc_quote

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ("sql/00_database.sql", "sql/01_bronze.sql")


def main():
    config = dotenv_values(ROOT / ".env")
    username = config.get("SQL_USER", "")
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", username):
        raise ValueError("Invalid project login identifier.")
    if username.lower() == "sa":
        raise ValueError("The Bronze loader must use a separate login.")
    manifest = json.loads(
        (ROOT / "docs/imports/TRANSIT_BI_DataWarehouse/manifest.json").read_text(
            encoding="utf-8"
        )
    )
    archive_hashes = {item["entry"]: item["sha256"] for item in manifest["archive_entries"]}
    script_hashes = {}
    for filename in SCRIPTS:
        fingerprint = hashlib.sha256((ROOT / filename).read_bytes()).hexdigest()
        if fingerprint != archive_hashes[filename]:
            raise ValueError(f"Original ZIP script changed: {filename}")
        script_hashes[filename] = fingerprint

    def connect(database):
        parts = {
            "DRIVER": config["SQL_DRIVER"],
            "SERVER": config["SQL_SERVER"],
            "DATABASE": database,
            "UID": "sa",
            "PWD": config["MSSQL_SA_PASSWORD"],
        }
        connection_string = ";".join(
            f"{key}={odbc_quote(value)}" for key, value in parts.items()
        )
        connection_string += (
            ";Encrypt=yes;TrustServerCertificate=" + config["SQL_TRUST_CERT"] + ";"
        )
        return pyodbc.connect(connection_string, timeout=15, autocommit=True)

    batches_executed = {}
    for filename, database in zip(SCRIPTS, ("master", "TransitBI")):
        connection = connect(database)
        try:
            cursor = connection.cursor()
            sql = (ROOT / filename).read_text(encoding="utf-8")
            batches = [batch for batch in re.split(r"^\s*GO\s*$", sql, flags=re.I | re.M) if batch.strip()]
            for batch in batches:
                cursor.execute(batch)
                while cursor.nextset():
                    pass
            batches_executed[filename] = len(batches)
            print(f"Applied complete script: {filename}; batches={len(batches)}", flush=True)
        finally:
            connection.close()

    connection = connect("TransitBI")
    try:
        cursor = connection.cursor()
        if cursor.execute("SELECT USER_ID(?)", username).fetchone()[0] is None:
            cursor.execute(f"CREATE USER [{username}] FOR LOGIN [{username}]")
        cursor.execute(
            "IF DATABASE_PRINCIPAL_ID(N'transit_bronze_loader') IS NULL "
            "CREATE ROLE [transit_bronze_loader] AUTHORIZATION [dbo]"
        )
        if cursor.execute(
            "SELECT IS_ROLEMEMBER(N'transit_bronze_loader', ?)", username
        ).fetchone()[0] != 1:
            cursor.execute(f"ALTER ROLE [transit_bronze_loader] ADD MEMBER [{username}]")
        for statement in (
            "GRANT CONNECT TO [transit_bronze_loader]",
            "GRANT SELECT, INSERT, UPDATE ON OBJECT::audit.ingestion_file TO [transit_bronze_loader]",
            "GRANT SELECT, INSERT ON OBJECT::bronze.yellow_trip_raw TO [transit_bronze_loader]",
            "GRANT SELECT, INSERT ON OBJECT::audit.etl_run TO [transit_bronze_loader]",
            "GRANT SELECT ON OBJECT::bronze.taxi_zone_raw TO [transit_bronze_loader]",
        ):
            cursor.execute(statement)
        tables = [
            row[0] for row in cursor.execute(
                "SELECT SCHEMA_NAME(schema_id) + '.' + name FROM sys.tables ORDER BY 1"
            ).fetchall()
        ]
        volume = cursor.execute(
            "SELECT MIN(v.available_bytes) FROM sys.database_files f "
            "CROSS APPLY sys.dm_os_volume_stats(DB_ID(), f.file_id) v"
        ).fetchone()[0]
        initial_rows = cursor.execute("SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw").fetchone()[0]
        result = {
            "executed_at_utc": datetime.now(timezone.utc).isoformat(),
            "server": config["SQL_SERVER"],
            "database": "TransitBI",
            "scripts_sha256": script_hashes,
            "complete_batches_executed": batches_executed,
            "tables": tables,
            "initial_bronze_rows": initial_rows,
            "available_storage_bytes": volume,
            "loader_login": username,
            "loader_database_role": "transit_bronze_loader",
            "silver_gold_scripts_executed": False,
        }
    finally:
        connection.close()
    destination = ROOT / "docs/evidence/bronze/bootstrap.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result), flush=True)


if __name__ == "__main__":
    try:
        main()
    except pyodbc.Error as error:
        state = str(error.args[0]) if error.args else "unknown"
        safe_state = state if re.fullmatch(r"[A-Z0-9]{5}", state) else "unknown"
        raise SystemExit(f"Database bootstrap failed; SQLSTATE={safe_state}. No secrets shown.")
