"""Explicit T-011..T-022 integration/adoption proof; never rebuilds or drops SQL.

Keeps real rows intact, briefly restarts the existing SQL container to prove
persistence, and records only sanitized diagnostics. Run after image builds.
"""

from datetime import datetime, timezone
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import uuid

from dotenv import dotenv_values
import pyodbc

from migrate import flyway, render
from prepare_phase_b import attach_roles, provision
from sql_support import connect_database

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs/evidence/phase-b"


def run(args, *, environment=None):
    process = subprocess.run(args, cwd=ROOT, env=environment, capture_output=True, text=True, check=False)
    if process.returncode:
        # A command failure must not accidentally serialize a connection/password.
        raise RuntimeError("Phase B command failed: " + str(args[:3]) + "; inspect sanitized logs")
    return process.stdout


def signature():
    with closing(connect_database(bootstrap=True)) as connection:
        cursor = connection.cursor()
        result = {}
        for table in ("bronze.yellow_trip_raw", "silver.yellow_trip", "gold.fact_trip", "bronze.taxi_zone_raw"):
            result[table] = cursor.execute(f"SELECT COUNT_BIG(*) FROM {table}").fetchone()[0]
        result["gold_signed_total"] = str(cursor.execute("SELECT SUM(CONVERT(DECIMAL(38,4),total_amount)) FROM gold.fact_trip").fetchone()[0])
        result["gold_duration_seconds"] = cursor.execute("SELECT SUM(duration_seconds) FROM gold.fact_trip").fetchone()[0]
        result["reconciliation_status"] = [row[0] for row in cursor.execute("SELECT status FROM audit.v_reconciliation ORDER BY file_id")]
        result["powerbi_select_preserved"] = cursor.execute("EXECUTE AS USER='transit_powerbi'; SELECT HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','SELECT'); REVERT;").fetchone()[0] == 1
        return result


