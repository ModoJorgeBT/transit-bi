"""T-087: fresh real SQL Server, synthetic trips/provider; zero paid requests."""

from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import datetime, timedelta
import importlib
import json
from pathlib import Path
import sys
from unittest.mock import patch
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / 'src'), str(ROOT / 'infra/docker')]
base = importlib.import_module('tests.integration.api.test_data_contracts')
chat = importlib.import_module('ai_agent.chat')
jobs = importlib.import_module('monitoring.jobs')
providers = importlib.import_module('ai_agent.providers')


class SyntheticSelector:
    def __init__(self, invalid=False):
        self.calls = 0
        self.invalid = invalid

    def complete(self, prompt, package, schema, config):
        self.calls += 1
        assert schema == chat.SCHEMA
        assert package['scope']['period'] == '2024-02'
        assert package['facts']['metric.accepted_trips'] == 'Viajes aceptados: 20.'
        return providers.Result(json.dumps({'answerable': True, 'evidence_ids': ['fabricated' if self.invalid else 'metric.accepted_trips']}), 100, 20)


def main():
    database = 'TransitBI_chat_' + uuid4().hex[:8]
    base.migrations.render()
    base.provision.provision(database)
    code, log = base.migrations.flyway('migrate', database)
    assert code == 0, log
    base.provision.attach_roles(database)
    cache = ROOT / '.cache' / database
    cache.mkdir(exist_ok=True)
    (cache / 'taxi_zone_lookup.csv').write_text('LocationID,Borough,Zone,service_zone\n1,Test,Test,Test\n264,Unknown,N/A,N/A\n', encoding='utf-8')

    def configured(identity):
        return base.settings_module.load_settings(ROOT / '.env', identity=identity, database=database).model_copy(
            update={'raw_dir': cache, 'processed_dir': cache / 'processed', 'catalog_dir': ROOT / 'infra/docker/config/catalogs', 'chat_enabled': True})

    api, worker = configured('API'), configured('WORKER')
    app = base.create_app(lambda: api)
    reader, operator = api.reader_token.get_secret_value(), api.operator_token.get_secret_value()
    checks = []

    def check(name, value):
        checks.append({'name': name, 'passed': bool(value)})
        assert value, name

    snapshots = {}
    for period, start, count in [('2024-01', datetime(2024, 1, 15), 7), ('2024-02', datetime(2024, 2, 29), 20)]:
        rows = [base.builders.yellow_trip(PULocationID=1, DOLocationID=1, tpep_pickup_datetime=start + timedelta(minutes=i), tpep_dropoff_datetime=start + timedelta(minutes=i+10)) for i in range(count)]
        filename = 'yellow_tripdata_' + period + '.parquet'
        base.pq.write_table(base.pa.Table.from_pylist(rows), cache / filename)
        queued = base.request(app, '/api/v1/ingestions', method='POST', token=operator, key=period,
                              body={'service': 'yellow', 'period': period, 'source_mode': 'local', 'local_filename': filename})
        check('ingestion_queued_' + period, queued[0] == 202)
        check('ingestion_worker_' + period, base.worker.run_once(worker))
        publication = base.request(app, '/api/v1/publications', token=reader, query='period=' + period)
        check('published_' + period, publication[0] == 200)
        snapshots[period] = publication[1]['snapshot_id']

    body = {'snapshot_id': snapshots['2024-02'], 'date_from': '2024-02-01', 'date_to': '2024-03-01', 'question': '¿Cuántos viajes hubo?'}
    def enqueue(key, changes=None):
        return base.request(app, '/api/v1/bi/questions', method='POST', token=reader, key=key, body=body | (changes or {}))

    queued = enqueue('question-1')
    check('reader_enqueues_without_provider', queued[0] == 202)
    job_id = queued[1]['job_id']
    pending = base.request(app, '/api/v1/bi/questions/' + job_id, token=reader)
    check('pending_result_null', pending[0] == 200 and pending[1]['result'] is None)
    repeat = enqueue('question-1')
    check('idempotency_same_job', repeat[0] == 202 and repeat[1]['reused'] and repeat[1]['job_id'] == job_id)
    check('idempotency_conflict', enqueue('question-1', {'question': 'Otra pregunta'})[0] == 409)
    check('invalid_scope_rejected', enqueue('invalid-scope', {'date_from': '2024-01-01'})[0] == 422)
    check('unknown_zone_rejected', enqueue('invalid-zone', {'pickup_location_id': 999999})[0] == 422)
    selector = SyntheticSelector()
    config = {'model': 'synthetic-test-only', 'max_context_characters': 6000, 'max_output_tokens': 800}
    with patch('ai_agent.chat.provider_from_environment', return_value=(selector, config)):
        check('real_worker_dispatch', base.worker.run_once(worker))
    answer = base.request(app, '/api/v1/bi/questions/' + job_id, token=reader)[1]
    check('answer_persisted_and_grounded', answer['status'] == 'succeeded' and answer['result']['answer'] == 'Viajes aceptados: 20.')
    check('monthly_isolation', answer['result']['scope']['snapshot_id'] == snapshots['2024-02'] and answer['result']['scope']['date_to'] == '2024-03-01')
    check('one_provider_call', selector.calls == 1)
    replay = enqueue('question-1')
    check('completed_replay_no_spend', replay[1]['job_id'] == job_id and replay[1]['reused'] and selector.calls == 1)

    bad_job = enqueue('bad-provider')[1]['job_id']
    invalid = SyntheticSelector(invalid=True)
    with patch('ai_agent.chat.provider_from_environment', return_value=(invalid, config)):
        base.worker.run_once(worker)
    invalid_answer = base.request(app, '/api/v1/bi/questions/' + bad_job, token=reader)[1]['result']
    check('unknown_evidence_rejected', invalid_answer['origin'] == 'unavailable' and invalid_answer['error_code'] == 'invalid_chat_output' and invalid.calls == 1)

    recovered = enqueue('interrupted')[1]['job_id']
    owner = str(uuid4())
    with closing(worker.connect()) as connection:
        claimed = jobs.claim(connection, owner)
        check('claim_interrupted_job', claimed['job_id'] == recovered)
        connection.cursor().execute('UPDATE ops.ChatQuestion SET attempt_started_at_utc=SYSUTCDATETIME() WHERE job_id=?', recovered)
        connection.commit()
        jobs.finish(connection, recovered, owner, error='interrupted', retry=True)
        connection.cursor().execute('UPDATE ops.Job SET available_at_utc=DATEADD(SECOND,-1,SYSUTCDATETIME()) WHERE job_id=?', recovered)
        connection.commit()
    with patch('ai_agent.chat.provider_from_environment', side_effect=AssertionError('Must not repeat provider')):
        base.worker.run_once(worker)
    result = base.request(app, '/api/v1/bi/questions/' + recovered, token=reader)[1]['result']
    check('recovery_does_not_repeat_paid_call', result['error_code'] == 'chat_attempt_interrupted')

    disabled_id = enqueue('disabled-worker')[1]['job_id']
    with patch('ai_agent.chat.provider_from_environment', side_effect=AssertionError('Must not call provider')):
        base.worker.run_once(worker.model_copy(update={'chat_enabled': False}))
    check('worker_independent_off_switch', base.request(app, '/api/v1/bi/questions/' + disabled_id, token=reader)[1]['result']['error_code'] == 'chat_disabled')

    # Concurrent requests must reserve at most 20 total, including the four requests above.
    with ThreadPoolExecutor(max_workers=5) as pool:
        responses = list(pool.map(lambda i: enqueue('budget-' + str(i)), range(22)))
    check('concurrent_daily_budget', sum(r[0] == 202 for r in responses) == 16 and sum(r[0] == 429 for r in responses) == 6)
    check('replay_works_after_budget_exhausted', enqueue('question-1')[1]['job_id'] == job_id)
    with closing(api.connect()) as connection:
        check('api_cannot_update_chat_result', connection.cursor().execute("SELECT HAS_PERMS_BY_NAME('ops.ChatQuestion','OBJECT','UPDATE')").fetchone()[0] == 0)
    with closing(worker.connect()) as connection:
        try:
            chat.save(connection, job_id, str(uuid4()), {'answer': 'stale'})
        except RuntimeError:
            check('stale_owner_cannot_publish', True)
        else:
            check('stale_owner_cannot_publish', False)
        check('api_worker_not_sa', connection.cursor().execute('SELECT SUSER_SNAME()').fetchone()[0] != 'sa')
    output = ROOT / 'docs/evidence/T-087'
    output.mkdir(parents=True, exist_ok=True)
    report = {'result': 'passed', 'command': 'python tests/integration/test_data_chat.py', 'database': database,
              'real_sql_server': True, 'synthetic_provider_only': True, 'new_azure_calls': 0,
              'verified_at_utc': datetime.now().astimezone().isoformat(), 'checks': checks, 'check_count': len(checks)}
    (output / 'integration.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'result': 'passed', 'checks': len(checks), 'new_azure_calls': 0}))


if __name__ == '__main__':
    main()
