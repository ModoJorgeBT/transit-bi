"""T-008: contratos de fuentes/manifiesto/esquema; sin red, SQL o I/O al importar."""

import argparse
from copy import deepcopy
from collections import Counter
from datetime import datetime, timedelta
import json
import math
from pathlib import Path
import re

from jsonschema import Draft202012Validator, FormatChecker
import pyarrow.parquet as pq
from referencing import Registry
from ingestion.periods import validate_period,trip_url

VERSION = "yellow-2024-v1"
MANIFEST_VERSION = "source-manifest-v1"
TRIP_URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"
ZONE_URL = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"
LISTING_URL = "https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page"
CODE_BITS = {
    "VendorID": 32,
    "passenger_count": 64,
    "RatecodeID": 64,
    "PULocationID": 32,
    "DOLocationID": 32,
    "payment_type": 64,
}
MONEY = (
    "fare_amount",
    "extra",
    "mta_tax",
    "tip_amount",
    "tolls_amount",
    "improvement_surcharge",
    "total_amount",
    "congestion_surcharge",
    "Airport_fee",
)
OPTIONAL = ("congestion_surcharge", "Airport_fee")
INTEGERS = ["int8", "int16", "int32", "int64", "uint8", "uint16", "uint32", "uint64"]
NUMBER_TYPES = [*INTEGERS, "float", "double"]


def _column():
    return {
        "type": "object",
        "required": ["name", "arrow_type", "nullable"],
        "additionalProperties": False,
        "properties": {
            "name": {"type": "string", "minLength": 1},
            "arrow_type": {"type": "string", "minLength": 1},
            "nullable": {"type": "boolean"},
        },
    }


def yellow_contract():
    rules = []
    fields = list(CODE_BITS) + [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "store_and_fwd_flag",
        "trip_distance",
        *MONEY,
    ]
    for name in fields:
        if name in CODE_BITS:
            accepted = {"enum": NUMBER_TYPES}
        elif name in {"tpep_pickup_datetime", "tpep_dropoff_datetime"}:
            accepted = {"enum": [f"timestamp[{unit}]" for unit in ("s", "ms", "us", "ns")]}
        elif name == "store_and_fwd_flag":
            accepted = {"enum": ["string", "large_string"]}
        else:
            accepted = {
                "anyOf": [
                    {"enum": NUMBER_TYPES},
                    {"type": "string", "pattern": r"^decimal(128|256)\([0-9]+,\s*-?[0-9]+\)$"},
                ]
            }
        match = {"properties": {"name": {"const": name}}, "required": ["name"]}
        rules.append({"contains": match, "minContains": 0 if name in OPTIONAL else 1, "maxContains": 1})
        rules.append({"items": {"if": match, "then": {"properties": {"arrow_type": accepted}}}})
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:transit-bi:yellow-2024:v1",
        "title": "Descriptor físico Arrow de Yellow Taxi 2024-01",
        "description": "Esquema del archivo, no elegibilidad de filas. Extras se reportan y conservan en el original; FLOAT integral/no integral se inspecciona por fila antes de tipificar.",
        "type": "object",
        "required": ["schema_version", "service", "period", "columns"],
        "additionalProperties": False,
        "properties": {
            "schema_version": {"const": VERSION},
            "service": {"const": "yellow"},
            "period": {"const": "2024-01"},
            "columns": {"type": "array", "items": {"$ref": "#/$defs/column"}, "allOf": rules},
        },
        "$defs": {"column": _column()},
        "x-optional-columns": list(OPTIONAL),
        "x-extra-columns": "preserve_original_and_report; do not add to metrics",
        "x-code-sql-bits": CODE_BITS,
    }


def manifest_contract():
    properties = {
        "manifest_version": {"const": MANIFEST_VERSION},
        "data_contract_version": {"const": VERSION},
        "spec_version": {"const": "5.0.0"},
        "source_file_id": {"type": "string", "format": "uuid"},
        "source_type": {"enum": ["yellow_trips", "taxi_zones"]},
        "service": {"const": "yellow"},
        "period": {"const": "2024-01"},
        "file_name": {"type": "string", "minLength": 1, "maxLength": 255, "pattern": r"^[A-Za-z0-9][A-Za-z0-9_.-]*$"},
        "source_mode": {"enum": ["local", "official"]},
        "provenance": {"enum": ["local_unverified", "official_download"]},
        "source_url": {"enum": [None, TRIP_URL, ZONE_URL]},
        "bytes": {"type": "integer", "minimum": 1},
        "sha256": {"type": "string", "pattern": "^[0-9a-f]{64}$"},
        "acquired_at_utc": {"type": "string", "format": "date-time", "pattern": "Z$"},
        "expected_rows": {"type": "integer", "minimum": 1},
        "physical_schema": {"type": "array", "minItems": 1, "items": {"$ref": "#/$defs/column"}},
    }
    conditions = []
    for kind, url in (("yellow_trips", TRIP_URL), ("taxi_zones", ZONE_URL)):
        conditions.append(
            {
                "if": {"properties": {"source_type": {"const": kind}, "source_mode": {"const": "official"}}},
                "then": {"properties": {"source_url": {"const": url}}},
            }
        )
    conditions.extend(
        [
            {
                "if": {"properties": {"source_mode": {"const": "local"}}},
                "then": {"properties": {"source_url": {"const": None}, "provenance": {"const": "local_unverified"}}},
            },
            {
                "if": {"properties": {"source_mode": {"const": "official"}}},
                "then": {
                    "properties": {"provenance": {"const": "official_download"}, "source_url": {"type": "string"}}
                },
            },
        ]
    )
    return {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:transit-bi:source-manifest:v1",
        "title": "Manifiesto de adquisición (contrato, no registro SQL)",
        "type": "object",
        "required": list(properties),
        "additionalProperties": False,
        "properties": properties,
        "allOf": conditions,
        "$defs": {"column": _column()},
    }


