"""T-070..073: reproducible native TMSL model, M queries and contractual DAX."""

import json
from pathlib import Path
import re
import uuid

ROOT=Path(__file__).resolve().parents[1]


def measures():
    source=(ROOT/'spec.md').read_text(encoding='utf-8-sig')
    section=source[source.index('### 8.2'):source.index('## 9.')]
    result=[]
    for block in re.findall(r'```dax\n(.*?)```',section,re.S):
        for part in re.split(r'\n\s*\n',block.strip()):
            name,expression=part.split('=',1)
            result.append({'name':name.strip(),'expression':expression.strip()})
    return result


def main():
    output=ROOT/'powerbi/model'
    output.mkdir(exist_ok=True)
    definitions={
    'FactTrip':('vw_fact_trip',{'file_id':'int64','source_row':'int64','pickup_date_key':'int64','pickup_time_key':'int64','pickup_zone_key':'int64','dropoff_zone_key':'int64','payment_key':'int64','vendor_key':'int64','rate_key':'int64','total_amount':'double','distance_miles':'double','duration_minutes':'double','tip_amount':'double','fare_amount':'double','is_amount_eligible':'boolean','is_distance_eligible':'boolean','is_duration_eligible':'boolean','is_amount_distance_eligible':'boolean','is_tip_eligible':'boolean'}),
    'FactQualityRow':('vw_fact_quality',{'pickup_date_key':'int64','pickup_time_key':'int64','pickup_zone_key':'int64','dropoff_zone_key':'int64','is_accepted':'boolean','has_quality_issue':'boolean'}),
    'FactAlert':('vw_fact_alert',{'alert_id':'string','pickup_date_key':'int64','pickup_time_key':'int64','pickup_zone_key':'int64','severity':'string','rule_id':'string','observed_value':'double','baseline_median':'double','explanation_state':'string','explanation_origin':'string','explanation_text':'string'}),
    'DimDate':('vw_dim_date',{'date_key':'int64','calendar_date':'dateTime','calendar_year':'int64','calendar_month':'int64','iso_weekday':'int64'}),
    'DimHour':('vw_dim_hour',{'time_key':'int64','hour_label':'string','day_part':'string'}),
    'DimPickupZone':('vw_dim_zone',{'zone_key':'int64','zone_name':'string','borough':'string'}),
    'DimDropoffZone':('vw_dim_zone',{'zone_key':'int64','zone_name':'string','borough':'string'}),
    'DimPayment':('vw_dim_payment',{'payment_key':'int64','payment_name':'string'}),
    'DimVendor':('vw_dim_vendor',{'vendor_key':'int64','vendor_name':'string'}),
    'DimRate':('vw_dim_rate',{'rate_key':'int64','rate_name':'string'})}
    tables=[]
    queries=ROOT/'powerbi/queries'
    queries.mkdir(exist_ok=True)
    for name,(view,columns) in definitions.items():
        sql='SELECT '+','.join(columns)+' FROM gold.'+view
        args='null'
        if name.startswith('Fact'):
            sql+=' WHERE '+('analysis_id=@AnalysisId' if name=='FactAlert' else 'snapshot_id=@SnapshotId')
            args='[AnalysisId=AnalysisId]' if name=='FactAlert' else '[SnapshotId=SnapshotId]'
        m='let\n Source=Sql.Database(SqlServer,Database),\n Data=Value.NativeQuery(Source,"'+sql+'",'+args+',[EnableFolding=true])\nin Data'
        (queries/(name+'.m')).write_text(m+'\n',encoding='utf-8')
        table={'name':name,'columns':[{'name':col,'dataType':kind,'sourceColumn':col,'summarizeBy':'none'} for col,kind in columns.items()],
               'partitions':[{'name':name,'mode':'import','source':{'type':'m','expression':m}}]}
        if name=='FactTrip':
            table['measures']=[item|{'formatString':'0.00%;-0.00%;0.00%' if 'Tasa' in item['name'] or 'Participación' in item['name'] else '#,0' if item['name'].startswith(('Viajes','Filas','Alertas')) else '#,0.00'} for item in measures() if not item['name'].startswith('Alertas')]
        if name=='FactAlert':
            table['measures']=[item|{'formatString':'#,0'} for item in measures() if item['name'].startswith('Alertas')]
        tables.append(table)
    links=[]
    for fact in ('FactTrip','FactQualityRow','FactAlert'):
        for dimension,from_col,to_col in [('DimDate','pickup_date_key','date_key'),('DimHour','pickup_time_key','time_key'),('DimPickupZone','pickup_zone_key','zone_key')]:
            links.append((fact,from_col,dimension,to_col))
        if fact!='FactAlert':
            links.append((fact,'dropoff_zone_key','DimDropoffZone','zone_key'))
    links += [('FactTrip',col,dim,col) for dim,col in [('DimPayment','payment_key'),('DimVendor','vendor_key'),('DimRate','rate_key')]]
    relationships=[{'name':str(uuid.uuid5(uuid.NAMESPACE_URL,'transit-bi:'+repr(link))),'fromTable':link[0],'fromColumn':link[1],'toTable':link[2],'toColumn':link[3],'crossFilteringBehavior':'oneDirection','isActive':True,'fromCardinality':'many','toCardinality':'one'} for link in links]
    parameters={'SqlServer':'tcp:127.0.0.1,14330','Database':'TransitBI','SnapshotId':'d0c49243-cb28-4253-867d-8f69161c1bdb','AnalysisId':'aa515bd9-82f0-4cba-9994-f557a81508e4'}
    expressions=[{'name':key,'kind':'m','expression':'"'+value+'" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'} for key,value in parameters.items()]
    model={'name':'TransitBI','compatibilityLevel':1600,'model':{'culture':'es-ES','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':tables,'relationships':relationships,'expressions':expressions}}
    (output/'model.bim').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (output/'definition.pbism').write_text(json.dumps({'version':'1.0','settings':{}})+'\n',encoding='utf-8')
    (output/'measures.json').write_text(json.dumps(measures(),ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    groups={'core':[],'ratios':[],'alerts':[]}
    for item in measures():
        group='alerts' if item['name'].startswith('Alertas') else 'ratios' if item['name'].startswith(('Participación','Propinas','Tasa propina','Importe por milla')) else 'core'
        groups[group].append(item['name']+' = '+item['expression'])
    for group,items in groups.items():
        (ROOT/'powerbi/measures'/(group+'.dax')).write_text('\n\n'.join(items)+'\n',encoding='utf-8')
    print(json.dumps({'tables':len(tables),'relationships':len(relationships),'measures':len(measures())}))


if __name__=='__main__':
    main()
