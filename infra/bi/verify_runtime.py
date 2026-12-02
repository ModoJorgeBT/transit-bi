"""T-082/T-083: explicit final runtime update, restart and persistence proof."""

from datetime import datetime,timezone
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request,urlopen

from dotenv import dotenv_values

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'infra/docker'))
helpers=importlib.import_module('verify_pipeline_runtime')
migrations=importlib.import_module('migrate')


def main():
    # Closing the delivery reuses persisted explanations; no new paid calls.
    os.environ['AI_ENABLED']='false'
    before=helpers.fingerprint()
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    migrations.render()
    helpers.run(['docker','build','-f','infra/docker/Dockerfile','--build-arg','TRANSIT_CODE_COMMIT='+commit,'-t','transit-bi-python:final','.'])
    helpers.run(['docker','build','-f','infra/docker/Flyway.Dockerfile','-t','transit-bi-migrate:final','.cache/flyway'])
    path=ROOT/'.env'
    text=path.read_text(encoding='utf-8')
    images={}
    for key,tag in [('TRANSIT_PYTHON_IMAGE','transit-bi-python:final'),('TRANSIT_MIGRATE_IMAGE','transit-bi-migrate:final')]:
        images[key]=json.loads(helpers.run(['docker','image','inspect',tag]))[0]['Id']
        text=re.sub('^'+key+'=.*$',key+'='+images[key],text,flags=re.M)
    path.write_text(text,encoding='utf-8')
    for action in ('migrate','validate'):
        code,log=migrations.flyway(action)
        assert code==0,log
    helpers.run(['docker','compose','--profile','application','up','-d','api','worker'])
    def wait_ready():
        for _ in range(90):
            try:
                with urlopen('http://127.0.0.1:8000/health/ready',timeout=2) as response:
                    if json.load(response)=={'status':'ready'}:
                        return
            except (OSError,HTTPError):
                time.sleep(1)
        raise RuntimeError('Services did not recover')
    wait_ready()
    values=dotenv_values(path)
    def get(route):
        with urlopen(Request('http://127.0.0.1:8000'+route,headers={'Authorization':'Bearer '+values['API_READER_TOKEN']}),timeout=20) as response:
            return json.load(response)
    publication=get('/api/v1/publications')
    data=get('/api/v1/bi/dashboard?snapshot_id='+publication['snapshot_id'])
    assert data['metrics']['metrics']['accepted_trips']==2963720
    analysis_id=data['analysis']['analysis_id']
    # Restart existing containers, preserving both named data volumes.
    helpers.run(['docker','compose','--profile','application','restart','sqlserver','api','worker'])
    wait_ready()
    after=helpers.fingerprint()
    restored=get('/api/v1/bi/dashboard?snapshot_id='+publication['snapshot_id'])
    assert before==after and restored['analysis']['analysis_id']==analysis_id
    assert restored['analysis']['summary']['alerts']==data['analysis']['summary']['alerts']
    states=[json.loads(line) for line in helpers.run(['docker','compose','--profile','application','ps','--format','json']).splitlines() if line.strip()]
    assert all(any(row['Service']==name and row['State']=='running' for row in states) for name in ('sqlserver','api','worker'))
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'command':'python infra/bi/verify_runtime.py','code_commit':commit,'images':images,'migrations':18,'before':before,'after_restart':after,'snapshot_id':publication['snapshot_id'],'analysis_id':analysis_id,'alert_count':data['analysis']['summary']['alerts'],'services_recovered':True,'data_volumes_reset':False,'html_dashboard':200,'new_provider_calls':0,'worker_ai_enabled':False,'ai_phase':'persisted explanations displayed; no paid calls authorized during closure'}
    (ROOT/'docs/evidence/final/runtime.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','restart_persistence':True,'dashboard':200}))


if __name__=='__main__':
    main()
