"""T-029: persistent loop, heartbeat 30 s, lease 120 s, max three claims."""

from contextlib import closing
import threading
import time
import uuid

from api.settings import load_settings
from ingestion.service import execute
from ingestion.registry import SourceConflict
from monitoring import jobs
from monitoring.observability import Stage


def run_once(settings, *, handler=None):
    owner = str(uuid.uuid4())
    with closing(settings.connect()) as connection:
        job = jobs.claim(connection,owner)
    if job is None:
        return False
    stop, lost = threading.Event(), threading.Event()
    def keep_alive():
        while not stop.wait(30):
            try:
                with closing(settings.connect()) as connection:
                    jobs.heartbeat(connection,job["job_id"],owner)
            except Exception:
                lost.set()
                return
    thread = threading.Thread(target=keep_alive,daemon=True)
    thread.start()
    error, retry = None, True
    try:
        with Stage("job",job_id=job["job_id"]):
            if handler:
                handler(settings,job["parameters"])
            elif job["kind"] == "ingestion":
                execute(settings,job["parameters"],job_context=(job["job_id"],owner))
            elif job['kind']=='analysis':
                from monitoring.anomalies.pipeline import analyse
                analyse(settings,job['parameters'],job_context=(job['job_id'],owner))
            elif job['kind']=='explanation':
                from ai_agent.service import run_explanation_job
                run_explanation_job(settings,job['parameters'])
            elif job['kind']=='chat':
                from ai_agent.chat import run_chat_job
                run_chat_job(settings,job['parameters'],job_context=(job['job_id'],owner))
            else:
                raise ValueError("unsupported_job_type")
    except SourceConflict:
        error,retry = "source_period_conflict",False
    except ValueError as failure:
        error = str(failure) if str(failure) in {"quality_gate_failed","reconciliation_failed","zone_catalog_missing","ai_disabled","ai_not_configured","context_limit","unknown_model_config","invalid_model_configuration"} else "invalid_source"
        retry = False
    except Exception:
        error = "processing_failed"
    finally:
        stop.set()
        thread.join(timeout=5)
    if lost.is_set():
        raise RuntimeError("lease_lost")
    with closing(settings.connect()) as connection:
        jobs.finish(connection,job["job_id"],owner,error=error,retry=retry)
    return True


def main():
    settings = load_settings()
    with closing(settings.connect()) as connection:
        from api.app import migrations_ready
        if not migrations_ready(connection):
            raise RuntimeError("migrations_incomplete")
    while True:
        if not run_once(settings):
            time.sleep(1)


if __name__ == "__main__":
    main()
