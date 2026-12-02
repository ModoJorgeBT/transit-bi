"""T-048..052/T-060..061: endpoints validate/enqueue/read; no heavy processing."""

from contextlib import closing
from datetime import date,datetime
import json
from typing import Literal
from uuid import UUID

from fastapi import APIRouter,Depends,Header,Query,Request,Response

from api.errors import ApiError
from api import pagination,repository as db
from api.schemas import (Analysis,Ingestion,Period,PeriodPage,ExplanationRequest,ErrorResponse,Enqueued,JobResult,RunResult,
    QualityResult,PublicationResult,MetricsResult,AnalysisResult,AlertPage,AlertDetail)
from api.security import authorize
from monitoring.anomalies.config import load

router=APIRouter(prefix='/api/v1',dependencies=[Depends(authorize)],responses={code:{'model':ErrorResponse} for code in (401,403,404,409,422,503)})


def connection(request:Request):
    class LazyConnection:
        opened=None
        def cursor(self):
            if self.opened is None:
                self.opened=request.app.state.settings_factory().connect()
            return self.opened.cursor()
        def commit(self):
            if self.opened:
                self.opened.commit()
        def rollback(self):
            if self.opened:
                self.opened.rollback()
        def close(self):
            if self.opened:
                self.opened.close()
    with closing(LazyConnection()) as opened:
        yield opened


def post_result(row,response):
    response.status_code=200 if row['status']=='succeeded' else 202
    response.headers['Location']='/api/v1/jobs/'+row['job_id']
    return row


@router.post('/ingestions',status_code=202,response_model=Enqueued,responses={200:{'model':Enqueued}})
def ingest(body:Ingestion,response:Response,idempotency_key:str=Header(min_length=1,max_length=128),connection=Depends(connection)):
    return post_result(db.enqueue(connection,'/api/v1/ingestions',idempotency_key,'ingestion',body.model_dump(mode='json')),response)


@router.get('/jobs/{job_id}',response_model=JobResult)
def get_job(job_id:UUID,connection=Depends(connection)):
    result=db.one(connection,'SELECT job_id,job_type,state,phase,attempts,created_at_utc,started_at_utc,finished_at_utc,error_code FROM ops.Job WHERE job_id=?',str(job_id))
    result['run_id']=(db.one(connection,'SELECT TOP(1) run_id FROM ops.v_run_manifest WHERE job_id=? ORDER BY started_at_utc DESC',str(job_id),required=False) or {}).get('run_id')
    result['analysis_id']=(db.one(connection,'SELECT TOP(1) analysis_id FROM ops.AnalysisRun WHERE job_id=? ORDER BY started_at_utc DESC',str(job_id),required=False) or {}).get('analysis_id')
    result['phase']=result['phase'] or result['state']
    return result


@router.get('/runs/{run_id}',response_model=RunResult)
def get_run(run_id:UUID,connection=Depends(connection)):
    return db.one(connection,'SELECT run_id,source_file_id,job_id,state,transformation_version,quality_version,code_commit,received_rows,silver_rows,accepted_rows,rejected_rows,observed_rows,gold_trip_rows,started_at_utc,finished_at_utc,file_name,sha256,service,period,provenance,bytes,contract_version,snapshot_id,is_active,published_at_utc FROM ops.v_run_manifest WHERE run_id=?',str(run_id))


@router.get('/runs/{run_id}/quality',response_model=QualityResult)
def quality(run_id:UUID,connection=Depends(connection)):
    run=get_run(run_id,connection)
    rules=db.many(connection,'SELECT rule_id,severity,COUNT_BIG(*) AS affected_rows FROM silver.QualityIssue WHERE run_id=? GROUP BY rule_id,severity ORDER BY rule_id',str(run_id))
    received=run['received_rows']
    return {'run_id':str(run_id),'received_rows':received,'accepted_rows':run['accepted_rows'],'rejected_rows':run['rejected_rows'],'observed_rows':run['observed_rows'],'rejection_rate':run['rejected_rows']/received if received else None,'reconciled':received==run['accepted_rows']+run['rejected_rows'] and run['silver_rows']==received,'rules':rules}


@router.get('/publications',response_model=PublicationResult)
def active(service:Literal['yellow']='yellow',period:Period='2024-01',connection=Depends(connection)):
    row=db.one(connection,'SELECT snapshot_id,run_id,published_at_utc,catalog_version,transformation_version,quality_version FROM ops.v_run_manifest WHERE service=? AND period=? AND is_active=1',service,period+'-01')
    row['analysis']=db.one(connection,'SELECT TOP(1) analysis_id,state,rules_version FROM ops.AnalysisRun WHERE snapshot_id=? ORDER BY started_at_utc DESC,analysis_id DESC',row['snapshot_id'],required=False)
    return row


@router.get('/periods',response_model=PeriodPage)
def periods(limit:int=Query(100,ge=1,le=100),cursor:str|None=None,connection=Depends(connection)):
    where="service='yellow' AND is_active=1"
    args=[]
    scope={'resource':'published_periods','service':'yellow'}
    if cursor:
        at,identity=pagination.decode(cursor,scope)
        where+=' AND (published_at_utc<? OR (published_at_utc=? AND snapshot_id<?))'
        args.extend((at,at,identity))
    rows=db.many(connection,'SELECT TOP(?) snapshot_id,period,published_at_utc,run_id FROM ops.Publication WHERE '+where+' ORDER BY published_at_utc DESC,snapshot_id DESC',limit+1,*args)
    next_cursor=None
    if len(rows)>limit:
        rows=rows[:limit]
        last=rows[-1]
        next_cursor=pagination.encode(datetime.fromisoformat(last['published_at_utc'].rstrip('Z')),last['snapshot_id'],scope)
    for row in rows:
        row['period']=row['period'][:7]
    return {'items':rows,'next_cursor':next_cursor}


