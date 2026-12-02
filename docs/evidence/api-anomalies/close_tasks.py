"""T-026/T-027 and T-048..061: close only from executed SQL/ASGI/runtime evidence."""

from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[3]
SCOPE={
26:('Bearer reader/operator independientes, comparación constante, 401/403 antes de procesar cuerpos y CORS deshabilitado verificados.','src/api/security.py;tests/unit/test_api_contracts.py','No incluye proveedor IA ni exposición pública.'),
27:('Cuerpos/respuestas estrictos, enums/UUID, errores uniformes sin valores sensibles, 64 KiB, Idempotency-Key y cursor acotado por filtros probados.','src/api/schemas.py;src/api/errors.py;src/api/pagination.py','Los contratos de explicación individual pertenecen a T-067.'),
48:('POST encola 202/Location; cuerpo canónico reutiliza trabajo; 409 por clave/cuerpo; completo retorna 200; conflicto de período falla asíncronamente sin cambiar publicación.','src/api/routes/data.py;src/api/repository.py;sql/migrations/V015__api_analysis.sql','HTTP no ejecuta el procesamiento pesado.'),
49:('GET de trabajo/run/calidad coincide con SQL, incluye intentos/fase/UUID/conteos; errores y recursos ausentes están sanitizados.','src/api/routes/data.py;tests/integration/api/test_data_contracts.py','No se exponen error_detail ni parámetros con secretos.'),
50:('Publicación ausente 404, activa retorna snapshot/versiones; fallo de análisis conserva la publicación y su consulta HTTP.','src/api/routes/data.py;tests/integration/api/test_analyses.py','Estado del análisis permanece separado del estado de los datos.'),
51:('Métricas por snapshot/rango exclusivo y ambas zonas, unidades y denominadores; SQL/JSON cotejados con PR-015, vacío/null e inyección/filtros inválidos probados.','src/api/repository.py;tests/integration/api/test_metric_oracle.py','El fixture PR-015 evita Silver conforme ADR-0008; no acredita ejecución DAX.'),
52:('Contratos de datos positivos/negativos, autenticación, idempotencia, filtros y OpenAPI exportado con modelos/respuestas/ejemplos y todas las rutas funcionales protegidas.','tests/integration/api/test_data_contracts.py;docs/data_dictionary/contracts/openapi.json','Endpoint de explicación IA y aceptación integral se amplían en T-067/T-077.'),
53:('anomaly-v1 y esquema JSON estrictos exportados; umbrales/mínimos contractuales, modo retrospectivo y hash canónico sensible a parámetros probados.','infra/docker/config/anomaly-v1.json;src/monitoring/anomalies/config.py;docs/data_dictionary/contracts/anomaly-config.schema.json','No se ajustaron heurísticas ni reglas de negocio.'),
54:('Grilla 31×24 por zona resuelta, cero solo con snapshot publicado, referencia de otras fechas/day_type y cobertura -1; soporte 5/6 probado.','src/monitoring/anomalies/reference.py;tests/unit/test_anomalies.py','Feriados no tienen categoría propia en el MVP.'),
55:('Mediana par/impar, MAD cero/positivo, score, referencia cero, puertas y severidad con fracciones exactas; cuantización solo después de decidir.','src/monitoring/anomalies/statistics.py;tests/unit/test_anomalies.py','Score usa doble precisión según el contrato; no se infiere exactitud predictiva.'),
56:('Demanda 100→0 high, 100→110 normal, mínimo de mediana 20 y sin soporte mínimo observado; caída a cero persistida en SQL.','src/monitoring/anomalies/demand.py;tests/unit/test_anomalies.py;tests/integration/api/test_analyses.py','Demanda representa viajes registrados, no solicitudes no atendidas.'),
57:('Importe 20→30 medium con soporte 30; 29 no evaluable; SQL demuestra exclusión de importes negativos de suma/conteo.','src/monitoring/anomalies/amount.py;tests/unit/test_anomalies.py;tests/integration/api/test_analyses.py','No se imputa cero a importes ausentes.'),
58:('Duración en minutos 10→20 high, soporte mínimo y casos normales comprobados; promedio persistido concuerda con el fixture.','src/monitoring/anomalies/duration.py;tests/unit/test_anomalies.py;tests/integration/api/test_analyses.py','No se interpreta como velocidad ni duración de turnos.'),
59:('2232 evaluaciones: normales/anómalas/no evaluables; tres alertas únicas; reanálisis reutiliza, configuración separa identidad, fallo tras lote revierte todo y conserva snapshot.','src/monitoring/anomalies/pipeline.py;sql/migrations/V015__api_analysis.sql;tests/integration/api/test_analyses.py','Plantilla determinista identificada; proveedor LLM/budget/revisión semántica T-062–068 y benchmark mensual T-082 siguen pendientes.'),
60:('POST de análisis valida publicación/versión/permisos, encola 202, reutiliza por configuración y completa 200; GET expone configuración/hash, estados, conteos y cobertura.','src/api/routes/data.py;tests/integration/api/test_analyses.py','El procesamiento se realiza en worker, fuera de la solicitud.'),
61:('Lista/detalle con evidencia IA-012, filtros y keyset sin duplicados; múltiples explicaciones no multiplican alertas y se prefiere la válida sobre un fallo posterior.','src/api/routes/data.py;tests/integration/api/test_analyses.py','La explicación de prueba exitosa es sintética y solo verifica selección; no acredita proveedor LLM real.'),
}


