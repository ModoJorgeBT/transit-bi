"""Apply the original analytical views and grant a SELECT-only role."""

from datetime import datetime, timezone
import hashlib
import json
import re

from dotenv import dotenv_values

from sql_support import ROOT, connect_database, execute_batches

VIEWS=('gold.v_daily_kpi','gold.v_hourly_zone','gold.v_routes','audit.v_reconciliation')


def grant_view_access(connection):
    username=dotenv_values(ROOT/'.env')['SQL_USER']
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}',username) or username.lower()=='sa':
        raise ValueError('Invalid project login.')
    cursor=connection.cursor()
    cursor.execute("IF DATABASE_PRINCIPAL_ID(N'transit_analytics_reader') IS NULL CREATE ROLE [transit_analytics_reader] AUTHORIZATION [dbo]")
    if cursor.execute("SELECT IS_ROLEMEMBER(N'transit_analytics_reader',?)",username).fetchone()[0]!=1:
        cursor.execute(f'ALTER ROLE [transit_analytics_reader] ADD MEMBER [{username}]')
    for view in VIEWS:
        cursor.execute(f'GRANT SELECT ON OBJECT::{view} TO [transit_analytics_reader]')


def main():
    manifest=json.loads((ROOT/'docs/imports/TRANSIT_BI_DataWarehouse/manifest.json').read_text(encoding='utf-8'))
    for filename in ('sql/04_views.sql','sql/05_validate.sql'):
        expected=next(item['sha256'] for item in manifest['archive_entries'] if item['entry']==filename)
        if hashlib.sha256((ROOT/filename).read_bytes()).hexdigest()!=expected:
            raise ValueError(f'Original ZIP script changed: {filename}')
    connection=connect_database(bootstrap=True)
    try:
        batches=execute_batches(connection,(ROOT/'sql/04_views.sql').read_text(encoding='utf-8'))
        grant_view_access(connection)
    finally:
        connection.close()
    result={'applied_at_utc':datetime.now(timezone.utc).isoformat(),'script':'sql/04_views.sql',
            'script_sha256':hashlib.sha256((ROOT/'sql/04_views.sql').read_bytes()).hexdigest(),
            'original_zip_script_unchanged':True,'batches_executed':batches,'views':list(VIEWS),
            'role':'transit_analytics_reader','role_permissions':'SELECT on the four views only',
            'existing_login_retains_other_etl_roles':True,'data_mutated':False}
    path=ROOT/'docs/evidence/views/bootstrap.json'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__=='__main__':
    main()
