"""T-064/T-065: bounded native Copilot bridge and explicit test-only provider."""

from dataclasses import dataclass
import json
from pathlib import Path
import socket
import time
import urllib.error
import urllib.request
from uuid import uuid4

from ai_agent.evidence import serialize


class ProviderError(Exception):
    def __init__(self,code,*,transient=False):
        self.code,self.transient=code,transient
        super().__init__(code)


@dataclass
class Result:
    text:str
    input_tokens:int|None=None
    output_tokens:int|None=None
    attempts:int=1


PROVIDERS={'copilot_native','azure_openai_responses'}


def load_model(settings,config_id=None):
    registry=json.loads(Path(settings.ai_models_path).read_text(encoding='utf-8'))['models']
    identity=config_id or settings.ai_model_config_id
    if identity not in registry:
        raise ValueError('unknown_model_config')
    config=registry[identity]|{'model_config_id':identity}
    if config['provider'] not in PROVIDERS or (config['provider']=='azure_openai_responses' and not config.get('model')) or config['timeout_seconds']!=30 or not 0<config['max_output_tokens']<=800 or not 0<config['max_context_characters']<=6000 or config['max_attempts']!=3 or config['initial_explanations']!=20:
        raise ValueError('invalid_model_configuration')
    return config


class CopilotNative:
    """One narrow file exchange; no generic shell, CLI, API key or IDE automation."""
    def __init__(self,directory):
        self.directory=Path(directory)

    def complete(self,prompt,package,schema,config):
        if not config.get('model'):
            raise ProviderError('native_model_not_selected')
        self.directory.mkdir(parents=True,exist_ok=True)
        root=self.directory.resolve()
        if root!=self.directory.absolute() or self.directory.is_symlink():
            raise ProviderError('unsafe_bridge_path')
        identity=uuid4().hex
        request=root/(identity+'.request.json')
        response=root/(identity+'.response.json')
        envelope={'request_id':identity,'expires_at_epoch':time.time()+config['timeout_seconds'],'model':config['model'],'model_config_id':config['model_config_id'],'prompt':prompt,'package':package,'schema':schema,'max_output_tokens':config['max_output_tokens']}
        with request.open('x',encoding='utf-8') as stream:
            stream.write(serialize(envelope))
        deadline=time.monotonic()+config['timeout_seconds']
        while time.monotonic()<deadline:
            if response.is_file():
                if response.is_symlink() or response.resolve().parent!=root or response.stat().st_size>65536:
                    raise ProviderError('invalid_bridge_response')
                try:
                    result=json.loads(response.read_text(encoding='utf-8'))
                    if result['request_id']!=identity or result['model']!=config['model']:
                        raise ValueError()
                    if result.get('error_code'):
                        code=result['error_code']
                        raise ProviderError(code if code in {'authentication','quota','timeout','unavailable','output_limit'} else 'native_provider_failed',transient=code in {'quota','timeout','unavailable'})
                    tokens=result['output_tokens']
                    if not isinstance(tokens,int) or isinstance(tokens,bool) or not 0<=tokens<=config['max_output_tokens']:
                        raise ValueError()
                    return Result(result['text'],result.get('input_tokens'),tokens)
                except (KeyError,ValueError,TypeError):
                    raise ProviderError('invalid_bridge_response') from None
            time.sleep(0.1)
        raise ProviderError('timeout',transient=True)


EXPLANATION_JSON_SCHEMA={
    'type':'object',
    'additionalProperties':False,
    'required':['alert_id','summary','hypotheses','recommended_checks','limitations','evidence_refs'],
    'properties':{
        'alert_id':{'type':'string'},
        'summary':{'type':'string','maxLength':800},
        'hypotheses':{'type':'array','items':{'type':'string','maxLength':300},'maxItems':3},
        'recommended_checks':{'type':'array','items':{'type':'string','maxLength':300},'minItems':1,'maxItems':5},
        'limitations':{'type':'array','items':{'type':'string','maxLength':300},'minItems':1,'maxItems':5},
        'evidence_refs':{'type':'array','items':{'type':'string'},'minItems':1,'maxItems':30},
    },
}