@router.get('/metrics',response_model=MetricsResult)
def metrics(snapshot_id:UUID,date_from:date|None=None,date_to:date|None=None,pickup_location_id:int|None=None,dropoff_location_id:int|None=None,connection=Depends(connection)):
    return db.metrics(connection,snapshot_id,date_from,date_to,pickup_location_id,dropoff_location_id)


@router.post('/analyses',status_code=202,response_model=Enqueued,responses={200:{'model':Enqueued}})
def analyse(body:Analysis,request:Request,response:Response,idempotency_key:str=Header(min_length=1,max_length=128),connection=Depends(connection)):
    if db.one(connection,'SELECT snapshot_id FROM ops.Publication WHERE snapshot_id=?',str(body.snapshot_id),required=False) is None:
        raise ApiError(409,'snapshot_not_published')
    config=load(request.app.state.settings_factory().anomaly_config)
    return post_result(db.enqueue(connection,'/api/v1/analyses',idempotency_key,'analysis',body.model_dump(mode='json'),config=config),response)


@router.get('/analyses/{analysis_id}',response_model=AnalysisResult)
def get_analysis(analysis_id:UUID,connection=Depends(connection)):
    row=db.one(connection,'SELECT analysis_id,snapshot_id,job_id,state,rules_version,config_hash,config_json,started_at_utc,finished_at_utc,summary_json,unknown_zone_trips FROM ops.AnalysisRun WHERE analysis_id=?',str(analysis_id))
    row['configuration']=json.loads(row.pop('config_json'))
    row['summary']=json.loads(row.pop('summary_json') or '{}')
    row['summary']['explanations']=db.explanation_summary(connection,analysis_id)
    row['analysis_mode']='retrospective'
    return row


EXPLANATION="OUTER APPLY(SELECT TOP(1) state FROM ops.AlertExplanation x WHERE x.alert_id=a.alert_id ORDER BY CASE WHEN state='succeeded' THEN 0 ELSE 1 END,created_at_utc DESC,explanation_id DESC)x"


@router.get('/alerts',response_model=AlertPage)
def alerts(analysis_id:UUID,severity:Literal['medium','high']|None=None,rule_id:Literal['demand_hourly','amount_hourly','duration_hourly']|None=None,explanation_status:Literal['pending','pending_budget','succeeded','failed','skipped_disabled']|None=None,limit:int=Query(50,ge=1,le=100),cursor:str|None=None,connection=Depends(connection)):
    analysis=get_analysis(analysis_id,connection)
    filters={'analysis_id':str(analysis_id),'severity':severity,'rule_id':rule_id,'explanation_status':explanation_status}
    boundary=pagination.decode(cursor,filters) if cursor else None
    if analysis['state']!='succeeded':
        return {'items':[],'next_cursor':None}
    where='a.analysis_id=?'
    args=[str(analysis_id)]
    for field,value in [('a.severity',severity),('a.rule_id',rule_id),("COALESCE(x.state,'pending')",explanation_status)]:
        if value is not None:
            where+=' AND '+field+'=?'
            args.append(value)
    if boundary:
        where+=' AND (a.created_at_utc>? OR (a.created_at_utc=? AND a.alert_id>?))'
        args.extend((boundary[0],boundary[0],boundary[1]))
    items=db.many(connection,f"SELECT TOP(?) a.alert_id,a.analysis_id,a.rule_id,a.bucket_start_local,a.pickup_zone_key,a.severity,a.created_at_utc,COALESCE(x.state,'pending') AS explanation_state FROM ops.Alert a {EXPLANATION} WHERE {where} ORDER BY a.created_at_utc,a.alert_id",limit+1,*args)
    next_cursor=None
    if len(items)>limit:
        items=items[:limit]
        from datetime import datetime
        last=items[-1]
        next_cursor=pagination.encode(datetime.fromisoformat(last['created_at_utc'].rstrip('Z')),last['alert_id'],filters)
    return {'items':items,'next_cursor':next_cursor}


@router.get('/alerts/{alert_id}',response_model=AlertDetail)
def detail(alert_id:UUID,connection=Depends(connection)):
    row=db.one(connection,'SELECT * FROM ops.v_alert_evidence WHERE alert_id=?',str(alert_id))
    explanation=db.one(connection,"SELECT TOP(1) state,provider,model,prompt_version,explanation_json,created_at_utc FROM ops.AlertExplanation WHERE alert_id=? ORDER BY CASE WHEN state='succeeded' THEN 0 ELSE 1 END,created_at_utc DESC,explanation_id DESC",str(alert_id),required=False)
    for key in ('thresholds_json','reference_bucket_dates','reference_values','eligible_population','evidence_json'):
        row[key.removesuffix('_json')]=json.loads(row.pop(key) or '{}')
    row['explanation']=explanation
    if explanation:
        row['explanation_state']=explanation['state']
        explanation['content']=json.loads(explanation.pop('explanation_json') or '{}')
    return row


@router.post('/alerts/{alert_id}/explanations',status_code=202,response_model=Enqueued,responses={200:{'model':Enqueued}})
def explain(alert_id:UUID,body:ExplanationRequest,response:Response,idempotency_key:str=Header(min_length=1,max_length=128),connection=Depends(connection)):
    return post_result(db.enqueue(connection,f'/api/v1/alerts/{alert_id}/explanations',idempotency_key,'explanation',{'alert_id':str(alert_id),**body.model_dump()}),response)

