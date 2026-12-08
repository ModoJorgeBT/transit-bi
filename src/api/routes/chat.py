"""T-087 / OB-004, OB-007 / CHAT-001..005: enqueue only; Azure runs in worker."""

from datetime import date
import hashlib
import json
from uuid import UUID

from fastapi import Depends, Header, Request
from pydantic import Field, field_validator

from api import repository as db
from api.errors import ApiError
from api.routes.data import connection, router
from api.schemas import StrictBody


class ChatQuestion(StrictBody):
    snapshot_id: UUID
    question: str = Field(min_length=3, max_length=500)
    date_from: date
    date_to: date
    pickup_location_id: int | None = None
    dropoff_location_id: int | None = None

    @field_validator('snapshot_id', mode='before')
    @classmethod
    def uuid_from_json(cls, value):
        if isinstance(value, str):
            return UUID(value)
        return value

    @field_validator('date_from', 'date_to', mode='before')
    @classmethod
    def date_from_json(cls, value):
        if isinstance(value, str) and len(value) == 10:
            return date.fromisoformat(value)
        return value

    @field_validator('question')
    @classmethod
    def meaningful(cls, value):
        value = value.strip()
        if len(value) < 3 or any(ord(c) < 32 for c in value):
            raise ValueError('invalid_question')
        return value

    @field_validator('date_to')
    @classmethod
    def ordered(cls, value, info):
        if info.data.get('date_from') and value <= info.data['date_from']:
            raise ValueError('invalid_date_range')
        return value


class ChatQueued(StrictBody):
    job_id: str
    status: str
    reused: bool


class ChatResult(StrictBody):
    job_id: str
    snapshot_id: str
    status: str
    error_code: str | None
    result: dict | None


class ChatAvailability(StrictBody):
    enabled: bool
    daily_limit: int


@router.get('/bi/chat', response_model=ChatAvailability)
def availability(request: Request):
    return {'enabled': request.app.state.settings_factory().chat_enabled, 'daily_limit': 20}


@router.post('/bi/questions', status_code=202, response_model=ChatQueued)
def ask(body: ChatQuestion, request: Request, idempotency_key: str = Header(min_length=1, max_length=128),
        connection=Depends(connection)):
    if not request.app.state.settings_factory().chat_enabled:
        raise ApiError(503, 'chat_disabled', 'El chat está deshabilitado en este entorno.')
    parameters = body.model_dump(mode='json')
    canonical = json.dumps(parameters, sort_keys=True, separators=(',', ':'), ensure_ascii=False)
    key_hash = hashlib.sha256(('/api/v1/bi/questions\0' + idempotency_key).encode()).hexdigest()
    body_hash = hashlib.sha256(canonical.encode()).hexdigest()
    # Validate publication, calendar and zones with cheap lookups, without scanning trips.
    from ingestion.periods import bounds
    publication = db.publication(connection, body.snapshot_id)
    first, last = bounds(publication['period'][:7])
    if not first.date() <= body.date_from < body.date_to <= last.date():
        raise ApiError(422, 'invalid_date_range')
    for zone in (body.pickup_location_id, body.dropoff_location_id):
        if zone is not None and db.one(connection, 'SELECT zone_key FROM gold.dim_zone WHERE zone_key=?', zone, required=False) is None:
            raise ApiError(422, 'unknown_zone')
    try:
        row = db.one(connection, 'EXEC ops.usp_chat_enqueue @key_hash=?,@body_hash=?,@parameters=?,@snapshot_id=?',
                     key_hash, body_hash, canonical, str(body.snapshot_id))
        connection.commit()
        row['reused'] = bool(row['reused'])
        return row
    except Exception as failure:
        connection.rollback()
        message = str(failure)
        if 'idempotency_conflict' in message:
            raise ApiError(409, 'idempotency_conflict') from None
        if 'chat_daily_budget' in message:
            raise ApiError(429, 'chat_daily_budget', 'Se alcanzó el límite compartido de 20 preguntas nuevas por día UTC.') from None
        raise ApiError(503, 'queue_unavailable') from None


@router.get('/bi/questions/{job_id}', response_model=ChatResult)
def answer(job_id: UUID, connection=Depends(connection)):
    row = db.one(connection, '''SELECT q.job_id,q.snapshot_id,j.state AS status,j.error_code,q.result_json
        FROM ops.ChatQuestion q JOIN ops.Job j ON j.job_id=q.job_id WHERE q.job_id=?''', str(job_id))
    raw = row.pop('result_json')
    row['result'] = json.loads(raw) if raw else None
    return row
