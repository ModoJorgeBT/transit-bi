"""T-026/T-027: exercise real ASGI transport, authentication and pre-SQL validation."""

import asyncio
from datetime import datetime
import json
from uuid import uuid4

import pytest

from api.app import create_app
from api.settings import Settings
from api.pagination import encode,decode
from api.errors import ApiError


def request(app,path,*,method='GET',body=None,token=None,key=None,query=''):
    messages=[]
    payload=body if isinstance(body,bytes) else json.dumps(body).encode() if body is not None else b''
    delivered=False
    async def receive():
        nonlocal delivered
        if not delivered:
            delivered=True
            return {'type':'http.request','body':payload,'more_body':False}
        await asyncio.sleep(3600)
    async def send(message):
        messages.append(message)
    headers=[(b'content-type',b'application/json')]
    if token:
        headers.append((b'authorization',('Bearer '+token).encode()))
    if key is not None:
        headers.append((b'idempotency-key',key.encode()))
    scope={'type':'http','http_version':'1.1','method':method,'scheme':'http','path':path,'raw_path':path.encode(),'query_string':query.encode(),'headers':headers,'server':('test',80),'client':('test',1),'root_path':''}
    async def execute():
        await asyncio.wait_for(app(scope,receive,send),timeout=30)
    asyncio.run(execute())
    start=next(m for m in messages if m['type']=='http.response.start')
    data=json.loads(b''.join(m.get('body',b'') for m in messages if m['type']=='http.response.body'))
    return start['status'],data,dict(start['headers'])


def app():
    settings=Settings(password='synthetic',reader_token='synthetic-reader',operator_token='synthetic-operator')
    return create_app(lambda:settings)


def test_authentication_precedes_body_parsing():
    status,data,_=request(app(),'/api/v1/ingestions',method='POST',body=b'not-json')
    assert status==401 and data['error']['code']=='unauthorized'
    assert request(app(),'/api/v1/jobs/'+str(uuid4()),token='wrong')[0]==401


def test_reader_cannot_post():
    assert request(app(),'/api/v1/ingestions',method='POST',body={},token='synthetic-reader',key='k')[0]==403


@pytest.mark.parametrize('body',[
    {'service':'green','period':'2024-01','source_mode':'official'},
    {'service':'yellow','period':'2024-13','source_mode':'official'},
    {'service':'yellow','period':'2024-01','source_mode':'local','local_filename':'../bad.parquet'},
    {'service':'yellow','period':'2024-01','source_mode':'official','password':'synthetic-sensitive'},
])
def test_validation_before_database(body):
    status,data,_=request(app(),'/api/v1/ingestions',method='POST',body=body,token='synthetic-operator',key='k')
    assert status==422 and 'synthetic-sensitive' not in json.dumps(data)


def test_uuid_and_body_limit_errors_uniform():
    assert request(app(),'/api/v1/jobs/not-a-uuid',token='synthetic-reader')[0]==422
    status,data,_=request(app(),'/api/v1/ingestions',method='POST',body=b'x'*65537,token='synthetic-operator',key='k')
    assert status==422 and data['error']['code']=='body_too_large'


def test_cursor_roundtrip_and_scope_rejection():
    identity=str(uuid4())
    filters={'analysis_id':identity}
    at=datetime(2024,1,1)
    cursor=encode(at,identity,filters)
    assert decode(cursor,filters)==(at,identity)
    for value,scope in [('not-base64',filters),(cursor,{'analysis_id':str(uuid4())})]:
        with pytest.raises(ApiError):
            decode(value,scope)


def test_openapi_protects_every_functional_operation():
    document=app().openapi()
    for path,operations in document['paths'].items():
        if path.startswith('/api/v1'):
            for operation in operations.values():
                assert operation['security']
                assert operation['responses']['422']['content']['application/json']['schema']['$ref'].endswith('/ErrorResponse')
                success=operation['responses'].get('200',operation['responses'].get('202'))
                assert success['content']['application/json']['schema']['$ref']
    assert document['components']['schemas']['Ingestion']['additionalProperties'] is False


@pytest.mark.parametrize('key',[None,'','x'*129])
def test_idempotency_header_required_and_bounded(key):
    response=request(app(),'/api/v1/ingestions',method='POST',body={'service':'yellow','period':'2024-01','source_mode':'official'},token='synthetic-operator',key=key)
    assert response[0]==422


def test_cors_disabled_by_default():
    response=request(app(),'/health/live')
    assert b'access-control-allow-origin' not in response[2]


@pytest.mark.parametrize('body',[
    {},{'prompt_version':'invented','model_config_id':'azure-foundry-gpt-4-1-mini-v1'},
    {'prompt_version':'v1','model_config_id':'invented'},
    {'prompt_version':'v1','model_config_id':'azure-foundry-gpt-4-1-mini-v1','sql':'select secret'},
])
def test_explanation_body_is_registered_and_strict(body):
    path='/api/v1/alerts/'+str(uuid4())+'/explanations'
    assert request(app(),path,method='POST',body=body,token='synthetic-operator',key='explain')[0]==422
