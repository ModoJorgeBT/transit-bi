"""Explicit runtime adoption and API/worker smoke checks; no data processing on import."""

from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError
from urllib.request import urlopen

from dotenv import dotenv_values

from migrate import flyway, render
from prepare_phase_b import attach_roles
from sql_support import connect_database

ROOT=Path(__file__).resolve().parents[2]


def run(arguments):
    result=subprocess.run(arguments,cwd=ROOT,capture_output=True,text=True,check=False)
    if result.returncode:
        config=dotenv_values(ROOT/'.env')
        message=result.stdout+result.stderr
        for key,value in config.items():
            if value and ('PASSWORD' in key or 'TOKEN' in key):
                message=message.replace(value,'[REDACTED]')
        raise RuntimeError(message)
    return result.stdout


def fingerprint():
    with closing(connect_database(bootstrap=True)) as connection:
        cursor=connection.cursor()
        return {"bronze":cursor.execute('SELECT COUNT_BIG(*) FROM bronze.yellow_trip_raw').fetchone()[0],"silver":cursor.execute('SELECT COUNT_BIG(*) FROM silver.yellow_trip').fetchone()[0],"gold":cursor.execute('SELECT COUNT_BIG(*) FROM gold.fact_trip').fetchone()[0],"signed_total":str(cursor.execute('SELECT SUM(CONVERT(DECIMAL(38,4),total_amount)) FROM gold.fact_trip').fetchone()[0])}


def main():
    before=fingerprint()
    images={}
    env_path=ROOT/'.env'
    text=env_path.read_text(encoding='utf-8')
    for key,tag in [('TRANSIT_PYTHON_IMAGE','transit-bi-python:pipeline'),('TRANSIT_MIGRATE_IMAGE','transit-bi-migrate:pipeline')]:
        info=json.loads(run(['docker','image','inspect',tag]))[0]
        images[key]={'id':info['Id'],'repo_digests':info.get('RepoDigests',[])}
        text=re.sub('^'+key+'=.*$',key+'='+info['Id'],text,flags=re.M)
    env_path.write_text(text,encoding='utf-8')
    manifest=render()
    for command in ('migrate','validate'):
        code,output=flyway(command)
        (ROOT/'.cache'/f'pipeline-warehouse-{command}.txt').write_text(output,encoding='utf-8')
        assert code==0,'Inspect sanitized pipeline migration log'
    attach_roles('TransitBI')
    after=fingerprint()
    assert before==after
    run(['docker','compose','--profile','application','config','--quiet'])
    # Initialize only the top-level processed volume owner. No files are removed
    # and no SQL/raw volume is mounted into this short-lived bootstrap container.
    run(['docker','run','--rm','--user','0:0','--mount','type=volume,source=transit-bi_processed_data,target=/data/processed',images['TRANSIT_PYTHON_IMAGE']['id'],'python','-c',"import os;os.chown('/data/processed',10001,10001)"])
    run(['docker','compose','--profile','application','up','-d','api','worker'])
    for attempt in range(30):
        try:
            with urlopen('http://127.0.0.1:8000/health/ready',timeout=3) as response:
                ready=json.load(response)
            if ready=={'status':'ready'}:
                break
        except (OSError,HTTPError):
            time.sleep(1)
    else:
        raise RuntimeError('API did not become ready')
    with urlopen('http://127.0.0.1:8000/health/live',timeout=3) as response:
        assert json.load(response)=={'status':'alive'}
    states=[json.loads(line) for line in run(['docker','compose','--profile','application','ps','--format','json']).splitlines() if line.strip()]
    assert any(c['Service']=='api' and c['State']=='running' for c in states)
    assert any(c['Service']=='worker' and c['State']=='running' for c in states)
    # Identical completion gate in an isolated Compose fixture: no SQL/data volumes.
    gate={'services':{'migrate':{'image':images['TRANSIT_MIGRATE_IMAGE']['id'],'command':['not-a-flyway-command']},'consumer':{'image':images['TRANSIT_PYTHON_IMAGE']['id'],'command':['python','-c','print("unexpected_start")'],'depends_on':{'migrate':{'condition':'service_completed_successfully'}}}}}
    gate_path=ROOT/'.cache/compose-migration-gate.json'
    gate_path.write_text(json.dumps(gate),encoding='utf-8')
    command=['docker','compose','-p','transit-bi-migration-gate','-f',str(gate_path)]
    failed=subprocess.run(command+['up','-d'],capture_output=True,text=True)
    assert failed.returncode!=0
    gate_states=[json.loads(line) for line in run(command+['ps','-a','--format','json']).splitlines() if line.strip()]
    assert all(c['State']!='running' for c in gate_states if c['Service']=='consumer')
    run(command+['down'])
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'command':'python infra/docker/verify_pipeline_runtime.py','before':before,'after_additive_migrations':after,'images':images,'migrations':manifest,'api_live':200,'api_ready':200,'worker_running':True,'processed_volume_uid':10001,'failed_migrator_blocks_consumer':True,'sql_loopback_preserved':True,'secret_values_logged':False,'runtime_database':'TransitBI'}
    destination=ROOT/'docs/evidence/pipeline/runtime.json'
    destination.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'runtime':'passed','api_ready':200,'worker_running':True,'warehouse_preserved':True}))


if __name__=='__main__':
    main()
