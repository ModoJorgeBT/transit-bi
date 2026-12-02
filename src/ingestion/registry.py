"""T-032: source identity, period conflict and versioned manifest, with SQL locking."""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import uuid
import re

from ingestion.contracts import MANIFEST_VERSION, VERSION, validate_manifest, validate_parquet
from ingestion.periods import validate_period,trip_url


class SourceConflict(ValueError):
    code = "source_period_conflict"
    status_code = 409


def inspect_source(path, *, period='2024-01',official=False, acquired_at=None):
    validate_period(period)
    path = Path(path)
    encoded=re.match(r'^yellow_tripdata_([0-9]{4}-[0-9]{2})(?:\.official\.[0-9a-f]+)?\.parquet$',path.name)
    if encoded and encoded[1]!=period:
        raise ValueError('source_filename_period_mismatch')
    details = validate_parquet(path,period=period)
    with path.open("rb") as stream:
        digest = hashlib.file_digest(stream,"sha256").hexdigest()
    manifest = {"manifest_version":MANIFEST_VERSION,"data_contract_version":VERSION,"spec_version":"5.0.0",
                "source_file_id":str(uuid.uuid4()),"source_type":"yellow_trips","service":"yellow","period":period,
                "file_name":path.name,"source_mode":"official" if official else "local",
                "provenance":"official_download" if official else "local_unverified","source_url":trip_url(period) if official else None,
                "bytes":path.stat().st_size,"sha256":digest,"acquired_at_utc":acquired_at or datetime.now(timezone.utc).isoformat().replace("+00:00","Z"),
                "expected_rows":details["rows"],"physical_schema":details["physical_schema"]}
    if period!='2024-01':
        manifest.update(manifest_version='source-manifest-v2',spec_version='5.2.0')
    return validate_manifest(manifest)


def register(connection, manifest, *, manifest_dir=None):
    validate_manifest(manifest)
    cursor = connection.cursor()
    try:
        cursor.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource='TransitBI_source_registry',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=15000; IF @r<0 THROW 50200,'source_registry_lock',1;")
        existing = cursor.execute("SELECT source_file_id,source_type,service,period FROM ops.SourceFile WHERE sha256=?",manifest["sha256"]).fetchone()
        if existing:
            if existing[1]!=manifest['source_type'] or existing[2]!=manifest['service'] or (manifest['source_type']=='yellow_trips' and existing[3].isoformat()!=manifest['period']+'-01'):
                raise SourceConflict('source_hash_period_conflict')
            source_id, reused = str(uuid.UUID(str(existing[0]))), True
        else:
            if cursor.execute("SELECT 1 FROM ops.SourceFile WHERE source_type=? AND service=? AND period=?",manifest["source_type"],manifest["service"],manifest["period"]+"-01").fetchone():
                raise SourceConflict("source_period_conflict")
            source_id, reused = manifest["source_file_id"], False
            cursor.execute("""INSERT ops.SourceFile(source_file_id,source_type,service,period,file_name,source_mode,provenance,source_url,bytes,sha256,acquired_at_utc,physical_schema,expected_rows,contract_version)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",source_id,manifest["source_type"],manifest["service"],manifest["period"]+"-01",manifest["file_name"],manifest["source_mode"],manifest["provenance"],manifest["source_url"],manifest["bytes"],manifest["sha256"],datetime.fromisoformat(manifest["acquired_at_utc"]).replace(tzinfo=None),json.dumps(manifest["physical_schema"]),manifest["expected_rows"],manifest["data_contract_version"])
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    if manifest_dir:
        root = Path(manifest_dir)
        root.mkdir(parents=True,exist_ok=True)
        target = root / f"{source_id}.json"
        if not target.exists():
            with target.open("x",encoding="utf-8") as stream:
                json.dump(manifest | {"source_file_id":source_id},stream,indent=2)
    return {"source_file_id":source_id,"reused":reused}
