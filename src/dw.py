"""TRANSIT BI | CLI local: inicializar, cargar Bronze, construir Silver/Gold y validar.
Ejecutar desde la raíz del proyecto con Python 3.11+ y ODBC Driver 18 instalado.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import math
import os
from pathlib import Path
import re
from datetime import date
from urllib.request import urlretrieve

import pyodbc
import pyarrow.parquet as pq
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / '.env')
COLUMNS = [
    'VendorID', 'tpep_pickup_datetime', 'tpep_dropoff_datetime', 'passenger_count',
    'trip_distance', 'RatecodeID', 'store_and_fwd_flag', 'PULocationID',
    'DOLocationID', 'payment_type', 'fare_amount', 'extra', 'mta_tax', 'tip_amount',
    'tolls_amount', 'improvement_surcharge', 'total_amount', 'congestion_surcharge', 'Airport_fee',
]
ZONE_URL = 'https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv'


def connect(database='TransitBI', *, autocommit=False):
    """No se imprimen credenciales. TrustServerCertificate=yes solo para laboratorio local."""
    def quote(value):
        return '{' + str(value).replace('}', '}}') + '}'
    server = os.environ.get('SQL_SERVER', 'localhost,1433')
    trust = os.environ.get('SQL_TRUST_CERT', 'no').lower()
    if trust not in ('yes', 'no'):
        raise ValueError('SQL_TRUST_CERT debe ser yes o no')
    parts = [f'DRIVER={quote(os.getenv("SQL_DRIVER", "ODBC Driver 18 for SQL Server"))}',
             f'SERVER={quote(server)}', f'DATABASE={quote(database)}',
             'Encrypt=yes', f'TrustServerCertificate={trust}']
    if os.getenv('SQL_AUTH', 'sql').lower() == 'windows':
        parts.append('Trusted_Connection=yes')
    else:
        parts += [f'UID={quote(os.environ["SQL_USER"])}', f'PWD={quote(os.environ["SQL_PASSWORD"])}']
    return pyodbc.connect(';'.join(parts)+';', timeout=15, autocommit=autocommit)


def run_script(filename, database='TransitBI'):
    """GO es separador del cliente SQL, no una instrucción T-SQL."""
    sql = (ROOT / 'sql' / filename).read_text(encoding='utf-8')
    with connect(database, autocommit=True) as conn:
        cur = conn.cursor()
        for batch in re.split(r'^\s*GO\s*$', sql, flags=re.I | re.M):
            if not batch.strip():
                continue
            cur.execute(batch)
            while True:
                if cur.description:
                    print(' | '.join(col[0] for col in cur.description))
                    for row in cur:
                        print(' | '.join(str(v) for v in row))
                if not cur.nextset():
                    break
    print(f'OK: {filename}')


def init():
    """DDL idempotente para instalación inicial. Cambios futuros requieren migraciones."""
    run_script('00_database.sql', 'master')
    for name in ('01_bronze.sql', '02_silver.sql', '03_gold.sql', '04_views.sql'):
        run_script(name)


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def load_parquet(path: Path, month: date, batch_size: int):
    """Ingesta atómica por archivo: todo o nada. Reejecutar el mismo hash no duplica filas."""
    if month.day != 1 or batch_size < 1:
        raise ValueError('Use el primer día del mes y un batch_size positivo.')
    parquet = pq.ParquetFile(path)
    if set(parquet.schema_arrow.names) != set(COLUMNS) or len(parquet.schema_arrow.names) != len(COLUMNS):
        raise ValueError(f'Esquema inesperado: {parquet.schema_arrow.names}. Revisar antes de cargar.')
    expected = parquet.metadata.num_rows
    if expected <= 0:
        raise ValueError('Parquet vacío.')
    fingerprint = sha256(path)
    print(f'{path.name}: {expected:,} registros; SHA-256={fingerprint}')
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute('SET XACT_ABORT ON;')
        # Serializar cargas concurrentes del mismo mes mediante bloqueo de rango.
        cur.execute('SELECT file_id,sha256,loaded_rows,expected_rows FROM audit.ingestion_file WITH (UPDLOCK,HOLDLOCK) WHERE source_month=?', month)
        existing = cur.fetchone()
        if existing:
            if existing.sha256 == fingerprint and existing.loaded_rows == existing.expected_rows == expected:
                print(f'Ya cargado: file_id={existing.file_id}. No se insertó nada.')
                conn.commit()
                return existing.file_id
            raise ValueError('Ya existe otro archivo para este mes. No se sustituye automáticamente.')
        cur.execute('INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows) OUTPUT INSERTED.file_id VALUES (?,?,?,?)', path.name, fingerprint, month, expected)
        file_id = int(cur.fetchone()[0])
        sql = 'INSERT bronze.yellow_trip_raw(file_id,source_row,' + ','.join('['+c+']' for c in COLUMNS) + ') VALUES (' + ','.join('?' for _ in range(len(COLUMNS)+2)) + ')'
        # fast_executemany usa parámetros, no genera millones de sentencias individuales.
        cur.fast_executemany = True
        offset = 0
        for batch in parquet.iter_batches(batch_size=batch_size, columns=COLUMNS):
            # Seleccionar por nombre incluso si el orden del Parquet cambia.
            values = [batch.column(batch.schema.get_field_index(c)).to_pylist() for c in COLUMNS]
            rows = []
            for i, row in enumerate(zip(*values), start=offset+1):
                # SQL Server FLOAT no admite IEEE NaN/Inf. Fallar explícitamente, sin alterar el dato.
                if any(isinstance(v, float) and not math.isfinite(v) for v in row):
                    raise ValueError(f'NaN/Inf no representable en SQL Server, fila {i}.')
                rows.append((file_id, i, *row))
            cur.executemany(sql, rows)
            offset += len(rows)
            if offset % (batch_size * 10) == 0 or offset == expected:
                print(f'Bronze: {offset:,}/{expected:,} (pendiente de commit)')
        cur.fast_executemany = False
        actual = cur.execute('SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw WHERE file_id=?', file_id).fetchone()[0]
        if actual != expected or offset != expected or sha256(path) != fingerprint:
            raise RuntimeError('Conteo o hash cambió durante la carga. Se revierte todo.')
        cur.execute('UPDATE audit.ingestion_file SET loaded_rows=?,loaded_at_utc=SYSUTCDATETIME() WHERE file_id=?', actual, file_id)
        cur.execute("INSERT audit.etl_run(file_id,layer,processed_rows) VALUES (?,'bronze',?)", file_id, actual)
        conn.commit()
        print(f'Bronze confirmado. file_id={file_id}; filas={actual:,}')
        return file_id
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def load_zones(path: Path):
    """Catálogo oficial. Validar estructura y unicidad antes de reemplazar Bronze."""
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        required = {'LocationID', 'Borough', 'Zone', 'service_zone'}
        if not required.issubset(reader.fieldnames or []):
            raise ValueError('CSV de zonas con encabezados inesperados.')
        rows = [(int(r['LocationID']), r['Borough'] or None, r['Zone'] or None, r['service_zone'] or None) for r in reader]
    if not rows or len({r[0] for r in rows}) != len(rows) or any(r[0]<=0 for r in rows):
        raise ValueError('Catálogo vacío, con duplicados o códigos inválidos.')
    conn = connect()
    try:
        cur = conn.cursor()
        cur.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource=N'TransitBI_transform',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=60000; IF @r<0 THROW 50030,'No se obtuvo bloqueo.',1;")
        cur.execute('DELETE FROM bronze.taxi_zone_raw')
        cur.executemany('INSERT bronze.taxi_zone_raw(LocationID,Borough,Zone,service_zone) VALUES (?,?,?,?)', rows)
        conn.commit()
        print(f'Catálogo cargado: {len(rows)} zonas. Ejecutar Gold para propagar cambios.')
    except BaseException:
        conn.rollback()
        raise
    finally:
        conn.close()


def build(layer, file_id):
    """Los procedimientos almacenados controlan su propia transacción."""
    if layer not in ('silver', 'gold'):
        raise ValueError('Capa inválida')
    with connect(autocommit=True) as conn:
        cur = conn.cursor()
        cur.execute(f'EXEC {layer}.usp_build @file_id=?', file_id)
        while cur.nextset():
            pass
    print(f'{layer} confirmado: file_id={file_id}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('init')
    p = commands.add_parser('load')
    p.add_argument('path', type=Path)
    p.add_argument('--month', type=date.fromisoformat, required=True)
    p.add_argument('--batch-size', type=int, default=10000)
    p = commands.add_parser('zones')
    p.add_argument('path', type=Path, nargs='?', default=ROOT/'data'/'raw'/'taxi_zone_lookup.csv')
    p.add_argument('--download', action='store_true')
    for layer in ('silver', 'gold'):
        p = commands.add_parser(layer)
        p.add_argument('--file-id', type=int, required=True)
    commands.add_parser('validate')
    args = parser.parse_args()
    if args.command == 'init':
        init()
    elif args.command == 'load':
        load_parquet(args.path, args.month, args.batch_size)
    elif args.command == 'zones':
        if args.download:
            args.path.parent.mkdir(parents=True, exist_ok=True)
            urlretrieve(ZONE_URL, args.path)
        load_zones(args.path)
    elif args.command == 'validate':
        run_script('05_validate.sql')
    else:
        build(args.command, args.file_id)

if __name__ == '__main__':
    main()
