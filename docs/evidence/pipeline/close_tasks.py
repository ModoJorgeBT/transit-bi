"""Reconcile T-030..047 and necessary dependencies from executed evidence only."""

from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[3]
SCOPE={
23:('Settings tipados, secretos enmascarados, límites y endpoint SQL local validados.','src/api/settings.py;.env.example','Contratos HTTP de negocio y autenticación continúan en T-026/T-027.'),
24:('JSON correlacionado por request/job/run, redacción y RSS nativo muestreado cada 50 ms; tiempos y filas por etapa verificados.','src/monitoring/observability.py;src/api/app.py','RSS es un máximo muestreado, no el benchmark integral T-082.'),
25:('API real en Compose, live 200 y ready 503 por base ausente/migración pendiente; recuperación a 200 con SQL real.','src/api/app.py;tests/integration/validate_readiness.py','No acredita endpoints de negocio posteriores.'),
28:('Encolado idempotente y conflicto de cuerpo, dos consumidores con una reclamación, lease y heartbeat probados en SQL real.','src/monitoring/jobs.py','Las rutas HTTP de encolado mantienen T-048.'),
29:('Worker real en Compose; despacho completo local a Gold, heartbeat 30 s/lease 120 s, recuperación y tres intentos, compuerta de arranque comprobados.','src/monitoring/worker.py;src/ingestion/service.py','Detectores e IA se incorporan con sus propias tareas; tipos aún no implementados fallan explícitamente.'),
30:('Entrada local confinada por basename y procedencia local_unverified persistida por el worker; original conservado.','src/ingestion/local_source.py;src/ingestion/service.py','La prueba Windows usa resolución sustituida cuando el host no permite crear symlinks reales.'),
31:('Streaming HTTPS validado, redirecciones restringidas, límites/timeouts/reintentos y publicación atómica; descarga oficial real coincide con el original.','src/ingestion/downloader.py','No se reemplaza el Parquet original; la copia oficial permanece ignorada por Git.'),
32:('Manifiesto/hash/esquema/filas y UUID persistidos; hash repetido reutiliza; período conflictivo lanza 409 tipificado o termina el trabajo failed/source_period_conflict sin publicar.','src/ingestion/registry.py;src/monitoring/jobs.py','El adaptador HTTP de estos errores se incorpora en T-048; no se certifica una ruta HTTP ausente.'),
33:('Carga modular con checkpoint y hash, reinicio sin duplicar y lote acotado; fuente mensual completa comparada en las 19 columnas; catálogo de 265 zonas versionado.','src/ingestion/bronze_loader.py;tests/integration/validate_monthly_ingestion.py','Se adopta el núcleo existente; esta verificación no obliga a reconstruir Silver/Gold del mes.'),
34:('Hash canónico independiente de posición; grupos persistidos por archivo; las dos filas duplicadas reciben WARN y ninguna desaparece.','src/data_quality/duplicates.py;sql/migrations/V014__duplicate_groups.sql','Coincidencia de hash produce observación, nunca deduplicación por similitud.'),
35:('Normalización modular de códigos, timestamps locales, DECIMAL(19,4), no finitos/fracciones/overflow y duración por límites de segundo probados.','src/transformation/canonical.py;tests/unit/test_pipeline_rules.py','El Parquet conserva la fuente sin pérdida; excepciones de representación también se registran en Bronze.'),
36:('Reglas temporales integradas: fecha nula, fuera de mes, duración no positiva, 86400/>86400 y cruce a febrero; no DELETE persistente.','src/data_quality/pipeline.py;sql/02_silver.sql','No se generaliza la resta local a meses con cambio horario.'),
37:('Distancia NULL/negativa rechaza; cero/extrema, importes y pasajeros observan; signos pequeños sobreviven al redondeo y filas se conservan.','src/data_quality/pipeline.py;src/transformation/canonical.py','Advertencias no cambian por sí solas la elegibilidad del viaje.'),
38:('Referencias a catálogos congelados, código original preservado, 264 distinto de -1 y desconocidos sin pérdida del viaje probados.','src/data_quality/pipeline.py;src/data_quality/catalogs.py','Proveedor 6 sigue históricamente desconocido; no se infiere su identidad.'),
39:('Comprobación de componentes a USD 0,02 y no disponible si falta componente; predicados por KPI con NULL/rechazos/cero probados.','src/data_quality/amount_check.py;src/data_quality/eligibility.py','No se recalcula el importe oficial ni se imputa cero a opcionales.'),
40:('Clasificador conectado a upsert Silver y QualityIssue única por fila/regla; multicausa, conteo distinto y triggers anti-DELETE probados.','src/transformation/service.py;src/data_quality/pipeline.py;sql/migrations/V013__pipeline_publication.sql','Las vistas/modelo de calidad de Power BI mantienen sus tareas de consumidor.'),
41:('Compuerta exacta 5 %/>5 % en Python y SQL, failed/quality_gate_failed y diagnóstico persistidos; publicación anterior intacta.','src/data_quality/reconciliation.py;src/transformation/warehouse/publication.py;infra/docker/config/quality-v1.json','El umbral sigue en 5 %; modificarlo requiere nueva versión y decisión humana.'),
42:('Dimensiones deterministas/catálogos conectados al pipeline; claves estables, febrero y desconocidos probados en ejecución y repetición.','src/transformation/warehouse/dimensions.py;sql/03_gold.sql','No se requiere historia SCD2 de nombres en este MVP.'),
43:('FactQualityRow recibe cada fila, incluso rechazos; fecha/hora ausente sin miembro inventado y ambas zonas conservadas; observado cuenta filas.','sql/migrations/V013__pipeline_publication.sql;tests/integration/validate_pipeline.py','Su refresh/modelado en Power BI continúa en la fase de BI.'),
44:('Gold canónico invocado dentro de publicación; solo elegibles, medidas/flags y claves conservados; fixture y núcleo mensual verificados.','sql/03_gold.sql;src/transformation/warehouse/publication.py','Vistas/API de consumo histórico mantienen tareas posteriores.'),
45:('Reemplazo Gold, snapshot de viajes/calidad y activación unidos transaccionalmente; repetición reutiliza y fallo tras DELETE restaura hechos y publicación.','sql/migrations/V013__pipeline_publication.sql;src/transformation/warehouse/publication.py','La publicación por API y selección histórica de consumidores no se certifican por este núcleo.'),
46:('Cuatro vistas 04 y 05 completo revalidados: 25 controles reales, controles sintéticos históricos y ausencia de diferencias de valores/grupos.','sql/04_views.sql;sql/05_validate.sql;tests/integration/validate_analytics_views.py','Vistas semánticas adicionales y consumidores siguen sus tareas, conforme al alcance explícito T-046.'),
47:('SQL independiente del oráculo 4/30/15/5÷3/25/5, filtros temporales/ambas zonas, participaciones, propinas, vacío y alertas sin multiplicación verificados.','tests/integration/reference/metrics.sql;tests/integration/reference/participations.sql;tests/integration/reference/alerts.sql;tests/integration/test_metric_oracle.py','No se declara ejecución DAX en Desktop ni API de métricas; T-071/T-072/T-050 las contrastan después.'),
}


