"""T-053: versioned rules and canonical hash, explicitly loaded."""

import hashlib
import json
from pathlib import Path

from jsonschema import Draft202012Validator


def schema():
    rule={'type':'object','additionalProperties':False,'required':['absolute_threshold','relative_threshold','metric','unit'],'properties':{'absolute_threshold':{'type':'number','minimum':0},'relative_threshold':{'type':'number','minimum':0},'metric':{'type':'string','minLength':1},'unit':{'type':'string','minLength':1}}}
    properties={'version':{'const':'anomaly-v1'},'analysis_mode':{'const':'retrospective'},'reference_buckets_minimum':{'type':'integer','minimum':6},'eligible_trips_minimum':{'type':'integer','minimum':30},'demand_reference_median_minimum':{'type':'number','minimum':20},'score_threshold':{'type':'number','minimum':0},'high_score_threshold':{'type':'number','minimum':0},'high_relative_threshold':{'type':'number','minimum':0},'rules':{'type':'object','additionalProperties':False,'required':['demand_hourly','amount_hourly','duration_hourly'],'properties':{name:rule for name in ('demand_hourly','amount_hourly','duration_hourly')}}}
    return {'$schema':'https://json-schema.org/draft/2020-12/schema','type':'object','additionalProperties':False,'required':list(properties),'properties':properties}


def config_hash(config):
    Draft202012Validator(schema()).validate(config)
    return hashlib.sha256(json.dumps(config,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def load(path):
    result=json.loads(Path(path).read_text(encoding='utf-8'))
    config_hash(result)
    return result
