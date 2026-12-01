"""T-010: lectura de catálogos congelados; sin red, SQL ni efectos al importar."""

import json
from pathlib import Path

FIELDS = {"VendorID", "RatecodeID", "payment_type", "store_and_fwd_flag"}


def classify(directory, field, value):
    """Clasifica sin rechazar viajes ni modificar los códigos originales."""
    if field not in FIELDS:
        raise ValueError("Campo no catalogado")
    config = json.loads((Path(directory) / f"{field}.json").read_text(encoding="utf-8"))
    if value is None:
        return {"code": None if field == "store_and_fwd_flag" else -1,
                "label": "Desconocido", "status": "missing", "warning": True}
    # El contrato canónico exige enteros reales, no bool, NaN ni fracciones.
    if field != "store_and_fwd_flag" and (isinstance(value, bool) or not isinstance(value, int)):
        raise ValueError("El código debe llegar tipificado como entero")
    key = str(value)
    for entry in config["entries"]:
        if entry["code"] == key:
            return {"code": value, "label": entry["label"], "status": entry["status"],
                    "warning": entry["status"] == "historical_unknown"
                    or (field, key) in {("RatecodeID", "99"), ("payment_type", "5")}}
    return {"code": value, "label": f"Codigo {value}", "status": "unrecognized", "warning": True}
