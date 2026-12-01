"""T-011/T-022: render canonical SQL, invoke pinned Flyway; never clean/repair.

No services, dependencies or credentials are touched by importing this module.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
FLYWAY_IMAGE = "flyway/flyway:13.13.0@sha256:53b3979ee3928ffab3019aadac89704dc939d54489e02dc3a600d86a4afb110c"


def identifier(value):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,100}", value):
        raise ValueError("Invalid SQL identifier")
    return value


def render(root=ROOT, output=None):
    root = Path(root).resolve()
    output = Path(output or root / ".cache/flyway/sql").resolve()
    if not output.is_relative_to((root / ".cache").resolve()):
        raise ValueError("Generated migrations must stay in .cache")
    output.mkdir(parents=True, exist_ok=True)
    result = []
    for source in sorted((root / "sql/migrations").glob("V*__*.sql")):
        text = source.read_text(encoding="utf-8-sig")
        def include(match):
            path = (root / match[1]).resolve()
            if not path.is_relative_to(root / "sql") or not path.is_file():
                raise ValueError("Invalid SQL include")
            return path.read_text(encoding="utf-8-sig")
        text = re.sub(r"^-- @include (.+)$", include, text, flags=re.M)
        text = re.sub(r"^USE TransitBI;\s*$", "", text, flags=re.M | re.I)
        if "-- @snapshot_fact" in text:
            gold = (root / "sql/03_gold.sql").read_text(encoding="utf-8-sig")
            definition = re.search(r"CREATE TABLE gold.fact_trip \((.*?)\n\);", gold, re.S)[1]
            definition = definition.replace("PK_gold_trip", "PK_trip_snapshot").replace("FK_gold_raw", "FK_snapshot_raw")
            definition = definition.replace("PRIMARY KEY CLUSTERED(file_id,source_row)", "PRIMARY KEY CLUSTERED(snapshot_id,file_id,source_row)")
            snapshot = "CREATE TABLE gold.FactTripSnapshot (\n snapshot_id UNIQUEIDENTIFIER NOT NULL REFERENCES ops.Publication(snapshot_id)," + definition + "\n);\nCREATE INDEX IX_trip_snapshot_demand ON gold.FactTripSnapshot(snapshot_id,pickup_date_key,pickup_time_key,pickup_zone_key);"
            text = text.replace("-- @snapshot_fact", snapshot)
        if "-- @catalogs" in text:
            statements = []
            for field, table, key, label in (("VendorID", "dim_vendor", "vendor_key", "vendor_name"), ("payment_type", "dim_payment", "payment_key", "payment_name"), ("RatecodeID", "dim_rate", "rate_key", "rate_name")):
                catalog = json.loads((root / f"infra/docker/config/catalogs/{field}.json").read_text(encoding="utf-8"))
                entries = [{"code": "-1", "label": "Desconocido"}, *catalog["entries"]]
                for entry in entries:
                    code = int(entry["code"])
                    value = entry["label"].replace("'", "''")
                    statements.append(f"IF EXISTS(SELECT 1 FROM gold.{table} WHERE {key}={code}) UPDATE gold.{table} SET {label}=N'{value}' WHERE {key}={code}; ELSE INSERT gold.{table}({key},{label}) VALUES({code},N'{value}');")
            statements.append("IF NOT EXISTS(SELECT 1 FROM gold.dim_zone WHERE zone_key=-1) INSERT gold.dim_zone VALUES(-1,N'Desconocido',N'Desconocido',N'Desconocido');")
            text = text.replace("-- @catalogs", "\n".join(statements))
        if "-- @consumer_grants" in text:
            objects = ["gold.v_daily_kpi", "gold.v_hourly_zone", "gold.v_routes", "audit.v_reconciliation"]
            text = text.replace("-- @consumer_grants", "\n".join(f"GRANT SELECT ON OBJECT::{obj} TO {role};" for role in ("transit_powerbi_role", "transit_api_role") for obj in objects))
        text = text.replace("\r\n", "\n").rstrip() + "\n"
        (output / source.name).write_text(text, encoding="utf-8", newline="\n")
        result.append({"version": int(source.name.split("__")[0][1:]), "file": source.name,
                       "sha256": hashlib.sha256(text.encode("utf-8")).hexdigest()})
    if len({x["version"] for x in result}) != len(result):
        raise ValueError("Duplicate migration version")
    # Refuse stale SQL: no recursive cleanup and no silently executing old files.
    if {p.name for p in output.glob("*.sql")} != {x["file"] for x in result}:
        raise ValueError("Stale migration files; use a fresh generated folder")
    return result


def flyway(command, database="TransitBI", *, location=None):
    if command not in {"info", "validate", "migrate", "-v"}:
        raise ValueError("Only non-destructive Flyway commands allowed")
    identifier(database)
    config = dotenv_values(ROOT / ".env")
    folder = Path(location or ROOT / ".cache/flyway/sql").resolve()
    if not folder.is_relative_to(ROOT / ".cache"):
        raise ValueError("Invalid migration folder")
    environment = os.environ.copy()
    environment.update({"FLYWAY_URL": f"jdbc:sqlserver://sqlserver:1433;databaseName={database};encrypt=true;trustServerCertificate=true",
                        "FLYWAY_USER": config["SQLSERVER_MIGRATOR_USER"], "FLYWAY_PASSWORD": config["SQLSERVER_MIGRATOR_PASSWORD"],
                        "FLYWAY_DEFAULT_SCHEMA": "flyway_history", "FLYWAY_SCHEMAS": "flyway_history",
                        "FLYWAY_CLEAN_DISABLED": "true", "FLYWAY_BASELINE_ON_MIGRATE": "false",
                        "FLYWAY_CONNECT_RETRIES": "3"})
    args = ["docker", "run", "--rm", "--network", "transit-bi_default", "--mount", f"type=bind,source={folder},target=/flyway/sql,readonly"]
    for name in environment:
        if name.startswith("FLYWAY_"):
            args += ["--env", name]
    args += [config.get("TRANSIT_MIGRATE_IMAGE") or FLYWAY_IMAGE, command]
    run = subprocess.run(args, env=environment, capture_output=True, text=True, check=False)
    # Return sanitized diagnostic output; never emit the credential-bearing environment.
    output = run.stdout + run.stderr
    for key in ("SQLSERVER_MIGRATOR_PASSWORD", "MSSQL_SA_PASSWORD", "SQL_PASSWORD"):
        if config.get(key):
            output = output.replace(config[key], "[REDACTED]")
    return run.returncode, output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["render", "info", "validate", "migrate"])
    parser.add_argument("--database", default="TransitBI")
    args = parser.parse_args()
    manifest = render()
    if args.command == "render":
        print(json.dumps(manifest))
    else:
        code, output = flyway(args.command, args.database)
        print(output)
        raise SystemExit(code)


if __name__ == "__main__":
    main()
