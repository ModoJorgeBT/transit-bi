"""T-088: deterministic local print HTML from the same reviewed Markdown as Word."""

from html import escape
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'docs/entregables'
CACHE = ROOT / '.cache/document-render'


def inline(text):
    text = escape(text)
    text = re.sub(r'\[([^\]]+)\]\((https://[^)]+)\)', r'<a href="\2">\1</a>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'`([^`]+)`', r'<code>\1</code>', text)


def convert(source):
    lines = source.splitlines()
    result = []
    index = 1
    while index < len(lines):
        line = lines[index]
        index += 1
        if not line.strip():
            continue
        if line.startswith('```'):
            language = line[3:].strip()
            block = []
            while index < len(lines) and not lines[index].startswith('```'):
                block.append(lines[index])
                index += 1
            index += 1
            if language != 'mermaid':
                result.append('<pre>' + escape('\n'.join(block)) + '</pre>')
            continue
        if line.startswith('!['):
            svg = (OUT / 'arquitectura-transit-bi.svg').read_text(encoding='utf-8')
            result.append('<figure>' + svg + '<figcaption>Arquitectura actual de la POC local y Azure.</figcaption></figure>')
            continue
        if line.startswith('|'):
            rows = [line]
            while index < len(lines) and lines[index].startswith('|'):
                rows.append(lines[index])
                index += 1
            cells = [[inline(cell.strip()) for cell in row.strip('|').split('|')] for row in rows
                     if not re.fullmatch(r'[|\s:\-]+', row)]
            result.append('<table><thead><tr>' + ''.join('<th>' + cell + '</th>' for cell in cells[0]) + '</tr></thead><tbody>')
            for row in cells[1:]:
                result.append('<tr>' + ''.join('<td>' + cell + '</td>' for cell in row) + '</tr>')
            result.append('</tbody></table>')
            continue
        if line.startswith('#'):
            level = min(len(line) - len(line.lstrip('#')), 3)
            result.append(f'<h{level}>' + inline(line.lstrip('# ')) + f'</h{level}>')
        elif line.startswith('- ') or re.match(r'^\d+\. ', line):
            result.append('<p class="list">' + inline(line) + '</p>')
        else:
            result.append('<p>' + inline(line) + '</p>')
    return '\n'.join(result)


def main():
    CACHE.mkdir(parents=True, exist_ok=True)
    css = '''@page{size:A4;margin:19mm 17mm 19mm}*{box-sizing:border-box}body{font:10pt/1.45 'Segoe UI',Arial,sans-serif;color:#243b35;margin:0}h1,h2,h3{color:#19382f;break-after:avoid;line-height:1.2}h1{font-size:20pt;border-bottom:2px solid #ccf36b;padding-bottom:8px;margin-top:25px}h2{font-size:14pt;margin-top:20px}h3{font-size:11pt}p{margin:7px 0;orphans:3;widows:3}a{color:#276b58;text-decoration:none}code,pre{font-family:Consolas,monospace;font-size:8pt;overflow-wrap:anywhere}pre{white-space:pre-wrap;background:#f3f6ef;padding:10px;border:1px solid #dbe5d5;break-inside:avoid}table{width:100%;border-collapse:collapse;font-size:8pt;margin:12px 0 16px;table-layout:fixed;overflow-wrap:anywhere}thead{display:table-header-group}th{background:#e7efdd;color:#19382f;text-align:left}th,td{border:1px solid #d7dfd3;padding:6px;vertical-align:top}tr{break-inside:avoid}figure{margin:15px 0;break-inside:avoid}svg{width:100%;height:auto}figcaption{font-size:8pt;color:#61766a;margin-top:5px}.list{padding-left:14px}.cover{break-after:page;padding-top:65px;min-height:700px}.brand{font-size:35pt;font-weight:700;letter-spacing:-1px;color:#19382f}.tag{font-size:9pt;letter-spacing:2px;color:#6a7f70}.cover h1{font-size:26pt;border:0}.cover .band{height:10px;background:#ccf36b;margin-bottom:40px}.cover .meta{margin-top:35px;color:#61766a}.annex{break-before:page}.toc{break-after:page}.toc p{font-size:11pt;padding:6px 0;border-bottom:1px solid #e1e7dc}@media screen{body{max-width:790px;padding:40px;margin:auto;background:#fff}html{background:#edf1e8}}'''
    technical = (OUT / 'documento-tecnico-final.md').read_text(encoding='utf-8')
    manual = (OUT / 'manual-usuario-y-runbook.md').read_text(encoding='utf-8')
    for name, title, subtitle, sources in [
        ('documento-tecnico-final', 'Documento técnico final', 'E4 · Cinco fases, resultados de la POC y lecciones aprendidas · E7 incluido', [technical, manual]),
        ('manual-usuario-y-runbook', 'Manual de usuario y runbook', 'E7 · Guía breve para usuarios y procedimientos operativos de soporte', [manual])]:
        cover = '<section class="cover"><div class="band"></div><p class="tag">CENFOTEC · VISUALIZACIÓN DE DATOS</p><div class="brand">TRANSIT BI</div><h1>' + title + '</h1><p>' + subtitle + '</p><p class="meta">8 de diciembre de 2026<br>Contrato 5.3.0 · T-088<br>Modalidad: datos abiertos<br>Equipo académico Transit BI</p><p class="meta">Distingue implementación, evidencia, propuestas y brechas.<br>Sin credenciales ni datos individuales de viajes.</p></section>'
        toc = '<section class="toc"><h1>Contenido</h1>'
        if len(sources) == 2:
            for label in ['Resumen ejecutivo y revisión de consigna', 'Fase 1 — Planificación y análisis', 'Fase 2 — Diseño de la solución', 'Fase 3 — Plan de implementación', 'Fase 4 — Integración', 'Fase 5 — Soporte y operación a largo plazo', 'Resultados de la POC y lecciones aprendidas', 'Evidencias, referencias y brechas', 'Anexo E7 — Manual de usuario y runbook']:
                toc += '<p>' + escape(label) + '</p>'
        else:
            toc += '<p>Parte A — Guía breve para usuarios finales</p><p>Parte B — Runbook operativo para soporte</p>'
        toc += '</section>'
        body = cover + toc
        for index, source in enumerate(sources):
            if index:
                body += '<h1 class="annex">Anexo E7 — Manual de usuario y runbook</h1>'
            body += convert(source)
        html = '<!doctype html><html lang="es"><meta charset="utf-8"><title>TRANSIT BI · ' + title + '</title><style>' + css + '</style><body>' + body + '</body></html>'
        (CACHE / (name + '.html')).write_text(html, encoding='utf-8')
    print('Two local print HTML documents generated; no external requests.')


if __name__ == '__main__':
    main()
