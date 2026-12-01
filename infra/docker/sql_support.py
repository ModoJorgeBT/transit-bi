"""Explicit local SQL bootstrap helpers; no connection on import."""

from pathlib import Path
import re

from dotenv import dotenv_values
import pyodbc

ROOT = Path(__file__).resolve().parents[2]


def connect_database(database="TransitBI", *, bootstrap=False):
    config = dotenv_values(ROOT / ".env")
    if not config.get("SQL_SERVER", "").startswith(("127.0.0.1,", "localhost,")):
        raise ValueError("This helper only supports the local project server.")
    parts = {
        "DRIVER": config["SQL_DRIVER"], "SERVER": config["SQL_SERVER"],
        "DATABASE": database,
        "UID": "sa" if bootstrap else config["SQL_USER"],
        "PWD": config["MSSQL_SA_PASSWORD"] if bootstrap else config["SQL_PASSWORD"],
    }
    quoted = [f"{key}={{" + str(value).replace("}", "}}") + "}" for key, value in parts.items()]
    connection_string = ";".join(quoted) + ";Encrypt=yes;TrustServerCertificate=" + config["SQL_TRUST_CERT"] + ";"
    return pyodbc.connect(connection_string, autocommit=True, timeout=15)


def execute_batches(connection, sql):
    batches = [batch for batch in re.split(r"^\s*GO\s*$", sql, flags=re.I | re.M) if batch.strip()]
    cursor = connection.cursor()
    for batch in batches:
        cursor.execute(batch)
        while cursor.nextset():
            pass
    return len(batches)


def grant_silver_access(connection):
    config = dotenv_values(ROOT / ".env")
    username = config["SQL_USER"]
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", username) or username.lower() == "sa":
        raise ValueError("Invalid non-admin project login.")
    cursor = connection.cursor()
    if cursor.execute("SELECT USER_ID(?)", username).fetchone()[0] is None:
        cursor.execute(f"CREATE USER [{username}] FOR LOGIN [{username}]")
    cursor.execute("IF DATABASE_PRINCIPAL_ID(N'transit_silver_transformer') IS NULL CREATE ROLE [transit_silver_transformer] AUTHORIZATION [dbo]")
    if cursor.execute("SELECT IS_ROLEMEMBER(N'transit_silver_transformer',?)", username).fetchone()[0] != 1:
        cursor.execute(f"ALTER ROLE [transit_silver_transformer] ADD MEMBER [{username}]")
    cursor.execute("GRANT EXECUTE ON OBJECT::silver.usp_build TO [transit_silver_transformer]")
    for name in ("yellow_trip", "v_trip_rejected", "v_quality_summary", "v_quality_rule_counts"):
        cursor.execute(f"GRANT SELECT ON OBJECT::silver.[{name}] TO [transit_silver_transformer]")

