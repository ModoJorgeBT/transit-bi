"""T-053..058: contractual examples, supports, reference exclusion and exact gates."""

from copy import deepcopy
from datetime import date,datetime
from fractions import Fraction

import pytest

from monitoring.anomalies.config import config_hash,load,schema
from monitoring.anomalies.reference import evaluate_bucket,evaluate_month
from monitoring.anomalies.statistics import assess,median

CONFIG=load('infra/docker/config/anomaly-v1.json')


@pytest.mark.parametrize('rule,reference,observed,severity',[
    ('demand_hourly',100,0,'high'),('demand_hourly',100,150,'medium'),
    ('amount_hourly',20,30,'medium'),('duration_hourly',10,20,'high')])
def test_contractual_alerts(rule,reference,observed,severity):
    result=evaluate_bucket({'value':observed,'support':30},[{'value':reference,'support':30} for _ in range(6)],rule,CONFIG)
    assert result['state']=='anomalous' and result['severity']==severity
    assert result['score'] is None and result['mad']==0


def test_normal_support_and_reference_boundaries():
    refs=[{'value':100,'support':30} for _ in range(6)]
    assert evaluate_bucket({'value':110,'support':0},refs,'demand_hourly',CONFIG)['state']=='normal'
    assert evaluate_bucket({'value':0,'support':0},refs[:5],'demand_hourly',CONFIG)['state']=='not_evaluable'
    assert evaluate_bucket({'value':30,'support':29},refs,'amount_hourly',CONFIG)['reason']=='insufficient_observed_support'
    assert evaluate_bucket({'value':30,'support':30},[{'value':20,'support':29}]*6,'amount_hourly',CONFIG)['state']=='not_evaluable'
    assert evaluate_bucket({'value':0,'support':0},[{'value':19,'support':19}]*6,'demand_hourly',CONFIG)['reason']=='low_reference_demand'


def test_exact_rational_relative_gate_and_reference_zero():
    rule=CONFIG['rules']['amount_hourly']
    result=assess(Fraction(65,3),[Fraction(50,3)]*6,rule,CONFIG)
    assert result['absolute_deviation']==5 and result['relative_deviation']==Fraction(3,10) and result['state']=='anomalous'
    zero=assess(5,[0]*6,rule,CONFIG)
    assert zero['relative_deviation'] is None and zero['state']=='anomalous'


def test_even_median_mad_and_score():
    assert median([1,2,3,4])==Fraction(5,2)
    assert median([1,3,2])==2
    result=assess(100,[18,19,20,20,21,22],CONFIG['rules']['amount_hourly'],CONFIG)
    assert result['mad']==1 and result['score']>5 and result['severity']=='high'


def test_full_grid_excludes_unknown_and_evaluated_date():
    data={(date(2024,1,day),8,1):{'trips':100} for day in range(1,32)}
    del data[(date(2024,1,15),8,1)]
    data[(date(2024,1,15),8,-1)]={'trips':999}
    evaluations=list(evaluate_month(data,2024,1,CONFIG,published=True))
    assert len(evaluations)==31*24*3
    target=next(e for e in evaluations if e['rule_id']=='demand_hourly' and e['bucket_start_local']==datetime(2024,1,15,8))
    assert target['observed_value']==0 and target['severity']=='high'
    assert all(r['bucket_start_local'].date()!=date(2024,1,15) and r['bucket_start_local'].weekday()<5 for r in target['references'])
    assert all(e['pickup_zone_key']!=-1 for e in evaluations)
    with pytest.raises(ValueError):
        list(evaluate_month(data,2024,1,CONFIG,published=False))


def test_configuration_hash_canonical_and_sensitive():
    changed=deepcopy(CONFIG)
    changed['rules']['amount_hourly']['absolute_threshold']=6
    assert config_hash(changed)!=config_hash(CONFIG)
    assert config_hash(dict(reversed(list(CONFIG.items()))))==config_hash(CONFIG)
    assert schema()['additionalProperties'] is False


def test_positive_mad_score_gate_and_exact_demand_median():
    result=assess(30,[0,0,20,20,40,40],CONFIG['rules']['amount_hourly'],CONFIG)
    assert result['absolute_deviation']==10 and result['relative_deviation']==Fraction(1,2)
    assert result['mad']==20 and abs(result['score'])<3.5 and result['state']=='normal'
    refs=[{'value':20,'support':20}]*6
    assert evaluate_bucket({'value':0,'support':0},refs,'demand_hourly',CONFIG)['severity']=='high'
