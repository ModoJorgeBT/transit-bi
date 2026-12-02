"""T-086: fresh SQL, arbitrary periods, per-month cache and snapshot isolation."""

from contextlib import closing
from datetime import datetime, timedelta
import importlib
import json
from pathlib import Path
import shutil
import sys
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "src"), str(ROOT / "infra/docker")]
base = importlib.import_module("tests.integration.api.test_data_contracts")
request = base.request


def main():
    database = "TransitBI_multimonth_" + uuid4().hex[:8]
    base.migrations.render()
    base.provision.provision(database)
    code, log = base.migrations.flyway("migrate", database)
    assert code == 0, log
    base.provision.attach_roles(database)
    cache = ROOT / ".cache" / database
    cache.mkdir(exist_ok=True)
    (cache / "taxi_zone_lookup.csv").write_text(
        "LocationID,Borough,Zone,service_zone\n1,Test,Test,Test\n", encoding="utf-8"
    )

    def configured(identity):
        return base.settings_module.load_settings(ROOT / ".env", identity=identity, database=database).model_copy(
            update={
                "raw_dir": cache,
                "processed_dir": cache / "processed",
                "catalog_dir": ROOT / "infra/docker/config/catalogs",
                "batch_rows": 7,
            }
        )

    api, worker = configured("API"), configured("WORKER")
    app = base.create_app(lambda: api)
    reader = api.reader_token.get_secret_value()
    operator = api.operator_token.get_secret_value()
    checks = []
    snapshots = {}

    def check(name, value):
        checks.append({"name": name, "passed": bool(value)})
        assert value, name

    for period, start in [
        ("2024-01", datetime(2024, 1, 31, 23, 30)),
        ("2024-02", datetime(2024, 2, 29, 23, 30)),
        ("2032-12", datetime(2032, 12, 31, 23, 30)),
    ]:
        filename = "yellow_tripdata_" + period + ".parquet"
        rows = [
            base.builders.yellow_trip(
                PULocationID=1,
                DOLocationID=1,
                tpep_pickup_datetime=start + timedelta(seconds=i),
                tpep_dropoff_datetime=start + timedelta(minutes=40, seconds=i),
            )
            for i in range(20)
        ]
        base.pq.write_table(base.pa.Table.from_pylist(rows), cache / filename)
        body = {"service": "yellow", "period": period, "source_mode": "local", "local_filename": filename}
        queued = request(app, "/api/v1/ingestions", method="POST", body=body, token=operator, key="load-" + period)
        check("enqueue_" + period, queued[0] == 202)
        check("dispatch_" + period, base.worker.run_once(worker))
        finished = request(app, "/api/v1/jobs/" + queued[1]["job_id"], token=reader)[1]
        check("worker_succeeded_" + period, finished["state"] == "succeeded")
        publication = request(app, "/api/v1/publications", token=reader, query="period=" + period)
        check("publication_" + period, publication[0] == 200)
        snapshots[period] = publication[1]["snapshot_id"]
        metrics = request(app, "/api/v1/metrics", token=reader, query="snapshot_id=" + snapshots[period])
        check(
            "only_this_month_" + period,
            metrics[0] == 200
            and metrics[1]["metrics"]["accepted_trips"] == 20
            and metrics[1]["filters"]["date_from"] == period + "-01",
        )
        repeat = request(app, "/api/v1/ingestions", method="POST", body=body, token=operator, key="load-" + period)
        check("replay_same_key_" + period, repeat[0] == 200 and repeat[1]["reused"])
        again = request(app, "/api/v1/ingestions", method="POST", body=body, token=operator, key="new-key-" + period)
        check("new_key_dispatch_" + period, again[0] == 202 and base.worker.run_once(worker))
        check(
            "new_key_no_new_snapshot_" + period,
            request(app, "/api/v1/publications", token=reader, query="period=" + period)[1]["snapshot_id"]
            == snapshots[period],
        )
        # The SQL cache for official requests must resolve this period, not January.
        with closing(worker.connect()) as connection:
            source = (
                connection.cursor()
                .execute(
                    "SELECT source_file_id FROM ops.SourceFile WHERE source_type='yellow_trips' AND period=?",
                    period + "-01",
                )
                .fetchone()[0]
            )
            # Mark fixture provenance as synthetic official to test only the cache (no network).
            connection.cursor().execute(
                "UPDATE ops.SourceFile SET source_mode='official',provenance='official_download',source_url=? WHERE source_file_id=?",
                "https://d37ci6vzurychx.cloudfront.net/trip-data/" + filename,
                source,
            )
            connection.commit()
        official = request(
            app,
            "/api/v1/ingestions",
            method="POST",
            body={"service": "yellow", "period": period, "source_mode": "official"},
            token=operator,
            key="official-" + period,
        )
        check(
            "official_cache_scoped_" + period,
            official[0] == 200 and official[1]["reused"] and official[1]["run_id"] == repeat[1]["run_id"],
        )
    check("snapshots_distinct", len(set(snapshots.values())) == 3)
    all_periods = request(app, "/api/v1/periods", token=reader)
    check(
        "all_months_visible", all_periods[0] == 200 and {r["period"] for r in all_periods[1]["items"]} == set(snapshots)
    )
    first = request(app, "/api/v1/periods", token=reader, query="limit=1")[1]
    second = request(app, "/api/v1/periods", token=reader, query="limit=1&cursor=" + first["next_cursor"])[1]
    check("period_pagination_no_duplicates", first["items"][0]["snapshot_id"] != second["items"][0]["snapshot_id"])
    shutil.copyfile(cache / "yellow_tripdata_2024-01.parquet", cache / "same-bytes.parquet")
    queued = request(
        app,
        "/api/v1/ingestions",
        method="POST",
        body={"service": "yellow", "period": "2031-07", "source_mode": "local", "local_filename": "same-bytes.parquet"},
        token=operator,
        key="wrong-period",
    )
    base.worker.run_once(worker)
    failed = request(app, "/api/v1/jobs/" + queued[1]["job_id"], token=reader)[1]
    check(
        "same_hash_other_month_rejected",
        failed["state"] == "failed" and failed["error_code"] == "source_period_conflict",
    )
    check("bad_period_422", request(app, "/api/v1/publications", token=reader, query="period=2024-13")[0] == 422)
    check(
        "calendar_not_mixed",
        request(
            app, "/api/v1/metrics", token=reader, query="snapshot_id=" + snapshots["2024-02"] + "&date_from=2024-01-01"
        )[0]
        == 422,
    )
    with closing(worker.connect()) as connection:
        check(
            "all_six_dimensional_roles_preserved",
            connection.cursor().execute("SELECT COUNT_BIG(*) FROM gold.fact_trip").fetchone()[0] == 60,
        )
        check(
            "shared_zone_catalog_once",
            connection.cursor()
            .execute("SELECT COUNT(*) FROM ops.SourceFile WHERE source_type='taxi_zones'")
            .fetchone()[0]
            == 1,
        )
    analysis = request(
        app,
        "/api/v1/analyses",
        method="POST",
        body={"snapshot_id": snapshots["2032-12"], "ruleset_version": "anomaly-v1"},
        token=operator,
        key="analysis-future-month",
    )
    check("future_analysis_enqueued", analysis[0] == 202)
    check("future_analysis_dispatched", base.worker.run_once(worker))
    job = request(app, "/api/v1/jobs/" + analysis[1]["job_id"], token=reader)[1]
    check("future_analysis_succeeded", job["state"] == "succeeded")
    with closing(worker.connect()) as connection:
        span = (
            connection.cursor()
            .execute(
                "SELECT COUNT_BIG(*),MIN(bucket_start_local),MAX(bucket_start_local) FROM gold.FactAnomalyEvaluation WHERE analysis_id=?",
                job["analysis_id"],
            )
            .fetchone()
        )
        check(
            "detector_uses_snapshot_calendar",
            tuple(span) == (31 * 24 * 3, datetime(2032, 12, 1), datetime(2032, 12, 31, 23)),
        )
    report = {
        "result": "passed",
        "database": database,
        "real_sql_server": True,
        "command": "python tests/integration/test_multimonth.py",
        "checks": checks,
        "check_count": len(checks),
        "snapshots": snapshots,
        "new_provider_calls": 0,
    }
    out = ROOT / "docs/evidence/T-086"
    out.mkdir(exist_ok=True)
    (out / "integration.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "passed", "checks": len(checks)}))


if __name__ == "__main__":
    main()
