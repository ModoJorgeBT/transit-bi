"""T-025: minimal service health; business endpoints stay in later tasks."""

from contextlib import closing
import time
import uuid

from fastapi import FastAPI
from fastapi.responses import JSONResponse

from api.settings import load_settings
from monitoring.observability import event

EXPECTED_MIGRATIONS = 14


def migrations_ready(connection):
    return connection.cursor().execute("SELECT COUNT(*) FROM flyway_history.flyway_schema_history WHERE type='SQL' AND success=1").fetchone()[0] == EXPECTED_MIGRATIONS


def create_app(settings_factory=load_settings):
    app = FastAPI(title="Transit BI")
    @app.middleware('http')
    async def correlation(request,call_next):
        try:
            request_id=str(uuid.UUID(request.headers.get('X-Request-ID','')))
        except ValueError:
            request_id=str(uuid.uuid4())
        started=time.monotonic()
        response=await call_next(request)
        response.headers['X-Request-ID']=request_id
        print(event(event='request_finished',request_id=request_id,elapsed_seconds=time.monotonic()-started),flush=True)
        return response
    @app.get("/health/live")
    def live():
        return {"status":"alive"}
    @app.get("/health/ready")
    def ready():
        try:
            with closing(settings_factory().connect()) as connection:
                if migrations_ready(connection):
                    return {"status":"ready"}
        except Exception:
            pass
        return JSONResponse(status_code=503,content={"status":"unavailable"})
    return app


app = create_app()
