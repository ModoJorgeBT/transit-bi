"""T-064/T-065: bounded native Copilot bridge and explicit test-only provider."""

from dataclasses import dataclass
import json
from pathlib import Path
import time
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
