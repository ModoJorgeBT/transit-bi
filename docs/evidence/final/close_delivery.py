"""T-069..085: evidence-led closure, historical inputs preserved, no SQL/provider calls."""

from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[3]
SCOPE={
62:('Paquete mínimo, esquema estricto, límites y referencias inventadas rechazadas; pruebas previas y revisión de las siete respuestas persistidas.','src/ai_agent/evidence.py;src/ai_agent/schemas.py','No se envían originales ni secretos.'),
63:('Prompt español versionado, tratamiento de texto como datos, validación de prosa y referencias; salidas reales cotejadas con sus números deterministas.','src/ai_agent/prompts/v1.txt;src/ai_agent/validation.py','Hipótesis no equivalen a causas confirmadas.'),
64:('Azure Responses con modelo/configuración registrados, credenciales por entorno y límites; integración real histórica preservada.','infra/docker/config/models.json;docs/ai-provider.md','Tarifa histórica aproximada, sin garantizar precio futuro; clave no rotada por decisión expresa.'),
65:('Adaptador y proveedor simulado, errores transitorios/autenticación, timeout/contexto/salida y esquema estricto; 330 unitarias de CI y siete respuestas reales ya existentes.','src/ai_agent/providers.py;tests/unit/test_ai_provider.py','No se efectuaron llamadas nuevas en este cierre.'),
66:('SQL real: 21 alertas sintéticas, 20 explicaciones iniciales y una pending_budget; orden prioritario estable; replay sin llamadas, caché sin duplicados y petición individual explícita. Contexto inválido y uso de respuestas rechazadas auditables.','src/ai_agent/service.py;tests/integration/test_ai_budget.py','El proveedor del test es simulado y no acredita disponibilidad actual de Azure.'),
67:('POST de explicación estricto con prompt/modelo registrados, permisos, idempotencia, trabajo/worker y recuperación explícita; probado en SQL real y documentado en OpenAPI.','src/api/routes/data.py;src/api/schemas.py;sql/migrations/V018__api_explanation.sql','No se crean explicaciones por consultar el dashboard.'),
68:('Siete explicaciones reales persistidas, seis combinaciones regla/dirección, cotejo SQL/esquema/referencias; tres reglas y alza/caída cubiertas sin repetir llamadas.','docs/evidence/T-068/manifest.json;docs/ai-review.md;tests/integration/review_existing_ai.py','Once intentos históricos; cuatro fallidos con uso incompleto y costo real potencialmente mayor al registrado. Autorizaciones excedidas históricas documentadas; no se reescriben.'),
69:('HTML principal autorizado; Desktop y motor DAX disponibles; cuenta Power BI SELECT sin DML/db_owner; entorno y refresh documentados.','docs/powerbi-environment.md;docs/runbook.md','PBIP nativo no forma parte de esta entrega visual; ADR-0013.'),
70:('Modelo BIM interpretado por TOM: diez tablas/catorce relaciones unidireccionales; consultas M con snapshot/análisis coherentes y refresh HTML/API real conciliado.','powerbi/model/model.bim;powerbi/queries;src/api/routes/bi.py','No se afirma apertura/refresh de un reporte PBIP vacío.'),
71:('Medidas core ejecutadas en motor DAX nativo con oráculo PR-015 y población vacía; conteos/poblaciones/importes y promedios conciliados con SQL/API.','powerbi/measures/core.dax;powerbi/validate_dax.ps1','PR-015 es fixture semántico aislado; Silver conserva su rechazo de distancia NULL.'),
72:('Razón de sumas, participaciones por contexto, distancia cero y propinas tarjeta comprobadas entre medidas nativas y oráculos SQL/API.','powerbi/measures/ratios.dax;tests/integration/reference/metrics.sql','Las propinas en efectivo no están cubiertas; USD no representa utilidad.'),
73:('Dos medidas de alertas verificadas en DAX, vista única por alerta con explicación válida preferida y presentación HTML completa de IA/plantilla.','powerbi/measures/alerts.dax;sql/migrations/V017__bi_alert_explanation.sql;src/api/static/dashboard.js','Los intentos de explicación no multiplican alertas; filtros de destino/pago no se aplican a ellas.'),
74:('Dashboard estratégico real: seis KPIs, tendencia/hora, rankings origen/destino/rutas, pagos/propinas, filtros y exportación; escritorio/móvil revisados con Edge.','src/api/static/index.html;src/api/static/dashboard.js;src/api/static/dashboard.css','Entrega HTML conforme a la autorización; no se presenta un PBIP como terminado.'),
75:('Dashboard operativo con matriz día/hora, calidad global diferenciada, alertas por regla/severidad/estado y detalle real de hipótesis/comprobaciones/limitaciones.','src/api/routes/bi.py;src/api/static/dashboard.js','La referencia insuficiente se muestra como no evaluable y no como ausencia de anomalía.'),
76:('Diecisiete medidas DAX nativas, dieciséis controles SQL/refresh y revisión de navegador, fechas y ambas zonas; tolerancias y vacío conciliados.','docs/powerbi-validation.md;docs/evidence/bi/dax.json;docs/evidence/bi/refresh.json;docs/evidence/bi/browser.json','Se reutiliza la prueba DAX existente; no se simula un refresh PBIP.'),
77:('CI vigente con SQL Server desde bases vacías, dieciocho migraciones, restricciones/FKs, compuerta 5 %/>5 % y contratos API completos incluido explicación simulada.','tests/integration/test_warehouse.py;.github/workflows/ci.yml','SQLite y mocks no acreditan las comprobaciones SQL.'),
78:('Concurrencia, claim/lease/heartbeat, máximo de intentos, checkpoint/replay, rollback y reanálisis reproducibles en suites reales; publicación conservada al fallar.','tests/integration/validate_pipeline.py;tests/integration/api/test_analyses.py','Se reutilizan suites verdes y la recuperación mensual histórica; no se interrumpen datos originales nuevamente.'),
79:('CI/local sin secretos, control positivo activo, permisos/auth/rutas/SQL/límites y pruebas de contexto/prosa; consulta de dashboards sin llamadas ni exposición de tokens.','infra/ci/check_secrets.py;tests/unit/test_ai_closure.py;docs/security-validation.md','Clave reportada expuesta en chat: riesgo aceptado, no remediado. Excepción exacta solo para clave sintética histórica de test.'),
80:('GitHub Actions verde: lint/330 unitarias/secretos/build; SQL Server real, migraciones, 21 alertas simuladas, backup/restore e imagen de aplicación.','docs/evidence/final/github-run.json;.github/workflows/ci.yml','El job SQL no declara pruebas de UI/DAX manuales ni llamadas reales de proveedor.'),
81:('Runbook actualizado y restauración real a una base nueva con COPY_ONLY/CHECKSUM, DBCC CHECKDB e inventario/snapshots idénticos.','docs/runbook.md;tests/integration/test_restore.py','La prueba restaura un fixture, nunca sobrescribe TransitBI; backups no se versionan.'),
82:('Mes original completo ingerido/publicado, descarga oficial contrastada; 580320 evaluaciones persistidas reproducidas; tiempo/RSS/CPU/RAM/disco registrados y originales conservados.','docs/benchmark.md;tests/integration/validate_delivery.py','La medición de referencia de solo lectura se separa de la persistencia original; RSS es máximo muestreado.'),
83:('Recorrido: snapshot mensual coherente SQL/API/HTML, explicación real existente revisada en navegador; reinicio de SQL/API/worker con conteos, alertas y publicación persistentes.','docs/end-to-end-validation.md;infra/bi/verify_runtime.py;infra/bi/browser_review.mjs','No se repiten llamadas pagadas; el worker quedó con IA deshabilitada para el cierre.'),
84:('Ocho preguntas enlazadas a visual, filtro, respuesta y limitación con datos del snapshot real; guion de demostración actualizado.','docs/demo.md;docs/entregables/guion-exposicion.md','No se infiere demanda no atendida, rentabilidad, causalidad ni estacionalidad anual.'),
85:('Auditoría de 194 IDs/85 tareas, dependencias, evidencias y once CA bajo contrato 5.1; acta y entregables con límites y riesgo aceptado explícitos.','docs/acceptance.md;docs/validation.md;docs/task-status.csv;docs/entregables','La aceptación es técnica de esta entrega HTML; PBIP nativo opcional y clave no rotada no se presentan como remediados.'),
}


