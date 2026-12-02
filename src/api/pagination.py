"""T-027/T-061: bounded opaque keyset cursor scoped to effective filters."""

import base64
from datetime import datetime
import hashlib
import json
from uuid import UUID

from api.errors import ApiError


def scope_hash(filters):
    return hashlib.sha256(json.dumps(filters,sort_keys=True,default=str,separators=(',',':')).encode()).hexdigest()


def encode(created,identifier,filters):
    payload={'at':created.isoformat(),'id':str(identifier),'scope':scope_hash(filters)}
    return base64.urlsafe_b64encode(json.dumps(payload,separators=(',',':')).encode()).decode().rstrip('=')


def decode(cursor,filters):
    try:
        if not isinstance(cursor,str) or len(cursor)>1024:
            raise ValueError()
        body=json.loads(base64.b64decode(cursor+'='*(-len(cursor)%4),altchars=b'-_',validate=True))
        if not isinstance(body,dict) or set(body)!={'at','id','scope'} or not all(isinstance(value,str) for value in body.values()) or body['scope']!=scope_hash(filters):
            raise ValueError()
        timestamp=datetime.fromisoformat(body['at'])
        if timestamp.tzinfo is not None:
            raise ValueError()
        return timestamp,str(UUID(body['id']))
    except (ValueError,TypeError,KeyError,UnicodeError):
        raise ApiError(422,'invalid_cursor') from None
