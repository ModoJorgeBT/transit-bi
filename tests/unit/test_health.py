"""T-025: health ASGI semantics, no additional HTTP client dependency."""

import asyncio
import json
import uuid

from api.app import create_app


def request(app,path):
    messages=[]
    async def receive():
        return {'type':'http.request','body':b'','more_body':False}
    async def send(message):
        messages.append(message)
    asyncio.run(app({'type':'http','http_version':'1.1','method':'GET','scheme':'http','path':path,'raw_path':path.encode(),'query_string':b'','headers':[],'server':('test',80),'client':('test',1),'root_path':''},receive,send))
    status=next(m['status'] for m in messages if m['type']=='http.response.start')
    body=b''.join(m.get('body',b'') for m in messages if m['type']=='http.response.body')
    return status,json.loads(body)


def test_liveness_does_not_connect():
    def unavailable():
        raise AssertionError('Must not load providers')
    assert request(create_app(unavailable),'/health/live')==(200,{'status':'alive'})


def test_readiness_does_not_expose_exceptions():
    def unavailable():
        raise RuntimeError('synthetic-sensitive')
    assert request(create_app(unavailable),'/health/ready')==(503,{'status':'unavailable'})


def test_request_has_correlated_json_log(capsys):
    request(create_app(),'/health/live')
    record=json.loads(capsys.readouterr().out)
    assert record['event']=='request_finished'
    assert str(uuid.UUID(record['request_id']))==record['request_id']
