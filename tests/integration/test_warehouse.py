"""T-077/T-078: integrated fresh SQL Server suites and constraint validation."""

from contextlib import closing
import importlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'infra/docker')]


def main():
    reports=['docs/evidence/pipeline/integration.json','docs/evidence/api-anomalies/api-data.json','docs/evidence/api-anomalies/metric-oracle.json','docs/evidence/api-anomalies/analyses.json']
    originals={path:subprocess.check_output(['git','show','HEAD:'+path],cwd=ROOT) for path in reports}
    commands=['tests/integration/validate_pipeline.py','tests/integration/api/test_data_contracts.py','tests/integration/api/test_metric_oracle.py','tests/integration/api/test_analyses.py']
    for script in commands:
        result=subprocess.run([sys.executable,script],cwd=ROOT,capture_output=True,text=True,encoding='utf-8',errors='replace')
        logs=ROOT/'.cache/ci-results'
        logs.mkdir(parents=True,exist_ok=True)
        (logs/(Path(script).stem+'-final.log')).write_text(result.stdout+result.stderr,encoding='utf-8')
        assert result.returncode==0,'Integration failed: '+script+'; inspect local sanitized log'
    database=json.loads((ROOT/'.cache/api-database.json').read_text())['database']
    load=importlib.import_module('api.settings').load_settings
    with closing(load(ROOT/'.env',identity='MIGRATOR',database=database).connect()) as connection:
        cursor=connection.cursor()
        assert cursor.execute('SELECT COUNT(*) FROM sys.foreign_keys WHERE is_disabled=1 OR is_not_trusted=1').fetchone()[0]==0
        assert cursor.execute("SELECT COUNT(*) FROM flyway_history.flyway_schema_history WHERE type='SQL' AND success=1").fetchone()[0]==19
        cursor.execute('DBCC CHECKCONSTRAINTS WITH ALL_CONSTRAINTS,NO_INFOMSGS')
        if cursor.description:
            assert not cursor.fetchall()
    pipeline=json.loads((ROOT/'docs/evidence/pipeline/integration.json').read_text())
    out=ROOT/'docs/evidence/final'
    out.mkdir(exist_ok=True)
    suites=out/'suites'
    suites.mkdir(exist_ok=True)
    for path in reports:
        (suites/(Path(path).parent.name+'-'+Path(path).name)).write_bytes((ROOT/path).read_bytes())
        (ROOT/path).write_bytes(originals[path])
    report={'result':'passed','command':'python tests/integration/test_warehouse.py','database':database,'real_sql_server':True,'fresh_databases':True,'migrations':19,'fk_disabled_or_untrusted':0,'constraints':'passed','executed_suites':commands,'pipeline_checks':pipeline['check_count'],'recovery_concurrency_gate_checks':[item for item in pipeline['checks'] if any(word in item['name'] for word in ('lease','heartbeat','recover','attempt','claim','concurrent','rollback','gate','retry','repeated'))],'ai_phase':'explanation endpoint tested with simulated provider; no paid calls'}
    (out/'warehouse.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','suites':len(commands),'pipeline_checks':pipeline['check_count']}))


if __name__=='__main__':
    main()
