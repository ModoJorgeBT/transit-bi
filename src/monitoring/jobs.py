"""T-028/T-029: persistent idempotency, single consumer, bounded lease recovery."""

from datetime import datetime, timedelta, timezone
import hashlib
import json
import uuid


class JobConflict(ValueError):
    code = "idempotency_conflict"
    status_code = 409


def now():
    return datetime.now(timezone.utc).replace(tzinfo=None)


def enqueue(connection, kind, parameters, key):
    if kind not in {"ingestion","analysis","explanation"} or not isinstance(key,str) or not 1<=len(key)<=200:
        raise ValueError("Invalid job contract")
    body = json.dumps(parameters,sort_keys=True,separators=(",",":"),allow_nan=False)
    digest = hashlib.sha256((kind+":"+body).encode()).hexdigest()
    cursor = connection.cursor()
    try:
        cursor.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource='TransitBI_enqueue',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=15000; IF @r<0 THROW 50208,'enqueue_lock',1;")
        row = cursor.execute("SELECT job_id,parameters_hash FROM ops.Job WHERE idempotency_key=?",key).fetchone()
        if row:
            if row[1] != digest:
                raise JobConflict("idempotency_conflict")
            result = str(uuid.UUID(str(row[0])))
        else:
            result = str(uuid.uuid4())
            cursor.execute("INSERT ops.Job(job_id,job_type,parameters,parameters_hash,idempotency_key) VALUES(?,?,?,?,?)",result,kind,body,digest,key)
        connection.commit()
        return result
    except Exception:
        connection.rollback()
        raise


def claim(connection, owner, *, clock=now):
    timestamp = clock()
    cursor = connection.cursor()
    try:
        cursor.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource='TransitBI_claim',@LockMode='Exclusive',@LockOwner='Transaction',@LockTimeout=15000; IF @r<0 THROW 50208,'claim_lock',1;")
        cursor.execute("UPDATE ops.Job SET state=CASE WHEN attempts>=3 THEN 'failed' ELSE 'queued' END,lease_owner=NULL,lease_expires_at_utc=NULL,error_code='lease_expired',finished_at_utc=CASE WHEN attempts>=3 THEN ? ELSE finished_at_utc END WHERE state='running' AND lease_expires_at_utc<=?",timestamp,timestamp)
        cursor.execute("UPDATE ops.Job SET state='queued' WHERE state='retry_wait' AND available_at_utc<=?",timestamp)
        if cursor.execute("SELECT 1 FROM ops.Job WHERE state='running'").fetchone():
            connection.commit()
            return None
        cursor.execute(""";WITH next_job AS(SELECT TOP(1) * FROM ops.Job WITH(UPDLOCK,READPAST,ROWLOCK)
             WHERE state='queued' AND attempts<3 AND available_at_utc<=? ORDER BY created_at_utc,job_id)
             UPDATE next_job SET state='running',attempts=attempts+1,lease_owner=?,lease_expires_at_utc=?,heartbeat_at_utc=?,started_at_utc=COALESCE(started_at_utc,?)
             OUTPUT inserted.job_id,inserted.job_type,inserted.parameters,inserted.attempts;""",timestamp,owner,timestamp+timedelta(seconds=120),timestamp,timestamp)
        row = cursor.fetchone()
        connection.commit()
        return {"job_id":str(uuid.UUID(str(row[0]))),"kind":row[1],"parameters":json.loads(row[2]),"attempts":row[3]} if row else None
    except Exception:
        connection.rollback()
        raise


def heartbeat(connection, job_id, owner, *, clock=now):
    timestamp = clock()
    cursor = connection.cursor()
    cursor.execute("UPDATE ops.Job SET heartbeat_at_utc=?,lease_expires_at_utc=? WHERE job_id=? AND state='running' AND lease_owner=? AND lease_expires_at_utc>?",timestamp,timestamp+timedelta(seconds=120),job_id,owner,timestamp)
    updated = cursor.rowcount == 1
    connection.commit()
    if not updated:
        raise RuntimeError("lease_lost")


def finish(connection, job_id, owner, *, error=None, retry=True, clock=now):
    timestamp = clock()
    cursor = connection.cursor()
    cursor.execute("""UPDATE ops.Job SET state=CASE WHEN ? IS NULL THEN 'succeeded' WHEN attempts<3 AND ?=1 THEN 'retry_wait' ELSE 'failed' END,
        lease_owner=NULL,lease_expires_at_utc=NULL,error_code=?,error_detail=NULL,available_at_utc=?,finished_at_utc=?
        WHERE job_id=? AND state='running' AND lease_owner=? AND lease_expires_at_utc>?""",error,int(retry),error,timestamp+timedelta(seconds=1),timestamp,job_id,owner,timestamp)
    updated = cursor.rowcount == 1
    connection.commit()
    if not updated:
        raise RuntimeError("lease_lost")
