"""T-007: perfil de Parquet por bloques; no carga SQL ni modifica originales."""

import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

CATEGORY_COLUMNS = {
    "VendorID",
    "passenger_count",
    "RatecodeID",
    "store_and_fwd_flag",
    "PULocationID",
    "DOLocationID",
    "payment_type",
}


def file_sha256(path):
    with Path(path).open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def _range(array):
    datatype = array.type
    if pa.types.is_floating(datatype):
        array = pc.filter(array, pc.is_finite(array))
    if not (
        pa.types.is_integer(datatype)
        or pa.types.is_floating(datatype)
        or pa.types.is_decimal(datatype)
        or pa.types.is_timestamp(datatype)
    ):
        return None
    limits = pc.min_max(array)
    if not limits.is_valid:
        return None
    low, high = limits["min"], limits["max"]
    if not low.is_valid:
        return None
    if pa.types.is_timestamp(datatype):
        return (
            low.cast(pa.int64()).as_py(),
            low.cast(pa.string()).as_py(),
            high.cast(pa.int64()).as_py(),
            high.cast(pa.string()).as_py(),
        )
    return (low.as_py(), str(low.as_py()), high.as_py(), str(high.as_py()))


def profile_parquet(path, *, batch_size=10000, max_categories=512):
    if isinstance(batch_size, bool) or not isinstance(batch_size, int) or not 1 <= batch_size <= 50000:
        raise ValueError("batch_size debe estar entre 1 y 50000")
    if isinstance(max_categories, bool) or not isinstance(max_categories, int) or not 1 <= max_categories <= 10000:
        raise ValueError("max_categories debe estar entre 1 y 10000")
    source = Path(path).resolve(strict=True)
    before = file_sha256(source)
    with pq.ParquetFile(source) as parquet:
        columns = []
        ranges = []
        for field in parquet.schema_arrow:
            columns.append(
                {
                    "name": field.name,
                    "arrow_type": str(field.type),
                    "nullable": field.nullable,
                    "null_count": 0,
                    "non_null_count": 0,
                    "nan_count": 0,
                    "infinite_count": 0,
                    "minimum": None,
                    "maximum": None,
                    "categories": {},
                    "categories_complete": True,
                    "untracked_value_occurrences": 0,
                }
            )
            ranges.append(None)
        rows = batches = maximum_batch = 0
        for batch in parquet.iter_batches(batch_size=batch_size):
            rows += batch.num_rows
            batches += 1
            maximum_batch = max(maximum_batch, batch.num_rows)
            for index, array in enumerate(batch.columns):
                stats = columns[index]
                stats["null_count"] += array.null_count
                stats["non_null_count"] += len(array) - array.null_count
                if pa.types.is_floating(array.type):
                    stats["nan_count"] += pc.sum(pc.cast(pc.is_nan(array), pa.int64())).as_py() or 0
                    stats["infinite_count"] += pc.sum(pc.cast(pc.is_inf(array), pa.int64())).as_py() or 0
                limits = _range(array)
                if limits:
                    old = ranges[index]
                    if old is None:
                        ranges[index] = limits
                    else:
                        low = limits[:2] if limits[0] < old[0] else old[:2]
                        high = limits[2:] if limits[2] > old[2] else old[2:]
                        ranges[index] = (*low, *high)
                if stats["name"] in CATEGORY_COLUMNS:
                    counts = pc.value_counts(array)
                    for value, count in zip(counts.field("values"), counts.field("counts")):
                        if not value.is_valid:
                            continue
                        label = str(value.as_py())
                        number = count.as_py()
                        if len(label) <= 128 and (
                            label in stats["categories"] or len(stats["categories"]) < max_categories
                        ):
                            stats["categories"][label] = stats["categories"].get(label, 0) + number
                        else:
                            stats["categories_complete"] = False
                            stats["untracked_value_occurrences"] += number
        for stats, limits in zip(columns, ranges):
            if limits:
                stats["minimum"], stats["maximum"] = limits[1], limits[3]
            stats["categories"] = dict(sorted(stats["categories"].items()))
        after = file_sha256(source)
        if before != after:
            raise ValueError("El archivo cambió durante el perfilado; resultado no publicable")
        if rows != parquet.metadata.num_rows:
            raise ValueError("Conteo por bloques distinto a metadatos")
        names = Counter(parquet.schema_arrow.names)
        return {
            "profile_version": "profile-v1",
            "generated_at_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "source_name": source.name,
            "source_mode": "local",
            "provenance": "local_unverified",
            "source_bytes": source.stat().st_size,
            "source_sha256": before,
            "source_sha256_after": after,
            "original_unchanged": True,
            "metadata_rows": parquet.metadata.num_rows,
            "rows_profiled": rows,
            "row_groups": parquet.metadata.num_row_groups,
            "batch_size": batch_size,
            "batches_processed": batches,
            "maximum_batch_rows_observed": maximum_batch,
            "max_categories_per_column": max_categories,
            "duplicate_column_names": sorted(name for name, count in names.items() if count > 1),
            "columns": columns,
            "limits": [
                "No compara bytes con descarga oficial; no verifica procedencia",
                "Rangos numéricos excluyen NaN/infinito y conservan sus conteos",
                "Categorías acotadas: si se truncan se informa, sin afirmar top-N ni cardinalidad exacta",
                "Sin filas individuales ni modificación de datos; no sustituye validación Silver",
            ],
        }


