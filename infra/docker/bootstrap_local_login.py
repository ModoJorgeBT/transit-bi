"""Prepare a non-admin local login and verify connectivity; never create DW objects.

Run explicitly with the project's virtual environment. Secrets stay in .env.
"""

from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

from dotenv import dotenv_values
import pyodbc

ROOT = Path(__file__).resolve().parents[2]


def odbc_quote(value: str) -> str:
    return "{" + value.replace("}", "}}") + "}"


def main() -> int:
    config = dotenv_values(ROOT / ".env")
    username = config.get("SQL_USER", "")
    password = config.get("SQL_PASSWORD", "")
    admin_password = config.get("MSSQL_SA_PASSWORD", "")
    server = config.get("SQL_SERVER", "")
    driver = config.get("SQL_DRIVER", "ODBC Driver 18 for SQL Server")
    trust = config.get("SQL_TRUST_CERT", "no")
    if (
        not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,63}", username or "")
        or username.lower() == "sa"
        or not password
        or not admin_password
        or not server.startswith(("127.0.0.1,", "localhost,"))
        or trust not in ("yes", "no")
    ):
        print("Invalid local settings or missing credentials; no secret values shown.")
        return 1

    def connect(user: str, secret: str):
        parts = {
            "DRIVER": driver,
            "SERVER": server,
            "DATABASE": "master",
            "UID": user,
            "PWD": secret,
        }
        connection_string = ";".join(
            f"{key}={odbc_quote(value)}" for key, value in parts.items()
        )
        connection_string += f";Encrypt=yes;TrustServerCertificate={trust};"
        return pyodbc.connect(connection_string, timeout=10, autocommit=True)

    try:
        admin = connect("sa", admin_password)
        try:
            cursor = admin.cursor()
            exists = cursor.execute(
                "SELECT 1 FROM sys.server_principals WHERE name = ?", username
            ).fetchone()
            if exists is None:
                # SQL Server does not parameterize the password in CREATE LOGIN.
                # The identifier is allowlisted above and the literal is escaped.
                password_literal = password.replace("'", "''")
                cursor.execute(
                    f"CREATE LOGIN [{username}] WITH PASSWORD = N'{password_literal}', "
                    "CHECK_POLICY = ON, DEFAULT_DATABASE = [master];"
                )
        finally:
            admin.close()

        app = connect(username, password)
        try:
            cursor = app.cursor()
            row = cursor.execute(
                "SELECT CONVERT(nvarchar(128), SERVERPROPERTY('ProductVersion')), "
                "CONVERT(nvarchar(128), SERVERPROPERTY('Edition')), "
                "IS_SRVROLEMEMBER('sysadmin'), DB_NAME(), "
                "HAS_PERMS_BY_NAME(NULL, NULL, 'CREATE ANY DATABASE')"
            ).fetchone()
            if row[2] != 0 or row[4] != 0:
                print("Least-privilege checks did not pass; review the login configuration.")
                return 1
            result = {
                "verified_at_utc": datetime.now(timezone.utc).isoformat(),
                "server": server,
                "driver": driver,
                "login": username,
                "product_version": row[0],
                "edition": row[1],
                "is_sysadmin": bool(row[2]),
                "can_create_database": bool(row[4]),
                "database_checked": row[3],
                "encrypt": True,
                "trust_server_certificate_local_only": trust == "yes",
                "dw_initialized": False,
                "trip_data_loaded": False,
            }
        finally:
            app.close()
    except pyodbc.Error as exc:
        state = str(exc.args[0]) if exc.args else "unknown"
        safe_state = state if re.fullmatch(r"[A-Z0-9]{5}", state) else "unknown"
        print(f"SQL connection/setup failed; SQLSTATE={safe_state}. No secrets shown.")
        return 1

    destination = ROOT / "docs" / "environment" / "sql-connection-validation.json"
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
