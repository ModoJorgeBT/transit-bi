"""T-031: bounded HTTPS streaming, validated Parquet, atomic non-overwriting publish."""

from datetime import datetime, timezone
import hashlib
import http.client
import os
from pathlib import Path
import tempfile
from urllib.parse import urljoin, urlsplit

from ingestion.contracts import TRIP_URL, validate_parquet
from ingestion.periods import validate_period,trip_url

HOST = urlsplit(TRIP_URL).hostname


def stream_to(stream, url=TRIP_URL, *, limit=1073741824, redirects=0):
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.hostname != HOST or parsed.port not in (None,443) or parsed.username or parsed.password or redirects > 3:
        raise ValueError("Download URL outside allowlist")
    connection = http.client.HTTPSConnection(HOST, timeout=10)
    try:
        connection.connect()
        connection.sock.settimeout(60)
        connection.request("GET", parsed.path+("?"+parsed.query if parsed.query else ""))
        response = connection.getresponse()
        if response.status in (301,302,303,307,308):
            return stream_to(stream, urljoin(url,response.getheader("Location") or ""), limit=limit, redirects=redirects+1)
        if response.status != 200:
            raise OSError(f"Official source HTTP {response.status}")
        size = 0
        while chunk := response.read(65536):
            size += len(chunk)
            if size > limit:
                raise ValueError("download_size_exceeded")
            stream.write(chunk)
        return size
    finally:
        connection.close()


def download(directory, *, period='2024-01',limit=1073741824):
    validate_period(period)
    root = Path(directory).resolve(strict=True)
    if limit <= 0:
        raise ValueError("Invalid download limit")
    for attempt in range(3):
        descriptor, name = tempfile.mkstemp(prefix=".download-", suffix=".tmp", dir=root)
        temporary = Path(name)
        try:
            with os.fdopen(descriptor,"wb") as stream:
                size = stream_to(stream, url=trip_url(period),limit=limit)
                stream.flush()
                os.fsync(stream.fileno())
            validate_parquet(temporary,period=period)
            with temporary.open("rb") as stream:
                digest = hashlib.file_digest(stream,"sha256").hexdigest()
            target = root / f"yellow_tripdata_{period}.official.{digest}.parquet"
            try:
                os.link(temporary,target)
            except FileExistsError:
                if target.is_symlink():
                    raise ValueError("Existing target is a symlink") from None
                with target.open("rb") as stream:
                    if hashlib.file_digest(stream,"sha256").hexdigest() != digest:
                        raise ValueError("Existing target hash mismatch") from None
            return {"path":target,"sha256":digest,"bytes":size,"source_mode":"official","source_url":trip_url(period),"acquired_at_utc":datetime.now(timezone.utc).isoformat().replace("+00:00","Z")}
        except (OSError,http.client.HTTPException):
            if attempt == 2:
                raise
        finally:
            temporary.unlink(missing_ok=True)
