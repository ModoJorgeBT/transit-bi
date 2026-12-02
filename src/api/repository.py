"""Parameter-only API SQL access. No SQL text or identifiers come from requests."""

from datetime import date,datetime,timedelta
from decimal import Decimal
import hashlib
import json
import math
from uuid import UUID

from api.errors import ApiError


def json_value(value,key=''):
    if isinstance(value,Decimal):
        result=float(value)
        if not math.isfinite(result):
            raise ApiError(503,'numeric_result_unavailable')
        return result
    if isinstance(value,datetime):
        return value.isoformat()+('Z' if key.endswith('_utc') else '')
    if isinstance(value,date):
        return value.isoformat()
    if isinstance(value,UUID):
        return str(value)
    if isinstance(value,str) and key.endswith('_id'):
        try:
            return str(UUID(value))
        except ValueError:
            pass
    return value


def one(connection,sql,*params,required=True):
    cursor=connection.cursor()
    cursor.execute(sql,*params)
    row=cursor.fetchone()
    result={column[0]:json_value(value,column[0]) for column,value in zip(cursor.description,row,strict=True)} if row else None
    cursor.close()
    if result is None and required:
        raise ApiError(404,'not_found')
    return result


def many(connection,sql,*params):
    cursor=connection.cursor()
    cursor.execute(sql,*params)
    columns=[c[0] for c in cursor.description]
    result=[{key:json_value(value,key) for key,value in zip(columns,row,strict=True)} for row in cursor]
    cursor.close()
    return result


def enqueue(connection,endpoint,key,kind,body,*,config=None):
    canonical=json.dumps(body,sort_keys=True,separators=(',',':'))
    key_hash=hashlib.sha256((endpoint+'\0'+key).encode()).hexdigest()
    body_hash=hashlib.sha256(canonical.encode()).hexdigest()
    from monitoring.anomalies.config import config_hash
    try:
        row=one(connection,'EXEC ops.usp_api_enqueue @key_hash=?,@body_hash=?,@kind=?,@parameters=?,@snapshot_id=?,@config_hash=?,@rules_version=?,@config_json=?',key_hash,body_hash,kind,canonical,body.get('snapshot_id'),config_hash(config) if config else None,config['version'] if config else None,json.dumps(config) if config else None)
        connection.commit()
        row['reused']=bool(row['reused'])
        row['status']=row.pop('state')
        return row
    except ApiError:
        connection.rollback()
        raise
    except Exception as failure:
        connection.rollback()
        if 'idempotency_conflict' in str(failure):
            raise ApiError(409,'idempotency_conflict') from None
        if 'snapshot_not_published' in str(failure):
            raise ApiError(409,'snapshot_not_published') from None
        if 'alert_not_found' in str(failure):
            raise ApiError(404,'alert_not_found') from None
        raise ApiError(503,'queue_unavailable') from None


def publication(connection,snapshot_id):
    return one(connection,'SELECT snapshot_id,run_id,service,period,catalog_version,published_at_utc,is_active FROM ops.v_run_manifest WHERE snapshot_id=? AND state=\'succeeded\'',str(snapshot_id))


def explanation_summary(connection,analysis_id):
    rows=many(connection,'SELECT explanation_state,COUNT_BIG(*) AS alerts FROM gold.vw_fact_alert WHERE analysis_id=? GROUP BY explanation_state',str(analysis_id))
    return {row['explanation_state']:row['alerts'] for row in rows}


def metrics(connection,snapshot_id,start=None,end=None,pickup=None,dropoff=None):
    published=publication(connection,snapshot_id)
    period=date.fromisoformat(published['period'])
    first=period
    last=(period.replace(day=28)+timedelta(days=4)).replace(day=1)
    start,end=start or first,end or last
    if not first<=start<end<=last:
        raise ApiError(422,'invalid_date_range')
    for zone in (pickup,dropoff):
        if zone is not None and one(connection,'SELECT zone_key FROM gold.dim_zone WHERE zone_key=?',zone,required=False) is None:
            raise ApiError(422,'unknown_zone')
    where='snapshot_id=? AND pickup_at>=? AND pickup_at<?'
    args=[str(snapshot_id),start,end]
    if pickup is not None:
        where+=' AND pickup_zone_key=?'
        args.append(pickup)
    if dropoff is not None:
        where+=' AND dropoff_zone_key=?'
        args.append(dropoff)
    values=one(connection,f'''SELECT COUNT_BIG(*) AS accepted_trips,
      COUNT_BIG(CASE WHEN total_amount>=0 THEN 1 END) AS amount_count,
      SUM(CASE WHEN total_amount>=0 THEN total_amount END) AS total_amount,
      COUNT_BIG(CASE WHEN distance_miles>=0 THEN 1 END) AS distance_count,
      SUM(CASE WHEN distance_miles>=0 THEN distance_miles END) AS distance_sum,
      COUNT_BIG(CASE WHEN duration_seconds>0 THEN 1 END) AS duration_count,
      SUM(CASE WHEN duration_seconds>0 THEN CONVERT(DECIMAL(38,6),duration_seconds)/60 END) AS duration_sum,
      SUM(CASE WHEN total_amount>=0 AND distance_miles>0 THEN total_amount END) AS common_amount,
      SUM(CASE WHEN total_amount>=0 AND distance_miles>0 THEN distance_miles END) AS common_distance,
      SUM(CASE WHEN payment_type=1 AND tip_amount>=0 AND fare_amount>0 THEN tip_amount END) AS card_tips,
      SUM(CASE WHEN payment_type=1 AND tip_amount>=0 AND fare_amount>0 THEN fare_amount END) AS card_fares
      FROM gold.v_metric_source WHERE {where}''',*args)
    qwhere=where.replace('pickup_at','pickup_date')
    quality=one(connection,f'''SELECT COUNT_BIG(*) AS registered_rows,
      COUNT_BIG(CASE WHEN is_eligible=0 THEN 1 END) AS rejected_rows,
      COUNT_BIG(CASE WHEN has_quality_issue=1 THEN 1 END) AS observed_rows
      FROM gold.v_metric_quality WHERE {qwhere}''',*args)
    def ratio(a,b):
        return a/b if a is not None and b not in (None,0) else None
    result={**quality,'accepted_trips':values['accepted_trips'],'quality_issue_rate':ratio(quality['observed_rows'],quality['registered_rows']),
            'amount_eligible_trips':values['amount_count'],'total_amount_usd':values['total_amount'],'average_amount_usd':ratio(values['total_amount'],values['amount_count']),
            'average_distance_miles':ratio(values['distance_sum'],values['distance_count']),'average_duration_minutes':ratio(values['duration_sum'],values['duration_count']),
            'amount_per_mile_usd':ratio(values['common_amount'],values['common_distance']),'card_tips_usd':values['card_tips'],'card_tip_rate':ratio(values['card_tips'],values['card_fares'])}
    return {'snapshot_id':str(snapshot_id),'filters':{'date_from':start.isoformat(),'date_to':end.isoformat(),'pickup_location_id':pickup,'dropoff_location_id':dropoff},'units':{'amount':'USD','distance':'miles','duration':'minutes'},'metrics':result,'denominators':{'quality_issue_rate':quality['registered_rows'],'average_amount_usd':values['amount_count'],'average_distance_miles':values['distance_count'],'average_duration_minutes':values['duration_count'],'amount_per_mile_usd':values['common_distance'],'card_tip_rate':values['card_fares']}}
