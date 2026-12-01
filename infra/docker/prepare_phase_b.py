"""Explicit local provisioning T-012/T-014. Additive, no drops or password output."""

import argparse
from pathlib import Path
import secrets

from dotenv import dotenv_values, set_key

from migrate import identifier
from sql_support import connect_database

ROOT = Path(__file__).resolve().parents[2]
IDENTITIES = {"MIGRATOR": "transit_migrator", "WORKER": "transit_worker", "API": "transit_api"}


def provision(database):
    identifier(database)
    env = ROOT / ".env"
    config = dotenv_values(env)
    for kind, user in IDENTITIES.items():
        user_key, password_key = f"SQLSERVER_{kind}_USER", f"SQLSERVER_{kind}_PASSWORD"
        if config.get(user_key) not in (None, "", user):
            raise ValueError("Unexpected existing service identity")
        if not config.get(user_key):
            set_key(str(env), user_key, user)
        if not config.get(password_key):
            set_key(str(env), password_key, secrets.token_urlsafe(36))
    config = dotenv_values(env)
    with connect_database("master", bootstrap=True) as connection:
        cursor = connection.cursor()
        if not cursor.execute("SELECT DB_ID(?)", database).fetchone()[0]:
            cursor.execute(f"CREATE DATABASE [{database}]")
        for kind, user in IDENTITIES.items():
            if not cursor.execute("SELECT SUSER_ID(?)", user).fetchone()[0]:
                # SQL CREATE LOGIN does not accept a bound password expression.
                # Fixed identifiers and literal escaping; no text/secret is logged.
                password = config[f"SQLSERVER_{kind}_PASSWORD"].replace("'", "''")
                cursor.execute(f"CREATE LOGIN [{user}] WITH PASSWORD=N'{password}', CHECK_POLICY=ON")
    with connect_database(database, bootstrap=True) as connection:
        cursor = connection.cursor()
        for user in IDENTITIES.values():
            if cursor.execute("SELECT USER_ID(?)", user).fetchone()[0] is None:
                cursor.execute(f"CREATE USER [{user}] FOR LOGIN [{user}]")
        if cursor.execute("SELECT IS_ROLEMEMBER('db_owner','transit_migrator')").fetchone()[0] != 1:
            cursor.execute("ALTER ROLE db_owner ADD MEMBER transit_migrator")


def attach_roles(database):
    identifier(database)
    with connect_database(database, bootstrap=True) as connection:
        cursor = connection.cursor()
        for user, role in (("transit_worker", "transit_worker_role"), ("transit_api", "transit_api_role")):
            if cursor.execute("SELECT IS_ROLEMEMBER(?,?)", role, user).fetchone()[0] != 1:
                cursor.execute(f"ALTER ROLE [{role}] ADD MEMBER [{user}]")
        config = dotenv_values(ROOT / ".env")
        powerbi = identifier(config.get("SQLSERVER_POWERBI_USER") or "transit_powerbi")
        if cursor.execute("SELECT SUSER_ID(?)", powerbi).fetchone()[0] is not None:
            if cursor.execute("SELECT USER_ID(?)", powerbi).fetchone()[0] is None:
                cursor.execute(f"CREATE USER [{powerbi}] FOR LOGIN [{powerbi}]")
            if cursor.execute("SELECT IS_ROLEMEMBER('transit_powerbi_role',?)", powerbi).fetchone()[0] != 1:
                cursor.execute(f"ALTER ROLE transit_powerbi_role ADD MEMBER [{powerbi}]")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="TransitBI")
    parser.add_argument("--attach-roles", action="store_true")
    args = parser.parse_args()
    if args.attach_roles:
        attach_roles(args.database)
    else:
        provision(args.database)
    print("Local database identities prepared; secrets remain only in .env")
