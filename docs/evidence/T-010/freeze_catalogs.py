"""T-010 / OB-002, OB-003: extraer fuente oficial y congelar códigos de 2024.

Uso explícito: python docs/evidence/T-010/freeze_catalogs.py ruta/diccionario.xlsx
No descarga ni aplica cambios a SQL. El XLSX queda en caché fuera de Git.
"""

from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

ROOT = Path(__file__).resolve().parents[3]
URL = "https://data.cityofnewyork.us/api/views/rwwi-khbc/files/b8031475-66bd-4356-91d4-b93bdc4e2918?download=true&filename=Yellow_Taxi_Trip_Data_Data_Dictionary.xlsx"
EXPECTED_SOURCE_SHA256 = "593c5acf1ef458464af61913d52b5fa467dc321252c2ba989e5e4bd41ef5c77b"
NAMESPACE = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
LABELS = {
    "VendorID": {"1": "Creative Mobile Technologies, LLC", "2": "VeriFone Inc.", "6": "Codigo 6"},
    "payment_type": {"0": "Viaje Flex Fare", "1": "Tarjeta", "2": "Efectivo", "3": "Sin cargo", "4": "Disputa", "5": "Desconocido TLC", "6": "Viaje anulado"},
    "RatecodeID": {"1": "Estandar", "2": "JFK", "3": "Newark", "4": "Nassau o Westchester", "5": "Negociada", "6": "Viaje grupal", "99": "Desconocido TLC"},
    "store_and_fwd_flag": {"N": "No almacenado para reenvio", "Y": "Almacenado para reenvio"},
}


def write(path, value):
    path = ROOT / path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def extract(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != EXPECTED_SOURCE_SHA256:
        raise ValueError("Fuente cambió: revisar y crear nueva versión de catálogo antes de escribir")
    with zipfile.ZipFile(path) as archive:
        strings = ["".join(x.itertext()) for x in ET.fromstring(archive.read("xl/sharedStrings.xml")).findall("m:si", NAMESPACE)]
        rows = []
        for name in archive.namelist():
            if not name.startswith("xl/worksheets/sheet") or not name.endswith(".xml"):
                continue
            for row in ET.fromstring(archive.read(name)).findall(".//m:row", NAMESPACE):
                values = []
                for cell in row.findall("m:c", NAMESPACE):
                    value = cell.find("m:v", NAMESPACE)
                    text = value.text if value is not None else ""
                    if cell.get("t") == "s" and text:
                        text = strings[int(text)]
                    values.append({"cell": cell.get("r"), "value": text})
                if any(v["value"] in LABELS for v in values):
                    rows.append({"sheet": name, "row": row.get("r"), "cells": values})
    assert len(rows) == 4, "El diccionario cambió: revisar antes de congelar"
    return {"source_url": URL, "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            "bytes": Path(path).stat().st_size, "extracted_at_utc": datetime.now(timezone.utc).isoformat(),
            "dataset": "2024 Yellow Taxi Trip Data", "dataset_id": "rwwi-khbc",
            "temporal_limit": "Documento publicado retrospectivamente en el dataset de 2024; no es una copia archivada de enero de 2024.", "rows": rows}


def catalogs(profile, source):
    columns = {c["name"]: c for c in profile["columns"]}
    result = {}
    for field, labels in LABELS.items():
        column = columns[field]
        assert column["categories_complete"]
        entries = []
        for code, label in labels.items():
            unknown = field == "VendorID" and code == "6"
            entries.append({"code": code, "label": label,
                            "status": "historical_unknown" if unknown else "verified_retrospective_2024_source",
                            "source": None if unknown else "official-2024-dictionary",
                            "observed_rows": column["categories"].get(code, 0)})
        assert set(column["categories"]) <= set(labels)
        result[field] = {"catalog_version": "codes-2024-v1", "field": field, "period": "2024-01",
                         "source_sha256": source["sha256"],
                         "profile_sha256": hashlib.sha256((ROOT / "docs/evidence/T-007/profile.json").read_text(encoding="utf-8").encode("utf-8")).hexdigest(),
                         "profile_hash_encoding": "UTF-8 with LF line endings",
                         "entries": entries, "null_rows": column["null_count"],
                         "null_policy": "-1 in dimensional codes; NULL warning for store_and_fwd_flag",
                         "unrecognized_policy": "WARN; preserve nonnull code, generic label Codigo N; never substitute -1 for an unknown nonnull code"}
    return result


def main():
    source = extract(sys.argv[1])
    profile = json.loads((ROOT / "docs/evidence/T-007/profile.json").read_text(encoding="utf-8"))
    frozen = catalogs(profile, source)
    write("docs/evidence/T-010/dictionary-extract.json", source)
    for field, catalog in frozen.items():
        write(f"infra/docker/config/catalogs/{field}.json", catalog)
    print(json.dumps({"source_sha256": source["sha256"], "catalogs": 4}))


if __name__ == "__main__":
    main()
