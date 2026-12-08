"""T-087 / OB-004, OB-007, OB-008 / CHAT-003..005: Azure selects immutable facts."""

from contextlib import closing
from datetime import date
import json
import os
from pathlib import Path

from ai_agent.evidence import serialize
from ai_agent.providers import ProviderError
from ai_agent.service import provider_from_environment
from api import repository as db
from transformation.warehouse.dashboard import dashboard

SCHEMA = {
    'type': 'object', 'additionalProperties': False, 'required': ['answerable', 'evidence_ids'],
    'properties': {'answerable': {'type': 'boolean'},
                   'evidence_ids': {'type': 'array', 'items': {'type': 'string'}, 'maxItems': 5}},
}
PROMPT = Path(__file__).parent / 'prompts/chat-v1.txt'
LIMITATIONS = [
    'Cada pregunta es independiente y usa los filtros aplicados, sin comparar meses.',
    'Las cifras provienen del warehouse; Azure selecciona evidencia y no calcula valores.',
    'Importes registrados no son utilidad; propinas solo cubren tarjeta.',
    'Las alertas son retrospectivas y no confirman causas ni fraude.',
    'Rankings: volumen de viajes, cinco zonas y tres rutas principales; no otros ordenamientos.',
]


def value(number, unit=''):
    if number is None:
        return 'sin datos elegibles'
    return (format(number, ',.2f') if isinstance(number, float) else format(number, ',d')) + (' ' + unit if unit else '')


def build_package(data, question):
    """Bounded server-only facts, never browser-supplied figures or model-authored numbers."""
    facts = {}
    labels = {
        'registered_rows': ('Registros recibidos', ''), 'accepted_trips': ('Viajes aceptados', ''),
        'rejected_rows': ('Registros rechazados', ''), 'observed_rows': ('Registros observados por calidad', ''),
        'total_amount_usd': ('Importe total elegible', 'USD'), 'average_amount_usd': ('Importe promedio elegible', 'USD/viaje'),
        'average_distance_miles': ('Distancia promedio elegible', 'millas'),
        'average_duration_minutes': ('Duración promedio elegible', 'minutos'),
        'amount_per_mile_usd': ('Importe por distancia elegible', 'USD/milla'),
        'card_tips_usd': ('Propinas registradas en tarjeta', 'USD'),
    }
    for key, (label, unit) in labels.items():
        facts['metric.' + key] = label + ': ' + value(data['metrics']['metrics'][key], unit) + '.'
    for kind, rows, key in [('daily', data['daily'], 'pickup_date_key'), ('hourly', data['hourly'], 'pickup_time_key')]:
        for direction, reverse in [('max', True), ('min', False)]:
            if rows:
                ordered = sorted(rows, key=lambda row: (-row['trips'] if reverse else row['trips'], row[key]))
                row = ordered[0]
                bucket = str(row[key])
                if kind == 'daily':
                    bucket = bucket[:4] + '-' + bucket[4:6] + '-' + bucket[6:8]
                else:
                    bucket = bucket.zfill(2) + ':00 (hora local)'
                facts[kind + '.' + direction] = ('Mayor' if reverse else 'Menor') + ' volumen ' + ('diario' if kind == 'daily' else 'horario') + ': ' + bucket + ', ' + value(row['trips']) + ' viajes; empate resuelto por fecha/hora ascendente, solo franjas con viajes.'
    for group, field in [('origins', 'pickup_zone'), ('destinations', 'dropoff_zone'), ('routes', None), ('payments', 'name')]:
        title = {'origins': 'Origen', 'destinations': 'Destino', 'routes': 'Ruta', 'payments': 'Método de pago'}[group]
        for index, row in enumerate(data[group][:3 if group == 'routes' else 5], 1):
            label = row[field] if field else row['pickup_zone'] + ' → ' + row['dropoff_zone']
            facts[f'{group}.{index}'] = f'{title}, posición {index} por volumen: {label}, {value(row["trips"])} viajes.'
    quality = data['quality_file']
    facts['quality.file'] = 'Archivo completo, sin filtros: ' + '; '.join(
        label + ' ' + value(quality[key]) for key, label in [('received_rows', 'recibidos'), ('accepted_rows', 'aceptados'), ('rejected_rows', 'rechazados'), ('observed_rows', 'observados')]) + '. Observaciones pueden coexistir.'
    if data['analysis'] is None:
        facts['alerts.status'] = 'No hay análisis de anomalías completado para este snapshot. No implica ausencia de anomalías.'
    else:
        counts = data['alert_counts']
        facts['alerts.count'] = f'Alertas del análisis {data["analysis"]["analysis_id"]}, filtradas por fecha y origen: {counts["total"]}; altas {counts["high"]}; medias {counts["medium"]}. Destino no se aplica a alertas.'
    scope = {'snapshot_id': data['snapshot']['snapshot_id'], 'period': data['snapshot']['period'][:7], **data['metrics']['filters']}
    # Labels describe precisely the same certified metrics and populations as the dashboard.
    return {'question': question, 'scope': scope, 'facts': facts}


