"""Apply the complete original Gold DDL and seed the local zone catalog safely."""

import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

from dotenv import dotenv_values

from sql_support import ROOT, connect_database, execute_batches


DIMENSIONS = ('dim_date','dim_time','dim_zone','dim_vendor','dim_payment','dim_rate')


def grant_gold_access(connection):
    username = dotenv_values(ROOT / '.env')['SQL_USER']
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,63}', username) or username.lower() == 'sa':
        raise ValueError('Invalid non-admin project login.')
    cursor = connection.cursor()
    if cursor.execute('SELECT USER_ID(?)',username).fetchone()[0] is None:
        cursor.execute(f'CREATE USER [{username}] FOR LOGIN [{username}]')
    cursor.execute("IF DATABASE_PRINCIPAL_ID(N'transit_gold_builder') IS NULL CREATE ROLE [transit_gold_builder] AUTHORIZATION [dbo]")
    if cursor.execute("SELECT IS_ROLEMEMBER(N'transit_gold_builder',?)",username).fetchone()[0] != 1:
        cursor.execute(f'ALTER ROLE [transit_gold_builder] ADD MEMBER [{username}]')
    cursor.execute('GRANT EXECUTE ON OBJECT::gold.usp_build TO [transit_gold_builder]')
    for name in ('fact_trip', *DIMENSIONS):
        cursor.execute(f'GRANT SELECT ON OBJECT::gold.[{name}] TO [transit_gold_builder]')
    cursor.execute('GRANT SELECT, INSERT ON OBJECT::bronze.taxi_zone_raw TO [transit_gold_builder]')


def load_catalog(connection, path):
    """Append missing IDs; never delete or overwrite an existing raw zone."""
    with Path(path).open(encoding='utf-8-sig',newline='') as stream:
        reader=csv.DictReader(stream)
        if not {'LocationID','Borough','Zone','service_zone'}.issubset(reader.fieldnames or []):
            raise ValueError('Invalid zone headers.')
        rows=[(int(row['LocationID']),row['Borough'] or None,row['Zone'] or None,row['service_zone'] or None) for row in reader]
    if not rows or len({row[0] for row in rows}) != len(rows) or any(row[0] <= 0 for row in rows):
        raise ValueError('Empty, duplicate or invalid zone IDs.')
    cursor=connection.cursor()
    cursor.execute('BEGIN TRANSACTION')
    try:
        cursor.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource=N'TransitBI_transform',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=60000; IF @r<0 THROW 50030,'No se obtuvo bloqueo de catalogo.',1;")
        existing={row[0]:tuple(row) for row in cursor.execute('SELECT LocationID,Borough,Zone,service_zone FROM bronze.taxi_zone_raw').fetchall()}
        if any(row[0] in existing and existing[row[0]] != row for row in rows):
            raise ValueError('Existing raw catalog differs; version it explicitly rather than overwriting.')
        missing=[row for row in rows if row[0] not in existing]
        if missing:
            cursor.executemany('INSERT bronze.taxi_zone_raw(LocationID,Borough,Zone,service_zone) VALUES (?,?,?,?)',missing)
        cursor.execute('COMMIT')
    except BaseException:
        cursor.execute('IF @@TRANCOUNT>0 ROLLBACK')
        raise
    return {'csv_rows':len(rows),'inserted_rows':len(missing),'existing_rows_preserved':len(existing)}


def main():
    script=ROOT/'sql/03_gold.sql'
    manifest=json.loads((ROOT/'docs/imports/TRANSIT_BI_DataWarehouse/manifest.json').read_text(encoding='utf-8'))
    expected=next(entry['sha256'] for entry in manifest['archive_entries'] if entry['entry']=='sql/03_gold.sql')
    fingerprint=hashlib.sha256(script.read_bytes()).hexdigest()
    if fingerprint != expected:
        raise ValueError('Gold SQL is not the complete original ZIP file.')
    catalog=ROOT/'data/raw/taxi_zone_lookup.csv'
    catalog_hash=hashlib.sha256(catalog.read_bytes()).hexdigest()
    if catalog_hash != manifest['additional_catalog']['sha256']:
        raise ValueError('The local catalog differs from the recorded official acquisition.')
    admin=connect_database(bootstrap=True)
    try:
        before=tuple(admin.cursor().execute('SELECT (SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw),(SELECT COUNT_BIG(*) FROM silver.yellow_trip)').fetchone())
        batches=execute_batches(admin,script.read_text(encoding='utf-8'))
        grant_gold_access(admin)
    finally:
        admin.close()
    app=connect_database()
    try:
        seeded=load_catalog(app,catalog)
        after=tuple(app.cursor().execute('SELECT (SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw),(SELECT COUNT_BIG(*) FROM silver.yellow_trip)').fetchone())
        if before != after:
            raise AssertionError('Bronze/Silver trip counts changed during Gold setup.')
    finally:
        app.close()
    result={
        'applied_at_utc':datetime.now(timezone.utc).isoformat(),'script':'sql/03_gold.sql',
        'script_sha256':fingerprint,'original_zip_script_unchanged':True,'batches_executed':batches,
        'physical_dimensions':list(DIMENSIONS),'unknown_key':-1,
        'catalog_sha256':catalog_hash,**seeded,
        'bronze_rows_preserved':after[0],'silver_rows_preserved':after[1],
        'role':'transit_gold_builder','application_admin_rights_granted':False,
        'views_04_or_validation_05_executed':False,
    }
    target=ROOT/'docs/evidence/gold/bootstrap.json'
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result),flush=True)


if __name__ == '__main__':
    main()
