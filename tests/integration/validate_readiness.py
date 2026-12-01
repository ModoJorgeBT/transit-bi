"""T-025: real SQL readiness transitions without stopping the user's SQL server."""

from datetime import datetime,timezone
import importlib
import json
from pathlib import Path
import sys
import uuid

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT),str(ROOT/'src'),str(ROOT/'infra/docker')]
provision=importlib.import_module('prepare_phase_b')
migrations=importlib.import_module('migrate')
load_settings=importlib.import_module('api.settings').load_settings
create_app=importlib.import_module('api.app').create_app
request=importlib.import_module('tests.unit.test_health').request


def main():
    database='TransitBI_readiness_'+uuid.uuid4().hex[:8]
    provision.provision(database)
    location=ROOT/'.cache/readiness-migrations'
    migrations.render(output=location)
    (location/'V014__duplicate_groups.sql').unlink()
    code,output=migrations.flyway('migrate',database,location=location)
    assert code==0,output
    provision.attach_roles(database)
    settings=load_settings(ROOT/'.env',identity='API',database=database)
    app=create_app(lambda:settings)
    assert request(app,'/health/live')[0]==200
    assert request(app,'/health/ready')[0]==503
    code,output=migrations.flyway('migrate',database)
    assert code==0,output
    assert request(app,'/health/ready')[0]==200
    absent=settings.model_copy(update={'database':'TransitBI_readiness_missing'})
    assert request(create_app(lambda:absent),'/health/ready')[0]==503
    report={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'database':database,'command':'python tests/integration/validate_readiness.py','live_without_provider':200,'pending_migration':503,'migrated_recovery':200,'missing_database':503,'real_sql_server':True,'production_sql_stopped':False}
    (ROOT/'docs/evidence/pipeline/readiness.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report))


if __name__=='__main__':
    main()