def _post_azure(url,body,api_key,timeout):
    request=urllib.request.Request(url,data=json.dumps(body).encode('utf-8'),method='POST',headers={'Content-Type':'application/json','api-key':api_key})
    try:
        with urllib.request.urlopen(request,timeout=timeout) as response:
            return json.loads(response.read().decode('utf-8'))
    except urllib.error.HTTPError as failure:
        failure.read()
        raise ProviderError(_AZURE_STATUS_CODES.get(failure.code,'provider_failed'),transient=failure.code in {429,500,502,503,504}) from None
    except (TimeoutError,socket.timeout):
        raise ProviderError('timeout',transient=True) from None
    except urllib.error.URLError:
        raise ProviderError('unavailable',transient=True) from None
    except ValueError:
        raise ProviderError('invalid_bridge_response') from None


_AZURE_STATUS_CODES={401:'authentication',403:'authentication',429:'quota',500:'unavailable',502:'unavailable',503:'unavailable',504:'unavailable'}


class AzureResponses:
    """Azure AI Foundry Responses API with strict json_schema; the key only travels in the api-key header."""
    def __init__(self,endpoint,api_key,transport=_post_azure):
        self.endpoint=endpoint
        self.api_key=api_key
        self.transport=transport

    def complete(self,prompt,package,schema,config):
        if not config.get('model'):
            raise ProviderError('model_not_selected')
        body={
            'model':config['model'],
            'instructions':prompt,
            'input':'Responde en JSON con exactamente los campos del esquema.\n'+serialize(package),
            'max_output_tokens':config['max_output_tokens'],
            'text':{'format':{'type':'json_schema','name':'explanation','strict':True,'schema':EXPLANATION_JSON_SCHEMA}},
        }
        data=self.transport(self.endpoint,body,self.api_key,config['timeout_seconds'])
        if data.get('status')!='completed':
            incomplete=(data.get('incomplete_details') or {}).get('reason')
            raise ProviderError('output_limit' if incomplete=='max_output_tokens' else 'provider_failed')
        text=data.get('output_text')
        if text is None:
            text=''.join(part.get('text','') for item in data.get('output',[]) for part in item.get('content',[]) if part.get('type')=='output_text')
        usage=data.get('usage') or {}
        return Result(text,usage.get('input_tokens'),usage.get('output_tokens'))


class Simulated:
    """Synthetic outputs for tests only; not registered as a production model."""
    def __init__(self,failures=(),output=None):
        self.failures=list(failures)
        self.calls=0
        self.output=output

    def complete(self,prompt,package,schema,config):
        self.calls+=1
        if self.failures:
            raise self.failures.pop(0)
        payload={'alert_id':package['alert_id'],'summary':'Se observa una variación respecto al patrón de referencia.','hypotheses':['Podría existir un cambio de actividad, sin confirmación.'],'recommended_checks':['Revisar la calidad del procesamiento y el contexto de la zona.'],'limitations':['El análisis es retrospectivo y heurístico; no confirma causalidad.'],'evidence_refs':['observed_value','baseline_median']}
        return Result(self.output if self.output is not None else serialize(payload),150,100)


def invoke(provider,prompt,package,schema,config,*,sleep=time.sleep):
    if len(serialize(package))>config['max_context_characters']:
        raise ProviderError('context_limit')
    for attempt in range(1,config['max_attempts']+1):
        try:
            result=provider.complete(prompt,package,schema,config)
            if result.output_tokens is not None and result.output_tokens>config['max_output_tokens']:
                raise ProviderError('output_limit')
            result.attempts=attempt
            return result
        except ProviderError as failure:
            if not failure.transient or attempt==config['max_attempts']:
                failure.attempts=attempt
                raise
            sleep(2**(attempt-1))
