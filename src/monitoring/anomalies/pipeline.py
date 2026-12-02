"""T-059: atomic deterministic evaluations and alerts for a published snapshot."""

from contextlib import closing
from decimal import Decimal,localcontext
from fractions import Fraction
import hashlib
import json
import uuid

from monitoring.anomalies.config import load,config_hash
from monitoring.anomalies.reference import evaluate_month


def number(value):
    if value is None:
        return None
    with localcontext() as context:
        context.prec=50
        result=Decimal(value.numerator)/Decimal(value.denominator) if isinstance(value,Fraction) else Decimal(str(value))
        return result.quantize(Decimal('0.0000000001'))


def json_number(value):
    return float(value) if value is not None else None


def analyse(settings,parameters,*,job_context=None,config_override=None):
    config=config_override or load(settings.anomaly_config)
    digest=config_hash(config)
    snapshot_id=str(parameters['snapshot_id'])
    with closing(settings.connect()) as connection:
        cursor=connection.cursor()
        lock='analysis:'+snapshot_id+':'+digest
        cursor.execute("DECLARE @r INT; EXEC @r=sys.sp_getapplock @Resource=?,@LockMode='Exclusive',@LockOwner='Session',@LockTimeout=15000; IF @r<0 THROW 50400,'analysis_lock',1;",lock)
        connection.commit()
        try:
            snapshot=cursor.execute("SELECT p.period FROM ops.Publication p JOIN ops.IngestionRun r ON r.run_id=p.run_id WHERE p.snapshot_id=? AND r.state='succeeded'",snapshot_id).fetchone()
            if not snapshot:
                raise ValueError('snapshot_not_published')
            existing=cursor.execute('SELECT analysis_id,state,summary_json FROM ops.AnalysisRun WHERE snapshot_id=? AND config_hash=?',snapshot_id,digest).fetchone()
            if existing and existing[1]=='succeeded':
                connection.commit()
                return {'analysis_id':str(uuid.UUID(str(existing[0]))),'reused':True,**json.loads(existing[2] or '{}')}
            analysis_id=str(uuid.UUID(str(existing[0]))) if existing else str(uuid.uuid4())
            if existing:
                if cursor.execute('SELECT TOP(1) 1 FROM gold.FactAnomalyEvaluation WHERE analysis_id=?',analysis_id).fetchone():
                    raise ValueError('incomplete_analysis_requires_review')
                cursor.execute("UPDATE ops.AnalysisRun SET state='running',finished_at_utc=NULL WHERE analysis_id=?",analysis_id)
            else:
                cursor.execute("INSERT ops.AnalysisRun(analysis_id,snapshot_id,rules_version,config_hash,config_json,state,job_id) VALUES(?,?,?,?,?,'running',?)",analysis_id,snapshot_id,config['version'],digest,json.dumps(config),job_context[0] if job_context else None)
            connection.commit()
            # Gold snapshots are immutable: zeros only complete this published month.
            grouped=cursor.execute("""SELECT CONVERT(DATE,pickup_at),DATEPART(HOUR,pickup_at),pickup_zone_key,COUNT_BIG(*),
                SUM(CASE WHEN total_amount>=0 THEN total_amount ELSE 0 END),COUNT_BIG(CASE WHEN total_amount>=0 THEN 1 END),
                SUM(CASE WHEN duration_seconds>0 THEN CONVERT(DECIMAL(38,0),duration_seconds) ELSE 0 END),COUNT_BIG(CASE WHEN duration_seconds>0 THEN 1 END)
                FROM gold.FactTripSnapshot WHERE snapshot_id=? GROUP BY CONVERT(DATE,pickup_at),DATEPART(HOUR,pickup_at),pickup_zone_key""",snapshot_id).fetchall()
            aggregates={(row[0],row[1],row[2]):{'trips':row[3],'amount_sum':row[4],'amount_count':row[5],'duration_sum_seconds':row[6],'duration_count':row[7]} for row in grouped}
            unknown=sum(v['trips'] for k,v in aggregates.items() if k[2]==-1)
            summary={'normal':0,'anomalous':0,'not_evaluable':0,'alerts':0,'unknown_zone_trips':unknown,'analysis_mode':'retrospective','config_hash':digest,'explanations':{'skipped_disabled':0}}
            evaluations,alerts,explanations=[],[],[]
            writer=connection.cursor()
            writer.fast_executemany=True
            def flush():
                if evaluations:
                    writer.executemany("""INSERT gold.FactAnomalyEvaluation(analysis_id,rule_id,bucket_start_local,pickup_zone_key,state,support_count,reference_count,observed_value,reference_value,median_value,mad,score,absolute_deviation,relative_deviation,threshold,direction,severity,reference_bucket_dates,reference_values,eligible_population,evidence_json,decision_reason,rules_version,metric,unit,reference_support,thresholds_json)
                        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",evaluations)
                    evaluations.clear()
                if alerts:
                    writer.executemany('INSERT ops.Alert(alert_id,analysis_id,rule_id,bucket_start_local,pickup_zone_key,severity) VALUES(?,?,?,?,?,?)',alerts)
                    alerts.clear()
                if explanations:
                    writer.executemany("INSERT ops.AlertExplanation(alert_id,provider,model,prompt_version,prompt_hash,package_hash,state,explanation_json,latency_ms) VALUES(?,'template','deterministic','template-v1',?,?,'skipped_disabled',?,0)",explanations)
                    explanations.clear()
            for item in evaluate_month(aggregates,snapshot[0].year,snapshot[0].month,config,published=True):
                state=item['state']
                summary[state]+=1
                refs=item['references']
                reference_dates=[r['bucket_start_local'].date().isoformat() for r in refs]
                reference_values=[json_number(r['value']) for r in refs]
                definition={'demand_hourly':'accepted trips','amount_hourly':'accepted trips with nonnull total_amount>=0','duration_hourly':'accepted trips with duration_seconds>0'}[item['rule_id']]
                supports={'observed':item['observed_support'],'reference':item['reference_support'],'reference_bucket_supports':[r['support'] for r in refs],'definition':definition}
                thresholds=config['rules'][item['rule_id']]|{'score':config['score_threshold'],'high_score':config['high_score_threshold'],'high_relative':config['high_relative_threshold'],'minimum_references':config['reference_buckets_minimum'],'minimum_trips':config['eligible_trips_minimum'],'minimum_demand_reference_median':config['demand_reference_median_minimum']}
                observed=item.get('observed_value')
                # Not-evaluable still reports the observed population/value when defined.
                data=aggregates.get((item['bucket_start_local'].date(),item['bucket_start_local'].hour,item['pickup_zone_key']),{})
                if observed is None and item['rule_id']=='demand_hourly':
                    observed=data.get('trips',0)
                evidence={'analysis_mode':'retrospective','analysis_id':analysis_id,'config_hash':digest,'snapshot_id':snapshot_id,'rule_id':item['rule_id'],'pickup_zone_key':item['pickup_zone_key'],'bucket_start_local':item['bucket_start_local'].isoformat(),'bucket_end_local':item['bucket_end_local'].isoformat(),'metric':item['metric'],'unit':item['unit'],'direction':item.get('direction'),'severity':item['severity'],'observed_value':json_number(observed),'baseline_median':json_number(item.get('median')),'baseline_mad':json_number(item.get('mad')),'robust_score':item.get('score'),'absolute_deviation':json_number(item.get('absolute_deviation')),'relative_deviation':json_number(item.get('relative_deviation')),'thresholds':thresholds,'reference_bucket_dates':reference_dates,'reference_values':reference_values,'supports':supports,'decision_reason':item['reason']}
                evidence_json=json.dumps(evidence,sort_keys=True,separators=(',',':'),allow_nan=False)
                evaluations.append((analysis_id,item['rule_id'],item['bucket_start_local'],item['pickup_zone_key'],state,item['observed_support'],len(refs),number(observed),number(item.get('median')),number(item.get('median')),number(item.get('mad')),number(item.get('score')),number(item.get('absolute_deviation')),number(item.get('relative_deviation')),number(thresholds['absolute_threshold']),item.get('direction'),item['severity'],json.dumps(reference_dates),json.dumps(reference_values),json.dumps(supports),evidence_json,item['reason'],config['version'],item['metric'],item['unit'],item['reference_support'],json.dumps(thresholds)))
                if state=='anomalous':
                    alert_id=str(uuid.uuid4())
                    alerts.append((alert_id,analysis_id,item['rule_id'],item['bucket_start_local'],item['pickup_zone_key'],item['severity']))
                    template={'origin':'template','summary':f"Regla {item['rule_id']}: observado {json_number(observed)}, referencia {json_number(item.get('median'))}; severidad {item['severity']}. Requiere revisión. Análisis retrospectivo.",'attention_level':'N1'}
                    explanations.append((alert_id,hashlib.sha256(b'template-v1').hexdigest(),hashlib.sha256(evidence_json.encode()).hexdigest(),json.dumps(template,ensure_ascii=False)))
                    summary['alerts']+=1
                    summary['explanations']['skipped_disabled']+=1
                if len(evaluations)>=1000:
                    flush()
            flush()
            if job_context and not cursor.execute("SELECT 1 FROM ops.Job WHERE job_id=? AND lease_owner=? AND state='running' AND lease_expires_at_utc>SYSUTCDATETIME()",*job_context).fetchone():
                raise RuntimeError('lease_lost')
            summary['evaluated']=summary['normal']+summary['anomalous']
            summary['total_buckets']=summary['evaluated']+summary['not_evaluable']
            cursor.execute("UPDATE ops.AnalysisRun SET state='succeeded',finished_at_utc=SYSUTCDATETIME(),summary_json=?,unknown_zone_trips=? WHERE analysis_id=?",json.dumps(summary),unknown,analysis_id)
            connection.commit()
            return {'analysis_id':analysis_id,'reused':False,**summary}
        except Exception:
            connection.rollback()
            if 'analysis_id' in locals():
                cursor.execute("UPDATE ops.AnalysisRun SET state='failed',finished_at_utc=SYSUTCDATETIME() WHERE analysis_id=? AND state<>'succeeded'",analysis_id)
                connection.commit()
            raise
        finally:
            cursor.execute("EXEC sys.sp_releaseapplock @Resource=?,@LockOwner='Session'",lock)
            connection.commit()
