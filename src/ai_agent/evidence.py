"""T-062 / IA-001,004 / SEG-007: project only whitelisted aggregates."""

import hashlib
import json
from uuid import UUID

from api.repository import one

FIELDS=('rule_id','ruleset_version','bucket_start_local','bucket_end_local','location_id',
        'metric','unit','observed_value','baseline_median','baseline_mad','robust_score',
        'absolute_deviation','relative_deviation','observed_support','reference_support',
        'reference_bucket_count','direction','severity','attention_level','analysis_mode')


def serialize(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)


def digest(value):
    return hashlib.sha256(serialize(value).encode()).hexdigest()


def build(connection,alert_id,*,max_characters=6000):
    row=one(connection,'SELECT * FROM ops.v_alert_evidence WHERE alert_id=?',str(UUID(str(alert_id))))
    zone=one(connection,'SELECT zone_name,borough FROM gold.dim_zone WHERE zone_key=?',row['location_id'])
    quality=one(connection,'SELECT r.received_rows,r.rejected_rows,r.observed_rows FROM ops.v_run_manifest r WHERE snapshot_id=?',row['snapshot_id'])
    data={key:row[key] for key in FIELDS}
    data['thresholds']=json.loads(row['thresholds_json'])
    package={'alert_id':str(UUID(str(alert_id))),'snapshot_id':row['snapshot_id'],'evidence':data,
             'zone':{'name':zone['zone_name'][:200],'borough':zone['borough'][:100]},
             'metric_definition':{'demand_hourly':'Viajes aceptados registrados; no demanda no atendida.',
                'amount_hourly':'Promedio del importe total no nulo y no negativo de viajes aceptados.',
                'duration_hourly':'Duración media positiva en minutos de viajes aceptados.'}.get(row['rule_id'],'Métrica determinista registrada.'),
             'quality':{key:quality[key] for key in ('received_rows','rejected_rows','observed_rows')},
             'evidence_refs':list(data)}
    if not 0<max_characters<=6000 or len(serialize(package))>max_characters:
        raise ValueError('context_limit')
    return package


def template(package):
    evidence=package['evidence']
    return {'origin':'template','summary':f"Regla {evidence['rule_id']}: observado {evidence['observed_value']}; referencia {evidence['baseline_median']}; severidad {evidence['severity']}. Análisis retrospectivo; requiere revisión.",'alert_id':package['alert_id']}
