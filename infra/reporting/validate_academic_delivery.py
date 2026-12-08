"""T-088: document structure, source fidelity, teacher coverage, formats and secret exclusion."""

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/entregables'
EVIDENCE = ROOT / 'docs/evidence/T-088'
NS = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def word_text(path):
    with zipfile.ZipFile(path) as archive:
        assert archive.testzip() is None
        root = ET.fromstring(archive.read('word/document.xml'))
        return '\n'.join(node.text or '' for node in root.findall('.//w:t', NS)), len(root.findall('.//w:tbl', NS))


def main(assignment):
    technical = (OUT / 'documento-tecnico-final.md').read_text(encoding='utf-8')
    manual = (OUT / 'manual-usuario-y-runbook.md').read_text(encoding='utf-8')
    notebook = (OUT / 'guia-presentacion-notebooklm.md').read_text(encoding='utf-8')
    checks = []

    def check(name, condition):
        checks.append({'name': name, 'passed': bool(condition)})
        assert condition, name

    check('five_phases', all('# Fase ' + str(index) + ' —' in technical for index in range(1, 6)))
    check('notebook_self_contained', technical in notebook and manual in notebook)
    check('methodologies_and_architecture', all(word.lower() in technical.lower() for word in ['SDD', 'TDD', 'MLOps', 'LLMOps', 'SQL Server', 'Docker', 'Azure', 'Mermaid']))
    check('professor_planning_coverage', all(word in technical for word in ['Stakeholders', 'KPIs', 'SMART', 'Wireframes', 'RACI', 'TCO', 'SLA', 'crisis', 'tres años']))
    check('explicit_academic_gaps', all(word in technical for word in ['tercera independiente pendiente', 'refresco desatendido pendiente', 'UAT externa pendiente']))
    check('no_fictitious_training_or_uat', 'no un modelo supervisado entrenado' in technical and 'no se afirma que esas sesiones ya ocurrieron' in technical.lower())
    check('manual_user_and_support_parts', '# Parte A' in manual and '# Parte B' in manual and '20 migraciones' in manual)
    check('presentation_fifteen_minutes', 'Total: 15:00' in notebook and '5:00 posteriores' in notebook)
    scores = [5*.2 + 5*.15 + 2*.15 + 2*.1 + 5*.25 + 4*.15,
              3*.2 + 3*.15 + 4*.15 + 4*.1 + 5*.25 + 4*.15,
              4*.2 + 3*.15 + 3*.15 + 3*.1 + 2*.25 + 1*.15]
    check('weighted_comparison_arithmetic', all(abs(a-b) < 1e-9 for a, b in zip(scores, [4.1, 3.9, 2.65], strict=True)))
    check('tco_arithmetic', 3200+5760+1600+640+1000+540+360+900 == 14000 and 14000*115//100 == 16100)
    february = json.loads((ROOT / 'docs/evidence/T-086/real-month.json').read_text(encoding='utf-8'))['run']
    check('poc_counts_reconcile', 2964624+february['received_rows'] == 5972150
          and 2963720+february['accepted_rows'] == 5970416 and 904+february['rejected_rows'] == 1734)
    check('units_and_factual_limits', all(word in technical for word in ['80.304.521,64', '79.411.248,85', '513.042', '1.283 tokens', '374 pruebas']))
    doc_info = {}
    for name in ['documento-tecnico-final', 'manual-usuario-y-runbook']:
        content, tables = word_text(OUT / (name + '.docx'))
        doc_info[name] = {'tables': tables, 'text_characters': len(content)}
        check(name + '_word_text_and_tables', len(content) > 10000 and tables >= 2)
        check(name + '_pdf_signature', (OUT / (name + '.pdf')).read_bytes().startswith(b'%PDF-'))
        if name == 'documento-tecnico-final':
            check('e7_annex_in_e4_word', 'Anexo E7' in content and 'Parte A' in content and 'Parte B' in content)
    pdf_export = json.loads((EVIDENCE / 'pdf-export.json').read_text(encoding='utf-8-sig'))
    check('pdf_renderer_success', pdf_export['result'] == 'passed' and all(doc['pages'] > 0 for doc in pdf_export['documents']))
    source_path = Path(assignment)
    assignment_text, _ = word_text(source_path)
    check('actual_teacher_document_reviewed', all(text in assignment_text for text in ['Fase 1', 'Fase 5', 'Documento técnico final', 'Manual de usuario']))
    # Compare exact known secret VALUES only, never log those values or the .env body.
    from dotenv import dotenv_values
    config = dotenv_values(ROOT / '.env')
    secrets = [value for key, value in config.items() if value and len(value) >= 8 and any(part in key for part in ['PASSWORD', 'TOKEN', 'API_KEY'])]
    check('no_known_secrets_in_sources_or_word', not any(value in technical + manual + notebook + '\n'.join(word_text(OUT / name)[0] for name in ['documento-tecnico-final.docx', 'manual-usuario-y-runbook.docx']) for value in secrets))
    check('markdown_utf8_accents', 'Pregúntale' in manual or 'Técnicas' in technical)
    statuses = list(csv.DictReader((ROOT / 'docs/task-status.csv').open(encoding='utf-8', newline='')))
    check('task_registered', any(row['task_id'] == 'T-088' for row in statuses))
    files = [OUT / name for name in ['documento-tecnico-final.md', 'manual-usuario-y-runbook.md', 'guia-presentacion-notebooklm.md',
             'documento-tecnico-final.docx', 'manual-usuario-y-runbook.docx', 'documento-tecnico-final.pdf', 'manual-usuario-y-runbook.pdf',
             'arquitectura-transit-bi.svg', 'arquitectura-transit-bi.png']]
    report = {'task': 'T-088', 'result': 'passed', 'objective': ['OB-005', 'OB-008'], 'contract': '5.3.0',
              'verified_at_utc': datetime.now(timezone.utc).isoformat(), 'command': 'python infra/reporting/validate_academic_delivery.py --assignment <supplied-docx>',
              'python': sys.version, 'base_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip(),
              'working_tree_changes': True, 'assignment_name': source_path.name, 'assignment_sha256': sha(source_path),
              'checks': checks, 'check_count': len(checks), 'word': doc_info,
              'artifacts': {p.relative_to(ROOT).as_posix(): {'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files},
              'new_service_deployments': 0, 'new_azure_calls': 0,
              'not_executed': ['No functional suites rerun for prose changes', 'No UAT claimed', 'No third source or scheduler implemented', 'No upload to NotebookLM']}
    (EVIDENCE / 'validation.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'task': 'T-088', 'result': 'passed', 'checks': len(checks), 'artifacts': len(files)}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--assignment', required=True)
    args = parser.parse_args()
    main(args.assignment)
