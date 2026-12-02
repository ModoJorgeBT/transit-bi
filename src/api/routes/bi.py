"""T-070..076: HTML BI equivalent, immutable snapshot, parameter-only SQL."""

from datetime import date
from uuid import UUID
from typing import Literal

from fastapi import Depends

from api import repository as db
from api.errors import ApiError
from api.routes.data import router,connection
from api.schemas import StrictBody


class DashboardResult(StrictBody):
    snapshot:dict
    metrics:dict
    zones:list[dict]
    daily:list[dict]
    hourly:list[dict]
    heatmap:list[dict]
    origins:list[dict]
    destinations:list[dict]
    routes:list[dict]
    payments:list[dict]
    quality_file:dict
    analysis:dict|None
    alerts:list[dict]
    alert_counts:dict
    alert_filters_exclude:list[str]
    limitations:list[str]


@router.get('/bi/dashboard',response_model=DashboardResult)
def dashboard(snapshot_id:UUID,date_from:date|None=None,date_to:date|None=None,pickup_location_id:int|None=None,dropoff_location_id:int|None=None,analysis_id:UUID|None=None,severity:Literal['high','medium']|None=None,rule_id:Literal['demand_hourly','amount_hourly','duration_hourly']|None=None,explanation_status:Literal['pending','pending_budget','succeeded','failed','skipped_disabled']|None=None,connection=Depends(connection)):
    metrics=db.metrics(connection,snapshot_id,date_from,date_to,pickup_location_id,dropoff_location_id)
    selected=metrics['filters']
    where='snapshot_id=? AND pickup_at>=? AND pickup_at<?'
    args=[str(snapshot_id),selected['date_from'],selected['date_to']]
    for key,value in [('pickup_zone_key',pickup_location_id),('dropoff_zone_key',dropoff_location_id)]:
        if value is not None:
            where+=' AND '+key+'=?'
            args.append(value)
    def grouped(columns,order,*,top=None):
        return db.many(connection,f'''SELECT {'TOP('+str(top)+')' if top else ''} {columns},COUNT_BIG(*) AS trips,
          SUM(CASE WHEN is_amount_eligible=1 THEN total_amount END) AS amount_usd,
          SUM(distance_miles) AS distance_sum,COUNT_BIG(distance_miles) AS distance_count,
          SUM(duration_minutes) AS duration_sum,COUNT_BIG(duration_minutes) AS duration_count
          FROM gold.vw_fact_trip WHERE {where} GROUP BY {columns} ORDER BY {order}''',*args)
    zones=db.many(connection,'SELECT zone_key,zone_name,borough FROM gold.vw_dim_zone ORDER BY zone_name')
    names={zone['zone_key']:zone for zone in zones}
    origins=grouped('pickup_zone_key','trips DESC,pickup_zone_key')
    destinations=grouped('dropoff_zone_key','trips DESC,dropoff_zone_key')
    routes=grouped('pickup_zone_key,dropoff_zone_key','trips DESC,pickup_zone_key,dropoff_zone_key',top=15)
    for rows in (origins,destinations,routes):
        for row in rows:
            for role in ('pickup','dropoff'):
                key=role+'_zone_key'
                if key in row:
                    row[role+'_zone']=names[row[key]]['zone_name']
    payments=grouped('payment_key','trips DESC,payment_key')
    labels={row['payment_key']:row['payment_name'] for row in db.many(connection,'SELECT * FROM gold.vw_dim_payment')}
    for row in payments:
        row['name']=labels.get(row['payment_key'],'Desconocido')
    quality=db.one(connection,'SELECT run_id,received_rows,accepted_rows,rejected_rows,observed_rows FROM ops.v_run_manifest WHERE snapshot_id=?',str(snapshot_id))
    quality['rules']=db.many(connection,'SELECT rule_id,severity,COUNT_BIG(*) AS affected_rows FROM silver.QualityIssue WHERE run_id=? GROUP BY rule_id,severity ORDER BY affected_rows DESC,rule_id',quality['run_id'])
    if analysis_id:
        analysis=db.one(connection,'SELECT analysis_id,snapshot_id,state,summary_json FROM ops.AnalysisRun WHERE analysis_id=?',str(analysis_id))
        if analysis['snapshot_id']!=str(snapshot_id):
            raise ApiError(422,'analysis_snapshot_mismatch')
    else:
        analysis=db.one(connection,"SELECT TOP(1) analysis_id,snapshot_id,state,summary_json FROM ops.AnalysisRun WHERE snapshot_id=? AND state='succeeded' ORDER BY finished_at_utc DESC,analysis_id DESC",str(snapshot_id),required=False)
    alerts=[]
    alert_counts={'total':0,'high':0,'medium':0}
    if analysis and analysis['state']=='succeeded':
        awhere='analysis_id=? AND bucket_start_local>=? AND bucket_start_local<?'
        aargs=[analysis['analysis_id'],selected['date_from'],selected['date_to']]
        if pickup_location_id is not None:
            awhere+=' AND pickup_zone_key=?'
            aargs.append(pickup_location_id)
        for column,value in [('severity',severity),('rule_id',rule_id),('explanation_state',explanation_status)]:
            if value is not None:
                awhere+=' AND '+column+'=?'
                aargs.append(value)
        alert_counts=db.one(connection,f"SELECT COUNT_BIG(*) AS total,COUNT_BIG(CASE WHEN severity='high' THEN 1 END) AS high,COUNT_BIG(CASE WHEN severity='medium' THEN 1 END) AS medium FROM gold.vw_fact_alert WHERE {awhere}",*aargs)
        alerts=db.many(connection,f'SELECT TOP(100) alert_id,rule_id,bucket_start_local,pickup_zone_key,severity,observed_value,baseline_median,relative_deviation,explanation_state FROM gold.vw_fact_alert WHERE {awhere} ORDER BY CASE severity WHEN \'high\' THEN 0 ELSE 1 END,bucket_start_local,pickup_zone_key,rule_id',*aargs)
        import json
        analysis['summary']=json.loads(analysis.pop('summary_json') or '{}')
        analysis['summary']['explanations']=db.explanation_summary(connection,analysis['analysis_id'])
    return {'snapshot':db.publication(connection,snapshot_id),'metrics':metrics,'zones':zones,
            'daily':grouped('pickup_date_key','pickup_date_key'),'hourly':grouped('pickup_time_key','pickup_time_key'),
            'heatmap':grouped('pickup_date_key,pickup_time_key','pickup_date_key,pickup_time_key'),
            'origins':origins,'destinations':destinations,'routes':routes,'payments':payments,
            'quality_file':quality,'analysis':analysis,'alerts':alerts,'alert_counts':alert_counts,'alert_filters_exclude':['dropoff_location_id','payment','vendor','rate'],
            'limitations':['Un mes aislado no demuestra estacionalidad anual.','Importes registrados no equivalen a utilidad.','Propinas: cobertura exclusiva de tarjeta.','IA: se muestran explicaciones persistidas, sin llamadas nuevas.','Calidad por regla corresponde al archivo completo.']}