def markdown_profile(report):
    lines = [
        "# Perfil de datos — Yellow Taxi local",
        "",
        f"Generado UTC: {report['generated_at_utc']}. T-007; OB-001/OB-002; DAT-003/DAT-008/DAT-010; DEC-001.",
        "",
        "Procedencia **local_unverified**. El hash identifica el archivo local; no prueba descarga oficial.",
        "",
        f"- Archivo: `{report['source_name']}`.",
        f"- SHA-256: `{report['source_sha256']}`; sin cambios después del perfilado.",
        f"- Filas: {report['rows_profiled']}; grupos físicos: {report['row_groups']}.",
        f"- Bloques configurados: {report['batch_size']}; máximo observado: {report['maximum_batch_rows_observed']}; bloques: {report['batches_processed']}.",
        "",
        "| Columna | Tipo Arrow | NULL | NaN | Inf | Mínimo finito | Máximo finito |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for col in report["columns"]:
        lines.append(
            f"| {col['name']} | {col['arrow_type']} | {col['null_count']} | {col['nan_count']} | {col['infinite_count']} | {col['minimum']} | {col['maximum']} |"
        )
    lines += [
        "",
        "## Códigos observados",
        "",
        "Conteos completos cuando categories_complete=true; NULL se informa aparte. No son etiquetas históricas validadas (DEC-005 sigue pendiente).",
        "",
    ]
    for col in report["columns"]:
        if col["name"] in CATEGORY_COLUMNS:
            lines += [
                f"### {col['name']}",
                "",
                f"Completo: {col['categories_complete']}; ocurrencias no retenidas: {col['untracked_value_occurrences']}.",
                "",
                "```json",
                json.dumps(col["categories"], ensure_ascii=False, sort_keys=True),
                "```",
                "",
            ]
    lines += ["## Límites", "", *["- " + limit for limit in report["limits"]], ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--batch-size", type=int, default=10000)
    parser.add_argument("--json-output", type=Path, default=Path("docs/evidence/T-007/profile.json"))
    parser.add_argument("--markdown-output", type=Path, default=Path("docs/data-profile.md"))
    args = parser.parse_args()
    raw = (Path.cwd() / "data/raw").resolve()
    for output in (args.json_output, args.markdown_output):
        resolved = output.resolve()
        if resolved == args.path.resolve() or resolved.is_relative_to(raw):
            raise ValueError("El perfil no puede sobrescribir el original ni escribir en raw")
    report = profile_parquet(args.path, batch_size=args.batch_size)
    args.json_output.parent.mkdir(parents=True, exist_ok=True)
    args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
    args.json_output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    args.markdown_output.write_text(markdown_profile(report), encoding="utf-8")
    print(
        json.dumps(
            {
                "rows_profiled": report["rows_profiled"],
                "columns": len(report["columns"]),
                "source_sha256": report["source_sha256"],
                "provenance": report["provenance"],
            }
        )
    )


if __name__ == "__main__":
    main()
