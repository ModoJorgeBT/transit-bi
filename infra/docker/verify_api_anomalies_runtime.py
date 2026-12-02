"""T-048..061: adopt additive V015 and prove real local HTTP/worker readiness."""

from contextlib import closing
from datetime import datetime,timezone
import json
from pathlib import Path
import re
import subprocess
import time
from urllib.error import HTTPError
from urllib.request import Request,urlopen

from dotenv import dotenv_values

from migrate import render,flyway
from prepare_phase_b import attach_roles
from verify_pipeline_runtime import fingerprint,run

ROOT=Path(__file__).resolve().parents[2]


def main():
    before=fingerprint()
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    render()
    run(['docker','build','-f','infra/docker/Dockerfile','--build-arg','TRANSIT_CODE_COMMIT='+commit,'-t','transit-bi-python:api-anomalies','.'])
    run(['docker','build','-f','infra/docker/Flyway.Dockerfile','-t','transit-bi-migrate:api-anomalies','.cache/flyway'])
    path=ROOT/'.env'
    text=path.read_text(encoding='utf-8')
    images={}
    for key,tag in [('TRANSIT_PYTHON_IMAGE','transit-bi-python:api-anomalies'),('TRANSIT_MIGRATE_IMAGE','transit-bi-migrate:api-anomalies')]:
        images[key]=json.loads(run(['docker','image','inspect',tag]))[0]['Id']
        text=re.sub('^'+key+'=.*$',key+'='+images[key],text,flags=re.M)
    path.write_text(text,encoding='utf-8')
    for action in ('migrate','validate'):
        code,output=flyway(action)
        (ROOT/'.cache'/('api-anomalies-'+action+'.txt')).write_text(output,encoding='utf-8')
        assert code==0,'Inspect sanitized migration output'
    attach_roles('TransitBI')
    run(['docker','compose','--profile','application','config','--quiet'])
    run(['docker','compose','--profile','application','up','-d','api','worker'])
    for attempt in range(45):
        try:
            with urlopen('http://127.0.0.1:8000/health/ready',timeout=3) as response:
                if json.load(response)=={'status':'ready'}:
                    break
        except (OSError,HTTPError):
            time.sleep(1)
    else:
        raise RuntimeError('API not ready')
    secrets=dotenv_values(path)
    def get(endpoint,token=None):
        headers={'Authorization':'Bearer '+token} if token else {}
        try:
            with urlopen(Request('http://127.0.0.1:8000'+endpoint,headers=headers),timeout=15) as response:
                return response.status,json.load(response)
        except HTTPError as error:
            return error.code,json.load(error)
    assert get('/api/v1/publications')[0]==401
    status,publication=get('/api/v1/publications',secrets['API_READER_TOKEN'])
    assert status==200
    status,metrics=get('/api/v1/metrics?snapshot_id='+publication['snapshot_id'],secrets['API_READER_TOKEN'])
    assert status==200 and metrics['metrics']['accepted_trips']==2963720
    states=[json.loads(line) for line in run(['docker','compose','--profile','application','ps','--format','json']).splitlines() if line.strip()]
    assert all(any(c['Service']==service and c['State']=='running' for c in states) for service in ('api','worker'))
    from sql_support import connect_database
    with closing(connect_database(bootstrap=True)) as connection:
        version=connection.cursor().execute("SELECT COUNT(*) FROM flyway_history.flyway_schema_history WHERE type='SQL' AND success=1").fetchone()[0]
    after=fingerprint()
    assert before==after and version==15
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'code_commit':commit,'command':'python infra/docker/verify_api_anomalies_runtime.py','migrations':version,'images':images,'before':before,'after':after,'api_ready':200,'unauthenticated':401,'authenticated_publication':200,'authenticated_metrics':200,'snapshot_id':publication['snapshot_id'],'accepted_trips':metrics['metrics']['accepted_trips'],'worker_running':True,'secrets_logged':False}
    (ROOT/'docs/evidence/api-anomalies/runtime.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'runtime':'passed','migrations':version,'warehouse_preserved':before==after,'api_ready':200}))


if __name__=='__main__':
    main()