def main():
    # This verifier deliberately restarts SQL. Never reuse a pooled socket from
    # before that restart; normal application pooling is outside this script.
    pyodbc.pooling = False
    OUT.mkdir(parents=True, exist_ok=True)
    before = signature()
    assert before["gold.fact_trip"] == 2963720 and before["powerbi_select_preserved"]
    config = dotenv_values(ROOT / ".env")
    images = {}
    for key, tag in (("TRANSIT_PYTHON_IMAGE", "transit-bi-python:phase-b"), ("TRANSIT_MIGRATE_IMAGE", "transit-bi-migrate:13.13.0")):
        inspected = json.loads(run(["docker", "image", "inspect", tag]))[0]
        images[key] = {"tag": tag, "id": inspected["Id"], "repo_digests": inspected.get("RepoDigests", [])}
        # Image ID locks local Compose to the exact built image, no registry publish.
        if config.get(key) and config[key] != inspected["Id"]:
            raise ValueError("Configured image differs from the verified local build")
        if not config.get(key):
            # Append only new non-secret settings; preserve existing credentials and
            # avoid atomic rename conflicts with editors holding .env on Windows.
            with (ROOT / ".env").open("a", encoding="utf-8") as stream:
                stream.write(f"\n{key}='{inspected['Id']}'\n")
        environment_values = inspected.get("Config", {}).get("Env", [])
        for value in environment_values:
            assert not any(secret in value for k, secret in config.items() if secret and ("PASSWORD" in k or "TOKEN" in k))
    manifest = render()
    fresh_database = "TransitBI_phase_b_fresh_" + uuid.uuid4().hex[:8]
    provision(fresh_database)
    for command in ("migrate", "validate"):
        code, log = flyway(command, fresh_database)
        (OUT / f"fresh-{command}.txt").write_text(log, encoding="utf-8")
        assert code == 0, "Fresh database migration failed"
    provision("TransitBI")
    for command in ("migrate", "migrate", "validate", "info"):
        code, log = flyway(command)
        (OUT / f"warehouse-{command}.txt").write_text(log, encoding="utf-8")
        assert code == 0, f"Flyway {command}: inspect sanitized warehouse log"
    attach_roles("TransitBI")
    after = signature()
    assert after == before, "Warehouse changed unexpectedly"
    config = dotenv_values(ROOT / ".env")
    # Run an installed, non-root Linux client using its own worker identity.
    environment = os.environ.copy()
    environment["TRANSIT_PROBE_PASSWORD"] = config["SQLSERVER_WORKER_PASSWORD"]
    probe = """import json,os,sys,pathlib,subprocess
import fastapi,pydantic,pyarrow,pyodbc,dotenv,ingestion.zones,data_quality.catalogs
assert os.getuid()==10001
assert not pathlib.Path('/app/.env').exists() and not pathlib.Path('/app/data/raw').exists()
password=os.environ['TRANSIT_PROBE_PASSWORD'].replace('}','}}')
connection=pyodbc.connect('DRIVER={ODBC Driver 18 for SQL Server};SERVER=sqlserver,1433;DATABASE=TransitBI;UID=transit_worker;PWD={'+password+'};Encrypt=yes;TrustServerCertificate=yes',timeout=15)
cursor=connection.cursor()
assert cursor.execute('SELECT COUNT_BIG(*) FROM gold.fact_trip').fetchone()[0]==2963720
assert cursor.execute("SELECT IS_SRVROLEMEMBER('sysadmin')").fetchone()[0]==0
assert subprocess.run([sys.executable,'-m','pip','check'],capture_output=True).returncode==0
print(json.dumps({'python':sys.version.split()[0],'driver':connection.getinfo(pyodbc.SQL_DRIVER_VER),'uid':os.getuid(),'encrypted_odbc_connection':True,'real_gold_rows':2963720,'imports':'passed','pip_check':'passed','secrets_and_raw_absent':True}))
"""
    probe_result = json.loads(run(["docker", "run", "--rm", "--network", "transit-bi_default", "--env", "TRANSIT_PROBE_PASSWORD", images["TRANSIT_PYTHON_IMAGE"]["id"], "python", "-c", probe], environment=environment))
    run(["docker", "compose", "--profile", "application", "config", "--quiet"])
    # Existing SQL volume, same container and image. No compose down/reset.
    run(["docker", "restart", "transit-bi-sqlserver-1"])
    for attempt in range(45):
        status = run(["docker", "inspect", "--format", "{{.State.Health.Status}}", "transit-bi-sqlserver-1"]).strip()
        if status == "healthy":
            break
        time.sleep(2)
    else:
        raise RuntimeError("SQL health did not recover after restart")
    persisted = signature()
    assert persisted == before
    # Validate the actual Compose migrator service against all migrations.
    compose_log = run(["docker", "compose", "run", "--rm", "--no-deps", "migrate"])
    for key, value in config.items():
        if value and ("PASSWORD" in key or "TOKEN" in key):
            compose_log = compose_log.replace(value, "[REDACTED]")
    (OUT / "compose-migrate.txt").write_text(compose_log, encoding="utf-8")
    container = json.loads(run(["docker", "inspect", "transit-bi-sqlserver-1"]))[0]
    ports = container["NetworkSettings"]["Ports"]["1433/tcp"]
    assert ports == [{"HostIp": "127.0.0.1", "HostPort": "14330"}]
    source_hashes = []
    for relative in ("data/raw/yellow_tripdata_2024-01.parquet", "data/raw/taxi_zone_lookup.csv"):
        with (ROOT / relative).open("rb") as stream:
            source_hashes.append({"path": relative, "sha256": hashlib.file_digest(stream, "sha256").hexdigest()})
    report = {"result": "passed", "verified_at_utc": datetime.now(timezone.utc).isoformat(),
              "command": ".venv/Scripts/python.exe infra/docker/verify_phase_b.py", "images": images,
              "before": before, "after_migrations": after, "after_restart": persisted,
              "linux_probe": probe_result, "loopback_only": True, "compose_config": "passed",
              "compose_migrator": "passed", "restart_persistence": "passed", "rendered_migrations": manifest,
              "fresh_database": fresh_database, "fresh_migrations": "passed",
              "original_source_sha256": source_hashes, "secrets_logged": False,
              "api_worker_started": False, "api_worker_startup_tasks": ["T-025", "T-029"]}
    (OUT / "adoption.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"warehouse_preserved": True, "gold_rows": persisted["gold.fact_trip"], "linux_odbc": "passed", "compose": "passed", "restart_persistence": "passed"}))


if __name__ == "__main__":
    main()
