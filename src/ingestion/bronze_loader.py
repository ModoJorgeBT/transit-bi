"""T-033/T-034: bounded, checkpointed UUID/legacy Bronze bridge; no row deletion."""

import json
import hashlib
import math

import pyarrow.parquet as pq

from data_quality.duplicates import record_hash
from transformation.canonical import canonicalize

COLUMNS = ["VendorID","tpep_pickup_datetime","tpep_dropoff_datetime","passenger_count","trip_distance","RatecodeID","store_and_fwd_flag","PULocationID","DOLocationID","payment_type","fare_amount","extra","mta_tax","tip_amount","tolls_amount","improvement_surcharge","total_amount","congestion_surcharge","Airport_fee"]
ALIASES = {"VendorID":"vendor_id","tpep_pickup_datetime":"pickup_at","tpep_dropoff_datetime":"dropoff_at","RatecodeID":"rate_code","PULocationID":"pickup_zone_id","DOLocationID":"dropoff_zone_id","trip_distance":"distance_miles","Airport_fee":"airport_fee"}


def rows_from_batch(batch):
    if any(str(field.type)=='timestamp[ns]' for field in batch.schema):
        # Preserve exact ns ticks regardless of whether pandas happens to be
        # installed. This also keeps content hashes identical across runtimes.
        rows=[]
        for index in range(batch.num_rows):
            row={}
            for name,column in zip(batch.schema.names,batch.columns,strict=True):
                scalar=column[index]
                if str(column.type)=='timestamp[ns]':
                    row[name]=f"unrepresentable:{scalar.cast('int64').as_py()}:timestamp[ns]" if scalar.is_valid else None
                else:
                    try:
                        row[name]=scalar.as_py()
                    except (OverflowError,ValueError):
                        row[name]=f"unrepresentable:{scalar.cast('int64').as_py()}:{column.type}"
            rows.append(row)
        return rows
    try:
        return batch.to_pylist()
    except (OverflowError,ValueError):
        rows = []
        for index in range(batch.num_rows):
            row = {}
            for name, column in zip(batch.schema.names,batch.columns,strict=True):
                scalar = column[index]
                try:
                    row[name] = scalar.as_py()
                except (OverflowError,ValueError):
                    row[name] = f"unrepresentable:{scalar.cast('int64').as_py()}:{column.type}"
            rows.append(row)
        return rows


def sql_values(source):
    typed = canonicalize(source)
    values = []
    for name in COLUMNS:
        value = source.get(name)
        canonical = ALIASES.get(name,name)
        if name in {"VendorID","passenger_count","RatecodeID","PULocationID","DOLocationID","payment_type","tpep_pickup_datetime","tpep_dropoff_datetime"}:
            value = typed[canonical]
        elif name == "store_and_fwd_flag":
            value = value if isinstance(value,str) and len(value)<=20 else None
        elif value is not None:
            value = float(value)
            if not math.isfinite(value):
                value = None
        values.append(value)
    return values


