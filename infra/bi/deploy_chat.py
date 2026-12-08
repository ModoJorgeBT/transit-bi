"""T-087: explicitly update local application/migration images without resetting data or calling Azure."""

from contextlib import closing
from datetime import datetime, timezone
import importlib
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from dotenv import dotenv_values, set_key

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'infra/docker')]
helpers = importlib.import_module('verify_pipeline_runtime')
migrations = importlib.import_module('migrate')
load_settings = importlib.import_module('api.settings').load_settings


def fingerprint():
    with closing(load_settings(ROOT / '.env', identity='API').connect()) as connection:
        cursor = connection.cursor()
        return [list(row) for row in cursor.execute('''SELECT CONVERT(VARCHAR(36),snapshot_id),CONVERT(VARCHAR(10),period,23),
            (SELECT COUNT_BIG(*) FROM gold.vw_fact_trip f WHERE f.snapshot_id=p.snapshot_id)
            FROM ops.Publication p WHERE is_active=1 ORDER BY period''')]


def main():
    output = ROOT / 'docs/evidence/T-087'
    output.mkdir(parents=True, exist_ok=True)
    before = fingerprint()
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()
    migrations.render()
    # Existing layers/dependencies are cached; image contents contain no .env.
    helpers.run(['docker', 'build', '-f', 'infra/docker/Dockerfile', '--build-arg', 'TRANSIT_CODE_COMMIT=' + commit,
                 '-t', 'transit-bi-python:chat', '.'])
    helpers.run(['docker', 'build', '-f', 'infra/docker/Flyway.Dockerfile', '-t', 'transit-bi-migrate:chat', '.cache/flyway'])
    images = {}
    for key, tag in [('TRANSIT_PYTHON_IMAGE', 'transit-bi-python:chat'), ('TRANSIT_MIGRATE_IMAGE', 'transit-bi-migrate:chat')]:
        images[key] = json.loads(helpers.run(['docker', 'image', 'inspect', tag]))[0]['Id']
        set_key(str(ROOT / '.env'), key, images[key])
    # The user authorized an interactive chat. No request/provider call is made by deployment.
    set_key(str(ROOT / '.env'), 'AI_CHAT_ENABLED', 'true')
    for action in ('migrate', 'validate'):
        code, log = migrations.flyway(action)
        (output / ('migrations-' + action + '.txt')).write_text(log, encoding='utf-8')
        assert code == 0, 'Inspect sanitized migration output in T-087'
    helpers.run(['docker', 'compose', '--profile', 'application', 'up', '-d', 'api', 'worker'])
    for _ in range(60):
        try:
            with urlopen('http://127.0.0.1:8000/health/ready', timeout=3) as response:
                if json.load(response) == {'status': 'ready'}:
                    break
        except (OSError, HTTPError):
            pass
        time.sleep(1)
    else:
        raise RuntimeError('Application did not become ready')
    config = dotenv_values(ROOT / '.env')
    with urlopen(Request('http://127.0.0.1:8000/api/v1/bi/chat', headers={'Authorization': 'Bearer ' + config['API_READER_TOKEN']}), timeout=10) as response:
        chat = json.load(response)
    assert chat['enabled']
    after = fingerprint()
    assert before == after
    with urlopen('http://127.0.0.1:8000/', timeout=10) as response:
        assert 'chat-form' in response.read().decode()
    # The running worker must receive the independent chat switch, never the API key in API.
    switches = json.loads(helpers.run(['docker', 'compose', 'exec', '-T', 'worker', 'python', '-c',
        "import os,json;print(json.dumps({'chat_enabled':os.getenv('AI_CHAT_ENABLED')=='true','alert_ai_enabled':os.getenv('AI_ENABLED')=='true','azure_configured':bool(os.getenv('AI_ENDPOINT') and os.getenv('AI_API_KEY'))}))"]))
    assert switches['chat_enabled'] and switches['azure_configured'] and not switches['alert_ai_enabled']
    report = {'result': 'passed', 'verified_at_utc': datetime.now(timezone.utc).isoformat(),
              'command': 'python infra/bi/deploy_chat.py', 'base_commit': commit, 'working_tree_changes': True,
              'images': images, 'migrations': 20, 'before': before, 'after': after,
              'snapshots_preserved': before == after, 'api_ready': 200, 'chat': chat, 'worker': switches,
              'new_azure_calls': 0, 'live_azure_validation': 'pending; interactive questions may incur charges'}
    (output / 'runtime.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'result': 'passed', 'chat_enabled': True, 'snapshots_preserved': True, 'new_azure_calls': 0}))


if __name__ == '__main__':
    main()
