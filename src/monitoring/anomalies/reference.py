"""T-054: complete only a published month's active resolved zones; no causal claims."""

from calendar import monthrange
from datetime import datetime,timedelta
from fractions import Fraction

from monitoring.anomalies.statistics import assess,median


def evaluate_bucket(observed,references,rule_id,config):
    minimum=config['eligible_trips_minimum']
    supported=[bucket for bucket in references if rule_id=='demand_hourly' or bucket['support']>=minimum]
    result={'state':'not_evaluable','severity':None,'reason':'insufficient_reference','observed_value':observed['value'] if rule_id=='demand_hourly' or observed['support'] else None,'observed_support':observed['support'],'reference_support':sum(b['support'] for b in supported),'references':supported}
    if rule_id!='demand_hourly' and observed['support']<minimum:
        return result|{'reason':'insufficient_observed_support'}
    if len(supported)<config['reference_buckets_minimum']:
        return result
    values=[b['value'] for b in supported]
    if rule_id=='demand_hourly' and median(values)<config['demand_reference_median_minimum']:
        return result|{'reason':'low_reference_demand'}
    return result|assess(observed['value'],values,config['rules'][rule_id],config)


def evaluate_month(aggregates,year,month,config,*,published):
    if not published:
        raise ValueError('snapshot_not_published')
    days=monthrange(year,month)[1]
    zones=sorted({key[2] for key in aggregates if key[2]!=-1})
    for zone in zones:
        for hour in range(24):
            buckets={rule:[] for rule in config['rules']}
            for day in range(1,days+1):
                start=datetime(year,month,day,hour)
                item=aggregates.get((start.date(),hour,zone),{})
                data={'demand_hourly':(item.get('trips',0),item.get('trips',0)),
                      'amount_hourly':(Fraction(item.get('amount_sum',0))/item['amount_count'] if item.get('amount_count') else Fraction(0),item.get('amount_count',0)),
                      'duration_hourly':(Fraction(item.get('duration_sum_seconds',0))/60/item['duration_count'] if item.get('duration_count') else Fraction(0),item.get('duration_count',0))}
                for rule,(value,support) in data.items():
                    buckets[rule].append({'bucket_start_local':start,'value':value,'support':support})
            for rule,items in buckets.items():
                for observed in items:
                    start=observed['bucket_start_local']
                    references=[b for b in items if b is not observed and (b['bucket_start_local'].weekday()<5)==(start.weekday()<5)]
                    result=evaluate_bucket(observed,references,rule,config)
                    yield result|{'rule_id':rule,'pickup_zone_key':zone,'bucket_start_local':start,'bucket_end_local':start+timedelta(hours=1),'metric':config['rules'][rule]['metric'],'unit':config['rules'][rule]['unit']}
