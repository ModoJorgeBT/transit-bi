"""T-088 / OB-005, OB-008: render reviewed Markdown to Word; no service, dependency or AI calls."""

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/entregables'


def clean(text):
    return re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text).replace('**', '').replace('`', '')


def build():
    # Reporting dependencies are already pinned and isolated; imports never install them.
    sys.path.insert(0, str(ROOT / '.cache/document-tools'))
    from docx import Document
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Inches, Pt, RGBColor

    technical = (OUT / 'documento-tecnico-final.md').read_text(encoding='utf-8')
    manual = (OUT / 'manual-usuario-y-runbook.md').read_text(encoding='utf-8')
    notebook = OUT / 'guia-presentacion-notebooklm.md'
    prefix = notebook.read_text(encoding='utf-8').split('\n---\n', 1)[0]
    notebook.write_text(prefix + '\n---\n\n' + technical + '\n---\n\n' + manual, encoding='utf-8')
    backup = ROOT / '.cache/previous-deliverables-20261208'
    backup.mkdir(parents=True, exist_ok=True)
    previous = {}

    def render(filename, title, subtitle, sources):
        destination = OUT / filename
        if destination.exists():
            previous[filename] = hashlib.sha256(destination.read_bytes()).hexdigest()
            if not (backup / filename).exists():
                shutil.copyfile(destination, backup / filename)
        doc = Document()
        normal = doc.styles['Normal']
        normal.font.name = 'Aptos'
        normal.font.size = Pt(10)
        normal.font.color.rgb = RGBColor.from_string('243B35')
        normal.paragraph_format.space_after = Pt(6)
        normal.paragraph_format.line_spacing = 1.08
        for name, size in [('Title', 32), ('Heading 1', 19), ('Heading 2', 14), ('Heading 3', 11)]:
            style = doc.styles[name]
            style.font.name = 'Aptos Display'
            style.font.size = Pt(size)
            style.font.color.rgb = RGBColor.from_string('19382F')
        section = doc.sections[0]
        section.top_margin = Inches(.7)
        section.bottom_margin = Inches(.65)
        section.left_margin = Inches(.75)
        section.right_margin = Inches(.75)
        section.header.paragraphs[0].text = 'TRANSIT BI  |  CENFOTEC  |  CONTRATO 5.3.0'
        section.header.paragraphs[0].style = doc.styles['Caption']
        footer = section.footer.paragraphs[0]
        footer.text = 'Entrega académica · 08/12/2026 · Página '
        field = OxmlElement('w:fldSimple')
        field.set(qn('w:instr'), 'PAGE')
        footer._p.append(field)
        doc.core_properties.title = title
        doc.core_properties.subject = subtitle
        doc.core_properties.author = 'Equipo académico Transit BI'
        doc.add_paragraph('TÉCNICAS AVANZADAS DE VISUALIZACIÓN DE DATOS', 'Subtitle')
        doc.add_heading('TRANSIT BI', 0)
        doc.add_heading(title, 1)
        doc.add_paragraph(subtitle, 'Subtitle')
        doc.add_paragraph('Cinco fases · POC verificada · Soporte y gobierno propuestos a tres años')
        doc.add_paragraph('Fecha de corte: 8 de diciembre de 2026\nModalidad: datos abiertos\nEquipo: Transit BI — responsables por rol\nTrazabilidad: T-088 / OB-005 y OB-008')
        doc.add_paragraph('Distingue capacidad implementada, evidencia histórica, propuestas y brechas académicas. No contiene credenciales ni datos individuales de viajes.')
        doc.add_page_break()
        doc.add_heading('Contenido', 1)
        entries = ['Parte A — Guía breve para usuarios finales', 'Parte B — Runbook operativo para soporte']
        if len(sources) == 2:
            entries = ['Resumen ejecutivo y revisión de consigna', 'Fase 1 — Planificación y análisis',
                       'Fase 2 — Diseño de la solución', 'Fase 3 — Plan de implementación', 'Fase 4 — Integración',
                       'Fase 5 — Soporte y operación a largo plazo', 'Resultados de la POC',
                       'Lecciones aprendidas y evidencia', 'Anexo E7 — Manual de usuario y runbook']
        for entry in entries:
            doc.add_paragraph(entry)
        doc.add_page_break()

        def text(paragraph, line):
            """Keep actual citations clickable and readable in Word/PDF."""
            current = 0
            for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', line):
                paragraph.add_run(clean(line[current:match.start()]))
                label, target = match.groups()
                if target.startswith('https://'):
                    from docx.opc.constants import RELATIONSHIP_TYPE
                    relation = paragraph.part.relate_to(target, RELATIONSHIP_TYPE.HYPERLINK, is_external=True)
                    link = OxmlElement('w:hyperlink')
                    link.set(qn('r:id'), relation)
                    run = OxmlElement('w:r')
                    props = OxmlElement('w:rPr')
                    color = OxmlElement('w:color')
                    color.set(qn('w:val'), '276B58')
                    props.append(color)
                    run.append(props)
                    item = OxmlElement('w:t')
                    item.text = label
                    run.append(item)
                    link.append(run)
                    paragraph._p.append(link)
                else:
                    paragraph.add_run(label)
                current = match.end()
            paragraph.add_run(clean(line[current:]))

        for source_index, source in enumerate(sources):
            if source_index:
                doc.add_page_break()
                doc.add_heading('Anexo E7 — Manual de usuario y runbook', 1)
            lines = source.splitlines()
            index = 1  # The first source title is already on the cover/annex heading.
            while index < len(lines):
                line = lines[index]
                index += 1
                if not line.strip():
                    continue
                if line.startswith('```'):
                    language = line[3:].strip()
                    code = []
                    while index < len(lines) and not lines[index].startswith('```'):
                        code.append(lines[index])
                        index += 1
                    index += 1
                    if language == 'mermaid':
                        doc.add_paragraph('La figura de arquitectura representa este flujo; el Markdown conserva además su definición Mermaid.', 'Caption')
                    else:
                        paragraph = doc.add_paragraph('\n'.join(code))
                        paragraph.paragraph_format.space_after = Pt(8)
                        for run in paragraph.runs:
                            run.font.name = 'Consolas'
                            run.font.size = Pt(8)
                    continue
                if line.startswith('!['):
                    picture = OUT / 'arquitectura-transit-bi.png'
                    if not picture.is_file():
                        raise FileNotFoundError('Render architecture SVG to PNG before Word generation')
                    doc.add_picture(str(picture), width=Inches(6.65))
                    doc.add_paragraph('Figura 1. Arquitectura actual: componentes locales y dependencia de inferencia Azure.', 'Caption')
                    continue
                if line.startswith('|'):
                    rows = [line]
                    while index < len(lines) and lines[index].startswith('|'):
                        rows.append(lines[index])
                        index += 1
                    cells = [[clean(item.strip()) for item in row.strip('|').split('|')] for row in rows
                             if not re.fullmatch(r'[|\s:\-]+', row)]
                    table = doc.add_table(rows=0, cols=len(cells[0]))
                    table.style = 'Light Shading Accent 1'
                    for row_index, values in enumerate(cells):
                        row = table.add_row()
                        for cell, value in zip(row.cells, values, strict=True):
                            cell.text = value
                            for paragraph in cell.paragraphs:
                                paragraph.paragraph_format.space_after = Pt(3)
                                for run in paragraph.runs:
                                    run.font.size = Pt(8 if len(cells[0]) < 8 else 7)
                        if row_index == 0:
                            repeat = OxmlElement('w:tblHeader')
                            row._tr.get_or_add_trPr().append(repeat)
                    doc.add_paragraph()
                    continue
                if line.startswith('#'):
                    level = min(len(line) - len(line.lstrip('#')), 3)
                    doc.add_heading(clean(line.lstrip('# ')), level)
                elif line.startswith('- '):
                    text(doc.add_paragraph(style='List Bullet'), line[2:])
                elif re.match(r'^\d+\. ', line):
                    text(doc.add_paragraph(style='List Number'), re.sub(r'^\d+\. ', '', line))
                else:
                    text(doc.add_paragraph(), line)
        doc.save(destination)

    render('documento-tecnico-final.docx', 'Documento técnico final', 'E4 · Cinco fases, resultados POC y lecciones aprendidas · Anexo E7 incluido', [technical, manual])
    render('manual-usuario-y-runbook.docx', 'Manual de usuario y runbook', 'E7 · Guía breve de usuarios y procedimientos de soporte', [manual])
    output = ROOT / 'docs/evidence/T-088'
    output.mkdir(parents=True, exist_ok=True)
    report = {'result': 'generated', 'command': 'python infra/reporting/build_academic_delivery.py',
              'generated_at_utc': datetime.now(timezone.utc).isoformat(), 'python': sys.version,
              'python_docx': importlib.metadata.version('python-docx'), 'previous_docx_sha256': previous,
              'backup_location': '.cache/previous-deliverables-20261208; local only',
              'source_markdown': ['documento-tecnico-final.md', 'manual-usuario-y-runbook.md', 'guia-presentacion-notebooklm.md'],
              'new_ai_calls': 0, 'external_uploads': 0}
    (output / 'generation.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'result': 'generated', 'word_documents': 2, 'notebook_source': 'self-contained', 'new_ai_calls': 0}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    build()