def read(path):
    return json.loads((ROOT/path).read_text(encoding='utf-8-sig'))


def main():
    inputs=['docs/evidence/final/github-run.json','docs/evidence/final/warehouse.json','docs/evidence/final/restore.json','docs/evidence/final/security.json','docs/evidence/final/ai-budget.json','docs/evidence/final/ai-existing-review.json','docs/evidence/final/delivery.json','docs/evidence/final/runtime.json','docs/evidence/bi/dax.json','docs/evidence/bi/refresh.json','docs/evidence/bi/browser.json','docs/evidence/pipeline/monthly-publication.json','docs/evidence/pipeline/official-download.json']
    reports=[read(path) for path in inputs]
    assert reports[0]['conclusion']=='success' and reports[0]['unit_tests_passed']>=330
    assert all(report.get('result')=='passed' for report in reports[1:])
    assert reports[1]['migrations']==18
    assert reports[2]['before']==reports[2]['after']
    assert reports[3]['history_findings']==reports[3]['candidate_findings']==0
    assert reports[4]['initial_calls']==20 and reports[4]['replay_calls']==0
    assert reports[5]['reviewed_count']>=5 and reports[5]['new_provider_calls']==0
    assert reports[7]['before']==reports[7]['after_restart'] and reports[7]['new_provider_calls']==0
    assert len(reports[8]['measures'])==17 and all(case['passed'] for case in reports[8]['measures'])
    assert reports[9]['check_count']>=16 and reports[10]['check_count']>=13
    for path in ('docs/runbook.md','docs/demo.md','docs/benchmark.md','docs/end-to-end-validation.md','docs/security-validation.md','docs/acceptance.md'):
        assert (ROOT/path).is_file(),path
    rows={int(line.split('|')[1].strip()[2:]):[c.strip() for c in line.strip('|').split('|')] for line in (ROOT/'plan.md').read_text(encoding='utf-8-sig').splitlines() if line.startswith('| T-')}
    assert len(rows)==85
    paths=[p.relative_to(ROOT).as_posix() for parent in ('src','sql/migrations','powerbi/model','powerbi/measures','powerbi/queries') for p in (ROOT/parent).rglob('*') if p.is_file() and p.suffix in {'.py','.sql','.bim','.json','.dax','.m','.txt','.html','.css','.js'}]
    paths += ['intent.md','spec.md','plan.md','.github/workflows/ci.yml','docs/adr/0013-html-primary-bi.md','infra/bi/browser_review.mjs','infra/bi/verify_runtime.py','infra/reporting/build_deliverables.py','infra/reporting/requirements.lock','docs/acceptance.md','docs/runbook.md','docs/demo.md']
    def hashed(path):
        return {'path':path,'sha256':hashlib.sha256((ROOT/path).read_bytes()).hexdigest()}
    common={'result':'passed','closure_contract':'5.1.0','verified_at_utc':datetime.now(timezone.utc).isoformat(),'baseline_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),'runtime_commit':reports[7]['code_commit'],'ci_commit':reports[0]['headSha'],'python':sys.version,'new_provider_calls':0,'risk_accepted':'Azure key rotation declined by user; no value reproduced.','unit_tests_passed':reports[0]['unit_tests_passed'],'input_evidence':[hashed(path) for path in inputs],'artifact_sha256':[hashed(path) for path in sorted(paths)],'command':'python docs/evidence/final/close_delivery.py'}
    index={}
    for number,(scope,artifacts,limits) in SCOPE.items():
        task=f'T-{number:03d}';folder=ROOT/'docs/evidence'/task;folder.mkdir(exist_ok=True)
        current=folder/'validation.json'
        if current.exists() and not read(current.relative_to(ROOT)) .get('closure_contract') and not (folder/'validation-historical.json').exists():
            (folder/'validation-historical.json').write_bytes(current.read_bytes())
        row=rows[number]
        proof=common|{'task':task,'objectives':row[1],'requirements':row[2],'verified_scope':scope,'remaining_scope':'Ninguno para el alcance de entrega acordado. '+limits,'artifacts':artifacts,'criterion':row[6]}
        current.write_text(json.dumps(proof,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        (folder/'evidence.md').write_text(f'# {task} — cierre verificado\n\n{row[1]}; {row[2]}.\n\n{scope}\n\nLímites: {limits}\n\n[Pruebas, versiones, commits y hashes](validation.json). [Acta](../../acceptance.md).\n',encoding='utf-8')
        index[task]={'status':'terminada','proof':current.relative_to(ROOT).as_posix(),'verified_scope':scope,'remaining_scope':proof['remaining_scope'],'artifacts':artifacts}
    (ROOT/'docs/evidence/final/task-closures.json').write_text(json.dumps(index,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'result':'passed','closed_tasks':len(index),'new_provider_calls':0,'contract':'5.1.0'}))


if __name__=='__main__':
    main()
