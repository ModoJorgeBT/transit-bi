"""T-027: errors expose controlled messages and locations, never input values/traces."""

class ApiError(Exception):
    def __init__(self,status,code,message=None):
        self.status,self.code,self.message=status,code,message or code.replace('_',' ')


def error_body(request,code,message,details=None):
    return {'error':{'code':code,'message':message,'details':details or []},'request_id':getattr(request.state,'request_id','unassigned')}
