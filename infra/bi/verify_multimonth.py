"""T-086: explicit real-file verification; no downloads or AI requests."""

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.request import Request, urlopen

from dotenv import dotenv_values
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[2]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("period")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "src"))
    from ingestion.periods import validate_period

    validate_period(args.period)
    values = dotenv_values(ROOT / ".env")
    output = ROOT / "docs/evidence/T-086"
    output.mkdir(exist_ok=True)

    def request(route, body=None, key=None):
        headers = {"Authorization": "Bearer " + values["API_OPERATOR_TOKEN" if body else "API_READER_TOKEN"]}
        if body:
            headers.update({"Content-Type": "application/json", "Idempotency-Key": key})
        with urlopen(
            Request(
                "http://127.0.0.1:8000/api/v1" + route,
                data=json.dumps(body).encode() if body else None,
                headers=headers,
            ),
            timeout=60,
        ) as response:
            return response.status, json.load(response)

    def publication(period):
        return request("/publications?period=" + period)[1]

    def baseline():
        pub = publication("2024-01")
        return {"publication": pub, "metrics": request("/metrics?snapshot_id=" + pub["snapshot_id"])[1]}

    before = baseline()
    filename = "yellow_tripdata_" + args.period + ".parquet"
    path = ROOT / "data/raw" / filename

    def source_hash():
        with path.open("rb") as stream:
            return hashlib.file_digest(stream, "sha256").hexdigest()

    digest = source_hash()
    rows = pq.ParquetFile(path).metadata.num_rows
    body = {"service": "yellow", "period": args.period, "source_mode": "local", "local_filename": filename}
    key = "t086-real-" + args.period + "-v1"
    status, queued = request("/ingestions", body, key)
    (output / "real-job.json").write_text(json.dumps(queued, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"queued": queued["job_id"], "http": status}), flush=True)
    for attempt in range(2400):
        job = request("/jobs/" + queued["job_id"])[1]
        if attempt % 12 == 0:
            print(json.dumps({"state": job["state"], "phase": job["phase"]}), flush=True)
        if job["state"] in ("succeeded", "failed"):
            break
        time.sleep(5)
    assert job["state"] == "succeeded", job
    run = request("/runs/" + job["run_id"])[1]
    quality = request("/runs/" + job["run_id"] + "/quality")[1]
    pub = publication(args.period)
    after = baseline()
    assert before == after, "January baseline changed"
    assert run["received_rows"] == run["silver_rows"] == rows
    assert run["accepted_rows"] + run["rejected_rows"] == rows
    assert run["gold_trip_rows"] == run["accepted_rows"]
    assert run["sha256"] == digest and quality["reconciled"]
    replay_status, replay = request("/ingestions", body, key)
    assert replay_status == 200 and replay["reused"] and replay["job_id"] == queued["job_id"]
    assert digest == source_hash()
    report = {
        "result": "passed",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "command": "python infra/bi/verify_multimonth.py " + args.period,
        "code_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "period": args.period,
        "source_sha256": digest,
        "parquet_rows": rows,
        "run": run,
        "quality": quality,
        "publication": pub,
        "january_before": before,
        "january_after": after,
        "same_key_replay": True,
        "original_unchanged": True,
        "new_provider_calls": 0,
    }
    (output / "real-month.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(
        json.dumps(
            {"result": "passed", "received": rows, "accepted": run["accepted_rows"], "rejected": run["rejected_rows"]}
        ),
        flush=True,
    )


if __name__ == "__main__":
    main()