def grounded_answer(text, package):
    try:
        output = json.loads(text)
        if not isinstance(output, dict) or set(output) != {'answerable', 'evidence_ids'} or type(output['answerable']) is not bool:
            raise ValueError()
        ids = output['evidence_ids']
        if not isinstance(ids, list) or len(ids) > 5 or any(not isinstance(key, str) or key not in package['facts'] for key in ids):
            raise ValueError()
        if len(set(ids)) != len(ids) or output['answerable'] != bool(ids):
            raise ValueError()
    except (ValueError, TypeError):
        raise ProviderError('invalid_chat_output') from None
    evidence = [{'id': key, 'text': package['facts'][key]} for key in ids]
    return {'answer': '\n'.join(item['text'] for item in evidence) if evidence else
            'No hay evidencia suficiente para responder esa pregunta en el mes y filtros aplicados. Pregunta por indicadores, mayor/menor volumen, zonas principales, pagos, calidad o conteo de alertas. Cambia fechas o zonas desde los filtros.',
            'answerable': output['answerable'], 'scope': package['scope'], 'evidence': evidence,
            'limitations': LIMITATIONS, 'origin': 'azure_evidence_selection'}


def run_chat_job(settings, parameters, *, job_context, provider=None, config=None):
    job_id, owner = job_context
    with closing(settings.connect()) as connection:
        existing = db.one(connection, 'SELECT result_json,attempt_started_at_utc FROM ops.ChatQuestion WHERE job_id=?', job_id)
        if existing['result_json']:
            return
        if existing['attempt_started_at_utc']:
            return store_failure(connection, job_id, owner, 'chat_attempt_interrupted')
        if not settings.chat_enabled:
            return store_failure(connection, job_id, owner, 'chat_disabled')
        try:
            if provider is None:
                provider, config = provider_from_environment(dict(os.environ) | {'AI_ENABLED': 'true'})
            data = dashboard(parameters['snapshot_id'], date.fromisoformat(parameters['date_from']),
                             date.fromisoformat(parameters['date_to']), parameters.get('pickup_location_id'),
                             parameters.get('dropoff_location_id'), connection=connection)
            package = build_package(data, parameters['question'])
            if len(serialize(package)) > config['max_context_characters']:
                raise ProviderError('context_limit')
            # Commit a lease-guarded reservation BEFORE network I/O. No automatic Azure retry.
            cursor = connection.cursor()
            cursor.execute('''UPDATE q SET attempt_started_at_utc=SYSUTCDATETIME(),model=?
                FROM ops.ChatQuestion q JOIN ops.Job j ON j.job_id=q.job_id
                WHERE q.job_id=? AND q.attempt_started_at_utc IS NULL AND j.state='running'
                AND j.lease_owner=? AND j.lease_expires_at_utc>SYSUTCDATETIME()''', config['model'], job_id, owner)
            reserved = cursor.rowcount == 1
            connection.commit()
            if not reserved:
                raise RuntimeError('lease_lost')
            result = provider.complete(PROMPT.read_text(encoding='utf-8'), package, SCHEMA, config)
            if result.output_tokens is not None and result.output_tokens > config['max_output_tokens']:
                raise ProviderError('output_limit')
            answer = grounded_answer(result.text, package)
            answer['model'] = config['model']
            save(connection, job_id, owner, answer, result.input_tokens, result.output_tokens)
        except (ProviderError, ValueError, OSError) as failure:
            code = failure.code if isinstance(failure, ProviderError) else 'chat_not_configured'
            store_failure(connection, job_id, owner, code)


def save(connection, job_id, owner, result, input_tokens=None, output_tokens=None):
    cursor = connection.cursor()
    cursor.execute('''UPDATE q SET result_json=?,input_tokens=?,output_tokens=?
        FROM ops.ChatQuestion q JOIN ops.Job j ON j.job_id=q.job_id WHERE q.job_id=?
        AND j.state='running' AND j.lease_owner=? AND j.lease_expires_at_utc>SYSUTCDATETIME()''',
                   serialize(result), input_tokens, output_tokens, job_id, owner)
    updated = cursor.rowcount == 1
    connection.commit()
    if not updated:
        raise RuntimeError('lease_lost')


def store_failure(connection, job_id, owner, code):
    save(connection, job_id, owner, {'answer': 'No se pudo obtener una respuesta de Azure. El dashboard sigue disponible.',
                                    'answerable': False, 'origin': 'unavailable', 'error_code': code,
                                    'evidence': [], 'limitations': LIMITATIONS})
