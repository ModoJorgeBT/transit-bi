"""T-087: one explicitly user-authorized real question; fixed idempotency key prevents a second call."""

from contextlib import closing
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import time
from urllib.request import Request, urlopen

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from api.settings import load_settings  # noqa: E402

KEY = 'T087-authorized-one-live-question-2026-12-08'


def main():
    config = dotenv_values(ROOT / '.env')
    def request(path, body=None):
        headers = {'Authorization': 'Bearer ' + config['API_READER_TOKEN']}
        if body is not None:
            headers |= {'Content-Type': 'application/json', 'Idempotency-Key': KEY}
        with urlopen(Request('http://127.0.0.1:8000/api/v1' + path,
                             data=json.dumps(body).encode() if body is not None else None, headers=headers), timeout=30) as response:
            return json.load(response)
    publication = request('/publications?period=2024-01')
    body = {'snapshot_id': publication['snapshot_id'], 'date_from': '2024-01-01', 'date_to': '2024-02-01',
            'question': '¿Cuántos viajes aceptados hubo en el mes seleccionado?'}
    queued = request('/bi/questions', body)
    recovered_before_provider = False
    if '--resume-before-provider' in sys.argv:
        # Only the same authorized job, failed before any provider reservation, may be resumed.
        with closing(load_settings(ROOT / '.env', identity='WORKER').connect()) as connection:
            cursor = connection.cursor()
            cursor.execute('''UPDATE j SET state='queued',attempts=0,error_code=NULL,finished_at_utc=NULL,
                available_at_utc=SYSUTCDATETIME() FROM ops.Job j JOIN ops.ChatQuestion q ON q.job_id=j.job_id
                WHERE j.job_id=? AND j.state='failed' AND j.error_code='processing_failed'
                AND q.attempt_started_at_utc IS NULL AND q.result_json IS NULL''', queued['job_id'])
            recovered_before_provider = cursor.rowcount == 1
            connection.commit()
    answer = None
    for _ in range(90):
        state = request('/bi/questions/' + queued['job_id'])
        if state['result'] is not None or state['status'] == 'failed':
            answer = state
            break
        time.sleep(1)
    if answer is None:
        raise RuntimeError('Question remains pending; reuse the fixed key, do not create another request')
    replay = request('/bi/questions', body)
    with closing(load_settings(ROOT / '.env', identity='API').connect()) as connection:
        row = connection.cursor().execute('SELECT model,prompt_version,input_tokens,output_tokens,attempt_started_at_utc FROM ops.ChatQuestion WHERE job_id=?', queued['job_id']).fetchone()
    result = answer.get('result') or {}
    checks = {'job_completed': answer['status'] == 'succeeded',
              'real_azure_origin': result.get('origin') == 'azure_evidence_selection',
              'correct_grounded_fact': any(item['id'] == 'metric.accepted_trips' and '2,963,720' in item['text'] for item in result.get('evidence', [])),
              'replay_same_job': replay['job_id'] == queued['job_id'] and replay['reused'],
              'tokens_recorded': row[2] is not None and row[3] is not None}
    report = {'result': 'passed' if all(checks.values()) else 'failed',
              'verified_at_utc': datetime.now(timezone.utc).isoformat(),
              'command': 'python infra/bi/verify_chat_live.py',
              'authorization': 'User explicitly authorized one real question on 2026-12-08',
              'job_id': queued['job_id'], 'checks': checks, 'answer': result,
              'model': row[0], 'prompt_version': row[1], 'input_tokens': row[2], 'output_tokens': row[3],
              'provider_reserved': row[4] is not None, 'automatic_provider_retries': 0,
              'recovered_before_provider': recovered_before_provider,
              'scope': 'One real question; not a statistical evaluation of semantic selection quality'}
    (ROOT / 'docs/evidence/T-087/live.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'result': report['result'], 'checks': checks, 'input_tokens': row[2], 'output_tokens': row[3]}))
    assert all(checks.values()), 'Inspect T-087/live.json; no additional provider request authorized'


if __name__ == '__main__':
    main()
