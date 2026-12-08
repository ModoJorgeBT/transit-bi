"""T-026: constant-time, environment-only operator and reader bearer tokens."""

import hmac
from fastapi import Depends,Request
from fastapi.security import HTTPAuthorizationCredentials,HTTPBearer

from api.errors import ApiError

bearer=HTTPBearer(auto_error=False)


def authorize(request:Request,credentials:HTTPAuthorizationCredentials|None=Depends(bearer)):
    if getattr(request.state,'api_role',None):
        return request.state.api_role
    if credentials is None or credentials.scheme.lower()!='bearer':
        raise ApiError(401,'unauthorized')
    settings=request.app.state.settings_factory()
    supplied=credentials.credentials.encode()
    operator=settings.operator_token.get_secret_value().encode()
    reader=settings.reader_token.get_secret_value().encode()
    if operator and reader and hmac.compare_digest(operator,reader):
        raise ApiError(503,'security_configuration_unavailable')
    is_operator=bool(operator) and hmac.compare_digest(supplied,operator)
    is_reader=bool(reader) and hmac.compare_digest(supplied,reader)
    if not (is_operator or is_reader):
        raise ApiError(401,'unauthorized')
    chat_question=request.method=='POST' and request.url.path=='/api/v1/bi/questions'
    if request.method!='GET' and not is_operator and not chat_question:
        raise ApiError(403,'forbidden')
    return 'operator' if is_operator else 'reader'