def sources_config():
    return {
        "sources_version": "sources-v1",
        "data_contract_version": VERSION,
        "manifest_version": MANIFEST_VERSION,
        "spec_version": "5.0.0",
        "service": "yellow",
        "period": "2024-01",
        "allowed_download_hosts": ["d37ci6vzurychx.cloudfront.net"],
        "official_listing": LISTING_URL,
        "sources": {
            "yellow_trips": {"url": TRIP_URL, "filename": "yellow_tripdata_2024-01.parquet", "format": "parquet"},
            "taxi_zones": {"url": ZONE_URL, "filename": "taxi_zone_lookup.csv", "format": "csv"},
        },
        "local_provenance": "local_unverified",
        "local_bytes_verified_against_official": False,
    }


def validator(schema):
    Draft202012Validator.check_schema(schema)
    checker = FormatChecker()

    @checker.checks("date-time", raises=(ValueError, TypeError))
    def utc_datetime(value):
        if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z", value):
            return False
        parsed = datetime.fromisoformat(value)
        return parsed.utcoffset() == timedelta(0)

    # Solo refs locales; no recuperación remota de esquemas.
    return Draft202012Validator(schema, format_checker=checker, registry=Registry())


def _validate(schema, instance, label):
    error = next(validator(schema).iter_errors(instance), None)
    if error:
        where = "/".join(str(part) for part in error.absolute_path)
        raise ValueError(f"{label} inválido en {where or '/'} ({error.validator}); valor omitido")


def _unique_columns(columns):
    names = [column["name"] for column in columns]
    if len(names) != len(set(names)):
        raise ValueError("Nombres de columnas duplicados")


def validate_manifest(instance):
    multi=instance.get('manifest_version')=='source-manifest-v2'
    _validate(multimonth_manifest_contract() if multi else manifest_contract(), instance, "Manifiesto")
    if multi:
        period=validate_period(instance['period'])
        expected=trip_url(period) if instance['source_type']=='yellow_trips' else ZONE_URL
        if instance['source_mode']=='official' and instance['source_url']!=expected:
            raise ValueError('source_period_url_mismatch')
    _unique_columns(instance["physical_schema"])
    return instance


def multimonth_manifest_contract():
    schema=deepcopy(manifest_contract())
    schema['$id']='urn:transit-bi:source-manifest:v2'
    schema['properties']['manifest_version']={'const':'source-manifest-v2'}
    schema['properties']['spec_version']={'const':'5.2.0'}
    schema['properties']['period']={'type':'string','pattern':r'^[0-9]{4}-(0[1-9]|1[0-2])$'}
    schema['properties']['source_url']={'anyOf':[{'type':'null'},{'const':ZONE_URL},{'type':'string','pattern':r'^https://d37ci6vzurychx\.cloudfront\.net/trip-data/yellow_tripdata_[0-9]{4}-(0[1-9]|1[0-2])\.parquet$'}]}
    schema['allOf']=schema['allOf'][1:]
    return schema


def describe_schema(schema,period='2024-01'):
    return {
        "schema_version": VERSION,
        "service": "yellow",
        "period": validate_period(period),
        "columns": [
            {"name": field.name, "arrow_type": str(field.type), "nullable": field.nullable} for field in schema
        ],
    }


def validate_schema(schema,*,period='2024-01'):
    descriptor = describe_schema(schema,period)
    contract=deepcopy(yellow_contract())
    contract['properties']['period']={'const':period}
    _validate(contract, descriptor, "Esquema")
    _unique_columns(descriptor["columns"])
    known = set(CODE_BITS) | {
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "store_and_fwd_flag",
        "trip_distance",
        *MONEY,
    }
    return {
        "schema_version": VERSION,
        "extra_columns": sorted(set(schema.names) - known),
        "missing_optional_columns": sorted(set(OPTIONAL) - set(schema.names)),
        "physical_schema": descriptor["columns"],
    }


def code_observations(table):
    """Reporta valores no representables; no convierte ni modifica el original."""
    result = {}
    for name, bits in CODE_BITS.items():
        if name not in table.column_names:
            continue
        counts = Counter({"null": 0, "invalid": 0, "representable": 0})
        for scalar in table[name]:
            value = scalar.as_py()
            if value is None:
                counts["null"] += 1
                continue
            numeric = not isinstance(value, bool) and isinstance(value, (int, float))
            integral = isinstance(value, int) or (
                isinstance(value, float) and math.isfinite(value) and value.is_integer()
            )
            representable = numeric and integral and -(2 ** (bits - 1)) <= value < 2 ** (bits - 1)
            counts["representable" if representable else "invalid"] += 1
        result[name] = dict(counts)
    return result


def validate_parquet(path,*,period='2024-01'):
    with pq.ParquetFile(path) as parquet:
        result = validate_schema(parquet.schema_arrow,period=period)
        if parquet.metadata.num_rows < 1:
            raise ValueError("Archivo Parquet vacío")
        return result | {"rows": parquet.metadata.num_rows}


def write_contracts(root):
    root = Path(root)
    files = {
        "docs/data_dictionary/contracts/source-manifest.schema.json": manifest_contract(),
        "docs/data_dictionary/contracts/yellow-2024.schema.json": yellow_contract(),
        "infra/docker/config/sources.json": sources_config(),
    }
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    return list(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--validate", type=Path)
    args = parser.parse_args()
    if args.write:
        print(json.dumps({"written": write_contracts(Path.cwd())}))
    if args.validate:
        print(json.dumps(validate_parquet(args.validate)))


if __name__ == "__main__":
    main()
