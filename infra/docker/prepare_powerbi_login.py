"""Create/verify a dedicated read-only Power BI login; secrets stay in .env."""

from datetime import datetime, timezone
import json
import re
import secrets

from dotenv import dotenv_values, set_key
import pyodbc

from sql_support import ROOT, connect_database


def main():
    env=ROOT/'.env'
    config=dotenv_values(env)
    username=config.get('SQLSERVER_POWERBI_USER') or 'transit_powerbi'
    password=config.get('SQLSERVER_POWERBI_PASSWORD')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}',username) or username.lower()=='sa':
        raise ValueError('Invalid non-admin Power BI login.')
    admin=connect_database('master',bootstrap=True)
    try:
        cursor=admin.cursor()
        exists=cursor.execute('SELECT 1 FROM sys.server_principals WHERE name=?',username).fetchone() is not None
        if exists and not password:
            raise ValueError('Existing login has no local credential; refusing to reset it implicitly.')
        if not exists:
            password=password or ('Pb9!'+secrets.token_urlsafe(24))
            literal=password.replace("'","''")
            cursor.execute(f"CREATE LOGIN [{username}] WITH PASSWORD=N'{literal}', DEFAULT_DATABASE=[TransitBI], CHECK_POLICY=ON")
            set_key(str(env),'SQLSERVER_POWERBI_USER',username,quote_mode='always')
            set_key(str(env),'SQLSERVER_POWERBI_PASSWORD',password,quote_mode='always')
    finally:
        admin.close()
    objects=['gold.fact_trip','gold.dim_date','gold.dim_time','gold.dim_zone','gold.dim_vendor','gold.dim_payment','gold.dim_rate',
             'gold.v_daily_kpi','gold.v_hourly_zone','gold.v_routes','audit.v_reconciliation']
    admin=connect_database(bootstrap=True)
    try:
        cursor=admin.cursor()
        if cursor.execute('SELECT USER_ID(?)',username).fetchone()[0] is None:
            cursor.execute(f'CREATE USER [{username}] FOR LOGIN [{username}] WITH DEFAULT_SCHEMA=[gold]')
        cursor.execute("IF DATABASE_PRINCIPAL_ID(N'transit_powerbi_reader') IS NULL CREATE ROLE [transit_powerbi_reader] AUTHORIZATION [dbo]")
        if cursor.execute("SELECT IS_ROLEMEMBER(N'transit_powerbi_reader',?)",username).fetchone()[0]!=1:
            cursor.execute(f'ALTER ROLE [transit_powerbi_reader] ADD MEMBER [{username}]')
        for name in objects:
            cursor.execute(f'GRANT SELECT ON OBJECT::{name} TO [transit_powerbi_reader]')
    finally:
        admin.close()
    def quote(value):
        return '{'+str(value).replace('}','}}')+'}'
    parts={'DRIVER':config['SQL_DRIVER'],'SERVER':config['SQL_SERVER'],'DATABASE':'TransitBI','UID':username,'PWD':password}
    connection_string=';'.join(f'{key}={quote(value)}' for key,value in parts.items())+';Encrypt=yes;TrustServerCertificate='+config['SQL_TRUST_CERT']+';'
    connection=pyodbc.connect(connection_string,autocommit=True,timeout=15)
    try:
        cursor=connection.cursor()
        for name in objects:
            cursor.execute(f'SELECT TOP(1) * FROM {name}').fetchone()
        permissions=cursor.execute(
            "SELECT IS_SRVROLEMEMBER('sysadmin'),IS_ROLEMEMBER('db_owner'),"
            "HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','INSERT'),HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','UPDATE'),"
            "HAS_PERMS_BY_NAME('gold.fact_trip','OBJECT','DELETE'),HAS_PERMS_BY_NAME('gold.usp_build','OBJECT','EXECUTE'),"
            "HAS_PERMS_BY_NAME(DB_NAME(),'DATABASE','CREATE TABLE')"
        ).fetchone()
        if any(value!=0 for value in permissions):
            raise AssertionError('Power BI login has unexpected write/admin/ETL permissions.')
        count=cursor.execute('SELECT COUNT_BIG(*) FROM gold.fact_trip').fetchone()[0]
    finally:
        connection.close()
    result={'verified_at_utc':datetime.now(timezone.utc).isoformat(),'server':config['SQL_SERVER'],'database':'TransitBI',
            'login':username,'authentication':'SQL Server / Database','role':'transit_powerbi_reader',
            'readable_objects':objects,'gold_rows_visible':count,'write_admin_and_etl_permissions':False,
            'credential_saved_to':'.env:SQLSERVER_POWERBI_PASSWORD','password_printed':False,
            'powerbi_desktop_native_connector_tested':False}
    path=ROOT/'docs/environment/powerbi-connection.json'
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':
    main()