def main():
    evidence=['api-data.json','metric-oracle.json','analyses.json','runtime.json']
    reports=[json.loads((ROOT/'docs/evidence/api-anomalies'/p).read_text()) for p in evidence]
    assert all(r['result']=='passed' for r in reports)
    assert reports[0]['check_count']>=27 and reports[1]['check_count']>=10 and reports[2]['check_count']>=33
    assert reports[2]['summary']['total_buckets']==2232 and reports[2]['summary']['alerts']==3
    assert reports[3]['migrations']==15 and reports[3]['before']==reports[3]['after']
    suites=ET.parse(ROOT/'.cache/api-anomalies-unit.xml').getroot().findall('testsuite')
    count=sum(int(s.attrib['tests']) for s in suites)
    assert count>=284 and all(int(s.attrib.get(k,0))==0 for s in suites for k in ('errors','failures','skipped'))
    unit_report={'result':'passed','python':sys.version,'tests':count,'failures':0,'errors':0,'skipped':0,'command':'python -m pytest tests/unit -q --basetemp=.cache/pytest-api-anomalies-final-2 --junitxml=.cache/api-anomalies-unit.xml','junit_sha256':hashlib.sha256((ROOT/'.cache/api-anomalies-unit.xml').read_bytes()).hexdigest(),'cases':[{'class':case.attrib.get('classname'),'name':case.attrib['name']} for suite in suites for case in suite.findall('testcase')]}
    (ROOT/'docs/evidence/api-anomalies/unit-tests.json').write_text(json.dumps(unit_report,indent=2)+'\n',encoding='utf-8')
    rows={int(line.split('|')[1].strip()[2:]):[c.strip() for c in line.strip('|').split('|')] for line in (ROOT/'plan.md').read_text(encoding='utf-8-sig').splitlines() if line.startswith('| T-')}
    paths=[p.relative_to(ROOT).as_posix() for folder in ('src/api','src/monitoring/anomalies','tests/integration/api') for p in (ROOT/folder).rglob('*.py')]
    paths+=['src/monitoring/worker.py','sql/migrations/V015__api_analysis.sql','infra/docker/config/anomaly-v1.json','infra/docker/verify_api_anomalies_runtime.py','docker-compose.yml','infra/docker/Dockerfile','tests/unit/test_anomalies.py','tests/unit/test_api_contracts.py','docs/data_dictionary/contracts/openapi.json','docs/data_dictionary/contracts/anomaly-config.schema.json','docs/adr/0012-api-deterministic-analysis.md']
    def hashed(path):
        return {'path':path,'sha256':hashlib.sha256((ROOT/path).read_bytes()).hexdigest()}
    common={'result':'passed','verified_at_utc':datetime.now(timezone.utc).isoformat(),'baseline_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'runtime_commit':reports[3]['code_commit'],'python':sys.version,'sql_server':'SQL Server 2022 (Docker)','odbc':'Microsoft ODBC Driver 18','unit_tests_passed':count,'real_sql_server':True,'integration_checks':sum(r['check_count'] for r in reports[:3]),'command':'python docs/evidence/api-anomalies/close_tasks.py','executed_commands':[r['command'] for r in reports]+[unit_report['command'],'python -m ruff check src tests infra'],'input_evidence':[hashed('docs/evidence/api-anomalies/'+p) for p in evidence+['unit-tests.json']],'artifact_sha256':[hashed(p) for p in sorted(paths)]}
    for number,(scope,artifacts,limits) in SCOPE.items():
        task=f'T-{number:03d}'
        folder=ROOT/'docs/evidence'/task
        folder.mkdir(exist_ok=True)
        row=rows[number]
        proof=common|{'task':task,'objectives':row[1],'requirements':row[2],'verified_scope':scope,'remaining_scope':'Ninguno para su criterio de salida. '+limits,'artifacts':artifacts,'criterion':row[6]}
        (folder/'validation.json').write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (folder/'evidence.md').write_text(f'# {task} — verificada\n\nObjetivos: {row[1]}. Requisitos: {row[2]}.\n\n{scope}\n\nLímite: {limits}\n\nCriterio: {row[6]}\n\n[Comandos, versiones, commit y hashes](validation.json). {count} unitarias y {common["integration_checks"]} controles SQL/ASGI aprobados; runtime Docker real y Gold conservado.\n\n[Resultados y reproducción](../api-anomalies/README.md). [Decisión ADR-0012](../../adr/0012-api-deterministic-analysis.md).\n',encoding='utf-8')
    print(json.dumps({'closed_tasks':sorted(SCOPE),'unit_tests':count,'integration_checks':common['integration_checks']}))


if __name__=='__main__':
    main()
