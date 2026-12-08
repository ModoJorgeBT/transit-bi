"""T-025: minimal service health; business endpoints stay in later tasks."""

from contextlib import closing
from pathlib import Path
import time
import uuid

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from starlette.exceptions import HTTPException
import pyodbc

from api.settings import load_settings
from monitoring.observability import event
from api.errors import ApiError,error_body
from api.routes.data import router
from api.routes import bi as _bi  # noqa: F401 -- registers dashboard route before include_router
from api.routes import chat as _chat  # noqa: F401 -- T-087 / CHAT-002
from api.security import authorize
from fastapi.security import HTTPAuthorizationCredentials

EXPECTED_MIGRATIONS = 20


def migrations_ready(connection):
    return connection.cursor().execute("SELECT COUNT(*) FROM flyway_history.flyway_schema_history WHERE type='SQL' AND success=1").fetchone()[0] == EXPECTED_MIGRATIONS


def create_app(settings_factory=load_settings):
    app = FastAPI(title="Transit BI")
    app.state.settings_factory=settings_factory
    app.include_router(router)
    assets=Path(__file__).parent/'static'
    app.mount('/assets',StaticFiles(directory=assets),name='assets')
    @app.get('/',include_in_schema=False)
    def dashboard_page():
        return FileResponse(assets/'index.html',headers={'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'self' vscode-webview:"})
    @app.exception_handler(ApiError)
    async def api_error(request,error):
        return JSONResponse(status_code=error.status,content=error_body(request,error.code,error.message))
    @app.exception_handler(RequestValidationError)
    async def invalid_request(request,error):
        return JSONResponse(status_code=422,content=error_body(request,'validation_error','Invalid request',[{'location':list(item['loc']),'type':item['type']} for item in error.errors()]))
    @app.exception_handler(HTTPException)
    async def http_error(request,error):
        return JSONResponse(status_code=error.status_code,content=error_body(request,'not_found' if error.status_code==404 else 'http_error','Request could not be completed'))
    @app.exception_handler(pyodbc.Error)
    async def database_error(request,error):
        return JSONResponse(status_code=503,content=error_body(request,'database_unavailable','Database unavailable'))
    @app.exception_handler(Exception)
    async def unexpected_error(request,error):
        return JSONResponse(status_code=500,content=error_body(request,'internal_error','Request could not be completed'))
    @app.middleware('http')
    async def correlation(request,call_next):
        try:
            request_id=str(uuid.UUID(request.headers.get('X-Request-ID','')))
        except ValueError:
            request_id=str(uuid.uuid4())
        request.state.request_id=request_id
        started=time.monotonic()
        if request.url.path.startswith('/api/v1'):
            raw=request.headers.get('Authorization','').split(' ',1)
            credentials=HTTPAuthorizationCredentials(scheme=raw[0],credentials=raw[1]) if len(raw)==2 and raw[1] else None
            try:
                request.state.api_role=authorize(request,credentials)
            except ApiError as failure:
                return JSONResponse(status_code=failure.status,content=error_body(request,failure.code,failure.message),headers={'WWW-Authenticate':'Bearer'} if failure.status==401 else None)
        if request.method=='POST':
            limit=settings_factory().api_max_body_bytes
            payload=bytearray()
            async for chunk in request.stream():
                if len(payload)+len(chunk)>limit:
                    return JSONResponse(status_code=422,content=error_body(request,'body_too_large','Request body exceeds limit'))
                payload.extend(chunk)
            request._body=bytes(payload)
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
