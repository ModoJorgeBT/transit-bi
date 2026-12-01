"""T-009 / OB-002, OB-003: catálogo inmutable, DAT-009 y SEG-005.

No conecta a SQL. Un resultado inválido nunca se publica como catálogo utilizable.
"""

import csv
from datetime import datetime, timezone
import hashlib
import http.client
import io
import json
import os
from pathlib import Path
import re
import tempfile
import uuid
from urllib.parse import urlsplit

from jsonschema import Draft202012Validator

from ingestion.contracts import MANIFEST_VERSION, VERSION, ZONE_URL, validate_manifest

FIELDS = ("LocationID", "Borough", "Zone", "service_zone")
MAX_BYTES = 1024 * 1024 * 1024


def zone_contract():
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:transit-bi:zones:v1",
        "title": "Fila tipificada de taxi_zone_lookup CSV; UTF-8 con BOM opcional",
        "type": "object", "required": list(FIELDS), "additionalProperties": False,
        "properties": {
            "LocationID": {"type": "integer", "minimum": 1, "maximum": 2147483647},
            **{name: {"type": "string", "minLength": 1, "pattern": r"\S", "maxLength": maximum}
               for name, maximum in (("Borough", 100), ("Zone", 200), ("service_zone", 100))},
        },
        "x-file-rules": ["exact unique headers; order immaterial", "unique LocationID",
                         "at least one row", "preserve original text and bytes"],
    }


def validate_bytes(content):
    """Valida todo el CSV antes de devolver filas; nunca normaliza textos."""
    reader = csv.DictReader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
    if reader.fieldnames is None or len(reader.fieldnames) != 4 or set(reader.fieldnames) != set(FIELDS):
        raise ValueError("Columnas de zonas inválidas o duplicadas")
    validator = Draft202012Validator(zone_contract())
    rows, ids = [], set()
    for number, row in enumerate(reader, 2):
        if set(row) != set(FIELDS) or any(v is None for v in row.values()):
            raise ValueError(f"Fila CSV incompleta: {number}")
        if not re.fullmatch(r"[0-9]+", row["LocationID"]):
            raise ValueError(f"LocationID no entero: fila {number}")
        row["LocationID"] = int(row["LocationID"])
        if not validator.is_valid(row):
            raise ValueError(f"Fila fuera del contrato: {number}")
        if row["LocationID"] in ids:
            raise ValueError(f"LocationID duplicado: fila {number}")
        ids.add(row["LocationID"])
        rows.append(row)
    if not rows:
        raise ValueError("Catálogo vacío")
    return {"catalog_version": "zones-sha256-" + hashlib.sha256(content).hexdigest(),
            "sha256": hashlib.sha256(content).hexdigest(), "rows": len(rows),
            "bytes": len(content), "records": rows}


def validate_file(path, expected_sha256=None):
    result = validate_bytes(Path(path).read_bytes())
    if expected_sha256 is not None and result["sha256"] != expected_sha256:
        raise ValueError("Hash del catálogo no coincide")
    return result


def _download(url=ZONE_URL, redirects=0):
    """URL fija; se rechazan hosts/rutas ajenos también después de redirects."""
    if url != ZONE_URL or redirects > 3:
        raise ValueError("URL de catálogo no autorizada")
    parsed = urlsplit(url)
    connection = http.client.HTTPSConnection(parsed.hostname, timeout=10)
    try:
        connection.connect()
        connection.sock.settimeout(60)
        connection.request("GET", parsed.path, headers={"User-Agent": "TransitBI/0.1"})
        response = connection.getresponse()
        if response.status in {301, 302, 303, 307, 308}:
            target = response.getheader("Location")
            connection.close()
            return _download(target, redirects + 1)
        if response.status != 200:
            raise OSError(f"Descarga de catálogo: HTTP {response.status}")
        chunks, size = [], 0
        while chunk := response.read(65536):
            size += len(chunk)
            if size > MAX_BYTES:
                raise ValueError("Catálogo supera límite de descarga")
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        connection.close()


def acquire(directory):
    """Descarga oficial; valida y publica sin sobrescribir ningún original.

    El enlace duro publica atómicamente bytes completos sin reemplazar el destino.
    Un manifiesto se devuelve al llamante; su registro SQL corresponde a T-032.
    """
    directory = Path(directory).resolve(strict=True)
    if not directory.is_dir():
        raise ValueError("La entrada debe ser una carpeta existente")
    for attempt in range(3):
        try:
            content = _download()
            break
        except (OSError, http.client.HTTPException):
            if attempt == 2:
                raise
    result = validate_bytes(content)
    filename = f"taxi_zone_lookup.{result['sha256']}.csv"
    target = directory / filename
    descriptor, temporary_name = tempfile.mkstemp(prefix=".zones-", suffix=".tmp", dir=directory)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        try:
            os.link(temporary, target)
        except FileExistsError:
            if target.is_symlink():
                raise ValueError("Destino de catálogo no puede ser enlace simbólico") from None
            validate_file(target, result["sha256"])
    finally:
        temporary.unlink(missing_ok=True)
    manifest = {
        "manifest_version": MANIFEST_VERSION, "data_contract_version": VERSION,
        "spec_version": "5.0.0", "source_file_id": str(uuid.uuid4()),
        "source_type": "taxi_zones", "service": "yellow", "period": "2024-01",
        "file_name": filename, "source_mode": "official",
        "provenance": "official_download", "source_url": ZONE_URL,
        "bytes": len(content), "sha256": result["sha256"],
        "acquired_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "expected_rows": result["rows"],
        "physical_schema": [{"name": name, "arrow_type": "int32" if name == "LocationID" else "string", "nullable": False} for name in FIELDS],
    }
    validate_manifest(manifest)
    return {"catalog_version": result["catalog_version"], "manifest": manifest}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    print(json.dumps(acquire(args.directory), ensure_ascii=False, indent=2))