def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))


def sha(path):
    return hashlib.sha256((ROOT/path).read_bytes()).hexdigest()


def main():
    evidence=['docs/evidence/pipeline/integration.json','docs/evidence/pipeline/metric-oracle.json','docs/evidence/pipeline/monthly-ingestion.json','docs/evidence/pipeline/official-download.json','docs/evidence/pipeline/runtime.json','docs/evidence/pipeline/readiness.json','docs/evidence/pipeline/monthly-publication.json']
    reports=[read(p) for p in evidence]
    assert all(r['result']=='passed' for r in reports)
    assert reports[0]['check_count']>=45
    assert reports[2]['rows']==2964624 and reports[2]['mismatch_rows']==0 and reports[2]['compared_columns']==19
    assert reports[2]['before_gold']==reports[2]['after_gold']
    assert reports[4]['before']==reports[4]['after_additive_migrations']
    assert reports[5]['pending_migration']==reports[5]['missing_database']==503
    assert reports[6]['quality_rows']==2964624 and reports[6]['trip_snapshot_rows']==2963720
    assert reports[6]['before_gold']==reports[6]['after_gold'] and reports[6]['active_snapshots']==1
    views=read('docs/evidence/views/validation.json')
    assert views['all_checks_passed'] and len(views['checks'])==25
    suites=ET.parse(ROOT/'.cache/pipeline-unit.xml').getroot().findall('testsuite')
    total=sum(int(s.attrib['tests']) for s in suites)
    assert total>=260 and all(int(s.attrib.get(k,0))==0 for s in suites for k in ('errors','failures','skipped'))
    paths=[p.relative_to(ROOT).as_posix() for parent in ('src/api','src/monitoring','src/ingestion','src/data_quality','src/transformation','tests/integration/reference') for p in (ROOT/parent).rglob('*') if p.is_file() and p.suffix in {'.py','.sql'}]
    paths += ['infra/docker/verify_pipeline_runtime.py','infra/docker/Dockerfile','docker-compose.yml','tests/integration/validate_pipeline.py','tests/integration/test_metric_oracle.py','tests/integration/validate_readiness.py','tests/integration/validate_monthly_ingestion.py','tests/integration/validate_monthly_publication.py','tests/integration/validate_official_download.py','docs/evidence/pipeline/close_tasks.py','docs/adr/0011-modular-pipeline-adoption.md','infra/docker/config/quality-v1.json']
    paths += [p.relative_to(ROOT).as_posix() for p in (ROOT/'sql/migrations').glob('V*.sql')]
    common={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'baseline_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'python':sys.version,'unit_tests_passed':total,'sql_checks':reports[0]['check_count'],'monthly_rows_compared':2964624,'command':'python docs/evidence/pipeline/close_tasks.py','executed_commands':['python tests/integration/validate_pipeline.py','python tests/integration/test_metric_oracle.py','python tests/integration/validate_monthly_ingestion.py','python tests/integration/validate_readiness.py','python infra/docker/verify_pipeline_runtime.py','python tests/integration/validate_analytics_views.py','python -m pytest tests/unit -q --junitxml=.cache/pipeline-unit.xml','python -m ruff check src tests infra'],'input_evidence':[{'path':p,'sha256':sha(p)} for p in evidence+['docs/evidence/views/validation.json']],'artifact_sha256':[{'path':p,'sha256':sha(p)} for p in sorted(set(paths))]}
    plan=(ROOT/'plan.md').read_text(encoding='utf-8-sig')
    rows={int(line.split('|')[1].strip()[2:]):[c.strip() for c in line.strip('|').split('|')] for line in plan.splitlines() if line.startswith('| T-')}
    for number,(scope,artifacts,limits) in SCOPE.items():
        task=f'T-{number:03d}'
        folder=ROOT/'docs/evidence'/task
        folder.mkdir(exist_ok=True)
        row=rows[number]
        proof=common|{'task':task,'objectives':row[1],'requirements':row[2],'verified_scope':scope,'remaining_scope':'Ninguno para su criterio de salida. '+limits,'artifacts':artifacts,'criterion':row[6]}
        (folder/'validation.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (folder/'evidence.md').write_text(f'# {task} — verificada\n\nObjetivos: {row[1]}. Requisitos: {row[2]}.\n\n{scope}\n\nLímite: {limits}\n\nCriterio: {row[6]}\n\nComandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).\nPruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).\n{total} unitarias y {reports[0]["check_count"]} controles SQL aprobados; 25 controles de vistas.\nOriginales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).\n',encoding='utf-8')
    print(json.dumps({'closed_tasks':sorted(SCOPE),'unit_tests':total,'sql_checks':reports[0]['check_count'],'monthly_rows':2964624}))


if __name__=='__main__':
    main()