def load(connection, path, source_id, *, batch_rows=10000, fail_after_batches=None):
    if not 1 <= batch_rows <= 50000:
        raise ValueError("Invalid batch size")
    cursor = connection.cursor()
    lock = "bronze:"+str(source_id)
    cursor.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource=?,@LockMode='Exclusive',@LockOwner='Session',@LockTimeout=15000; IF @r<0 THROW 50201,'loader_lock',1;",lock)
    connection.commit()
    try:
        source = cursor.execute("SELECT sha256,expected_rows,period,file_name FROM ops.SourceFile WHERE source_file_id=?",source_id).fetchone()
        if not source:
            raise ValueError("Unregistered source")
        with open(path,'rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=source[0]:
                raise ValueError("source_hash_changed")
        mapping = cursor.execute("SELECT file_id FROM ops.SourceLegacyMap WHERE source_file_id=?",source_id).fetchone()
        if not mapping:
            existing = cursor.execute("SELECT file_id FROM audit.ingestion_file WHERE sha256=?",source[0]).fetchone()
            if existing:
                file_id = existing[0]
            else:
                cursor.execute("INSERT audit.ingestion_file(file_name,sha256,source_month,expected_rows) OUTPUT inserted.file_id VALUES(?,?,?,?)",source[3],source[0],source[2],source[1])
                file_id = cursor.fetchone()[0]
            cursor.execute("INSERT ops.SourceLegacyMap VALUES(?,?)",source_id,file_id)
            cursor.execute("INSERT ops.LoadCheckpoint(source_file_id) VALUES(?)",source_id)
            connection.commit()
        else:
            file_id = mapping[0]
        last = cursor.execute("SELECT last_source_row FROM ops.LoadCheckpoint WHERE source_file_id=?",source_id).fetchone()[0]
        legacy_count = cursor.execute("SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw WHERE file_id=?",file_id).fetchone()[0]
        adopt_legacy = legacy_count == source[1]
        offset, batches, maximum = 0, 0, 0
        with pq.ParquetFile(path) as parquet:
            for batch in parquet.iter_batches(batch_size=batch_rows):
                previous = offset
                offset += batch.num_rows
                if offset <= last:
                    continue
                maximum = max(maximum,batch.num_rows)
                rows = rows_from_batch(batch)
                uuid_rows, legacy_rows, exceptions = [], [], []
                for number, original in enumerate(rows,previous+1):
                    if number <= last:
                        continue
                    values = sql_values(original)
                    digest = record_hash(original)
                    uuid_rows.append((source_id,number,*values,digest))
                    legacy_rows.append((file_id,number,*values))
                    if any(original.get(name) is not None and value is None for name,value in zip(COLUMNS,values,strict=True)):
                        safe = {key:(str(value) if isinstance(value,float) and not math.isfinite(value) else value) for key,value in original.items()}
                        exceptions.append((source_id,number,json.dumps(safe,default=str,allow_nan=False)))
                writer = connection.cursor()
                writer.fast_executemany = True
                writer.executemany(f"INSERT bronze.YellowTripRaw(source_file_id,source_row_number,{','.join('['+x+']' for x in COLUMNS)},record_hash) VALUES({','.join('?' for _ in range(22))})",uuid_rows)
                if not adopt_legacy:
                    writer.executemany(f"INSERT bronze.yellow_trip_raw(file_id,source_row,{','.join('['+x+']' for x in COLUMNS)}) VALUES({','.join('?' for _ in range(21))})",legacy_rows)
                if exceptions:
                    writer.executemany("INSERT bronze.SourceException VALUES(?,?,?)",exceptions)
                cursor.execute("UPDATE ops.LoadCheckpoint SET last_source_row=?,updated_at_utc=SYSUTCDATETIME() WHERE source_file_id=?",offset,source_id)
                connection.commit()
                batches += 1
                if fail_after_batches is not None and batches == fail_after_batches:
                    raise RuntimeError("synthetic_checkpoint_interruption")
        count = cursor.execute("SELECT COUNT_BIG(*) FROM bronze.YellowTripRaw WHERE source_file_id=?",source_id).fetchone()[0]
        if count != source[1] or offset != source[1]:
            raise ValueError("Bronze row count mismatch")
        with open(path,'rb') as stream:
            if hashlib.file_digest(stream,'sha256').hexdigest()!=source[0]:
                raise ValueError("source_hash_changed")
        cursor.execute("UPDATE audit.ingestion_file SET loaded_rows=? WHERE file_id=?",count,file_id)
        connection.commit()
        return {"file_id":file_id,"rows":count,"maximum_batch_rows":maximum,"batches":batches,"resumed_from":last}
    except Exception:
        connection.rollback()
        raise
    finally:
        cursor.execute("EXEC sys.sp_releaseapplock @Resource=?,@LockOwner='Session'",lock)
        connection.commit()


def load_zones(connection, manifest, rows):
    """Append-only versioned catalog; caller supplies a validated T-009 manifest."""
    cursor = connection.cursor()
    version = "zones-sha256-"+manifest["sha256"]
    for row in rows:
        cursor.execute("IF NOT EXISTS(SELECT 1 FROM bronze.ZoneRaw WHERE catalog_version=? AND LocationID=?) INSERT bronze.ZoneRaw(catalog_version,source_file_id,LocationID,Borough,Zone,service_zone) VALUES(?,?,?,?,?,?)",version,row["LocationID"],version,manifest["source_file_id"],row["LocationID"],row["Borough"],row["Zone"],row["service_zone"])
        cursor.execute("IF NOT EXISTS(SELECT 1 FROM bronze.taxi_zone_raw WHERE LocationID=?) INSERT bronze.taxi_zone_raw VALUES(?,?,?,?)",row["LocationID"],row["LocationID"],row["Borough"],row["Zone"],row["service_zone"])
    connection.commit()
    return version
