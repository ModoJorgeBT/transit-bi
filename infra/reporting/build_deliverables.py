"""T-084/T-085: regenerate editable final documents from reconciled evidence."""

from datetime import datetime, timezone
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".cache/document-tools"))
from docx import Document  # noqa: E402
from docx.shared import Inches, Pt, RGBColor  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor as PptColor  # noqa: E402
from pptx.util import Inches as PptInches, Pt as PptPt  # noqa: E402


def load(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8-sig"))


def word(path, title, subtitle, sources, *, picture=None):
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string("243B35")
    normal.paragraph_format.space_after = Pt(6)
    for style in ("Title", "Heading 1", "Heading 2", "Heading 3"):
        doc.styles[style].font.name = "Aptos Display"
        doc.styles[style].font.color.rgb = RGBColor.from_string("17342B")
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.header.paragraphs[0].text = "TRANSIT BI  /  ENTREGA ACADÉMICA  /  CONTRATO 5.1.0"
    doc.add_heading(title, 0)
    doc.add_paragraph(subtitle, "Subtitle")
    doc.add_paragraph("Fecha de corte: 2026-12-02 · HTML principal autorizado · Datos de enero de 2024")
    if picture:
        doc.add_picture(str(ROOT / picture), width=Inches(6.1))
    doc.add_page_break()
    for source in sources:
        text = source if not isinstance(source, Path) else source.read_text(encoding="utf-8-sig")
        code = False
        table_rows = []

        def flush():
            if not table_rows:
                return
            rows = [
                line.strip().strip("|").split("|")
                for line in table_rows
                if not set(line.replace("|", "").replace(" ", "").replace(":", "")) <= set("-")
            ]
            if rows:
                table = doc.add_table(rows=0, cols=len(rows[0]))
                table.style = "Light Shading Accent 1"
                for row in rows:
                    cells = table.add_row().cells
                    for cell, value in zip(cells, row, strict=True):
                        cell.text = value.strip().replace("`", "").replace("**", "")
            table_rows.clear()

        for line in text.splitlines():
            if line.startswith("|"):
                table_rows.append(line)
                continue
            flush()
            if line.startswith("```"):
                code = not code
                continue
            if not line.strip():
                continue
            clean = line.replace("**", "").replace("`", "")
            if line.startswith("#"):
                level = min(len(line) - len(line.lstrip("#")), 3)
                doc.add_heading(line.lstrip("# ").strip(), level)
            elif code:
                paragraph = doc.add_paragraph(clean)
                paragraph.paragraph_format.space_after = Pt(2)
                for run in paragraph.runs:
                    run.font.name = "Consolas"
                    run.font.size = Pt(8)
            elif line.startswith("- "):
                doc.add_paragraph(clean[2:], "List Bullet")
            else:
                doc.add_paragraph(clean)
        flush()
    section.footer.paragraphs[
        0
    ].text = "TRANSIT BI · Evidencias verificadas en docs/evidence/ · Sin credenciales ni datos originales adjuntos"
    doc.save(path)


def add_text(slide, text, x, y, w, h, size=22, color="17342B", bold=False):
    box = slide.shapes.add_textbox(PptInches(x), PptInches(y), PptInches(w), PptInches(h))
    frame = box.text_frame
    frame.word_wrap = True
    for index, line in enumerate(text.split("\n")):
        p = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        p.text = line
        p.font.name = "Aptos"
        p.font.size = PptPt(size)
        p.font.bold = bold
        p.font.color.rgb = PptColor.from_string(color)
        p.space_after = PptPt(13)
    return box


def slides(path, delivery, metrics, ci):
    deck = Presentation()
    deck.slide_width = PptInches(13.333)
    deck.slide_height = PptInches(7.5)
    specs = [
        (
            "TRANSIT BI",
            "De registros de taxi a decisiones con evidencia.\nNueva York · Enero 2024\nEntrega técnica: HTML + modelo y DAX\nContrato 5.1.0 · 2026-12-02",
            None,
        ),
        (
            "El problema y el producto",
            "Información dispersa y cálculos inconsistentes.\nUna plataforma con trazabilidad del archivo hasta el indicador.\nDos vistas: estratégica y operativa.\nOcho preguntas de negocio con respuestas y límites explícitos.",
            None,
        ),
        (
            "Arquitectura que conserva la evidencia",
            "NYC TLC → Bronze → Silver → Gold\nSQL Server + Python/FastAPI + worker\nSnapshot publicado → API → dashboards HTML\nDetector determinista → alerta → explicación separada\nDocker Compose · Flyway · GitHub Actions",
            None,
        ),
        (
            "Calidad y conciliación",
            "2.964.624 registros recibidos\n2.963.720 viajes aceptados + 904 rechazados\n869.209 filas observadas, sin duplicar causas\nBronze y Silver conservan los originales\nPublicación transaccional y recuperación verificadas",
            None,
        ),
        (
            "Visión estratégica",
            "Seis indicadores, tendencias y hora.\nOrigen, destino y rutas.\nFiltros compatibles y exportación de agregados.\nImportes elegibles: USD "
            + f"{metrics['total_amount_usd']:,.2f}"
            + "\nNo equivalen a utilidad.",
            "docs/evidence/bi/strategic-desktop.png",
        ),
        (
            "Operación y señales de revisión",
            "580.320 evaluaciones\n1.793 alertas retrospectivas\n65.485 normales; 513.042 no evaluables\nMatriz día/hora y causas de calidad\nReglas, severidad y estado de explicación",
            "docs/evidence/bi/operational-desktop.png",
        ),
        (
            "IA que interpreta, no decide",
            "Siete explicaciones reales persistidas.\nTres reglas, en alza y caída.\nHipótesis no confirmadas y comprobaciones humanas.\nCifras y severidad permanecen deterministas.\nCero llamadas nuevas para el cierre.",
            "docs/evidence/bi/real-explanation.png",
        ),
        (
            "Qué se probó",
            "330 unitarias y CI verde con SQL Server real.\nDieciocho migraciones y restauración con checksum.\nDiecisiete medidas DAX en motor nativo.\nOráculo, filtros y población vacía conciliados.\nReinicio sin pérdida de datos ni alertas.",
            None,
        ),
        (
            "Alcance y límites que importan",
            "HTML es la entrega visual principal autorizada.\nModelo, consultas M y DAX quedan versionados.\nNo se entrega un reporte PBIP nativo terminado.\nNo se infiere rentabilidad, fraude ni causalidad.\nLa clave no rotada permanece como riesgo aceptado.",
            None,
        ),
        (
            "Demostración y entrega",
            "1. Explorar indicadores y filtrar un día/zona.\n2. Revisar calidad y alertas en Operativo.\n3. Filtrar Explicación válida y abrir la evidencia.\n4. Mostrar CI, backup restaurado y acta de cierre.\n85 tareas conciliadas · 194 IDs · 11 CA acreditados con límites explícitos.",
            None,
        ),
    ]
    for index, (title, text, picture) in enumerate(specs, 1):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = PptColor.from_string("F4F6F2")
        band = slide.shapes.add_shape(1, 0, 0, deck.slide_width, PptInches(0.16))
        band.fill.solid()
        band.fill.fore_color.rgb = PptColor.from_string("CCF36B")
        band.line.fill.background()
        add_text(slide, "TRANSIT INTELLIGENCE / NYC", 0.55, 0.35, 10, 0.3, 10, "6D8274", True)
        add_text(slide, title, 0.55, 0.9, 12, 1, 31, bold=True)
        if picture:
            slide.shapes.add_picture(str(ROOT / picture), PptInches(0.55), PptInches(1.85), width=PptInches(6.7))
            add_text(slide, text, 7.65, 2, 5, 4.7, 21)
        else:
            add_text(slide, text, 0.8, 2.1, 11.7, 4.7, 25)
        add_text(slide, f"TRANSIT BI · 2026-12-02 · {index:02d}", 0.6, 7.03, 10, 0.25, 9, "7A8B7B")
    deck.save(path)


def main():
    statuses = list(csv.DictReader((ROOT / "docs/task-status.csv").open(encoding="utf-8-sig", newline="")))
    assert len(statuses) == 85 and all(row["status"] == "terminada" for row in statuses)
    acceptance = load("docs/evidence/final/acceptance.json")
    assert len(acceptance["criteria"]) == 11
    delivery = load("docs/evidence/final/delivery.json")
    metrics = load("docs/evidence/bi/refresh.json")["metrics"]["metrics"]
    ci = load("docs/evidence/final/github-run.json")
    out = ROOT / "docs/entregables"
    out.mkdir(exist_ok=True)
    backup = ROOT / ".cache/previous-deliverables"
    backup.mkdir(exist_ok=True)
    for path in out.iterdir():
        if path.is_file() and path.suffix in {".docx", ".pptx", ".md"} and not (backup / path.name).exists():
            shutil.copyfile(path, backup / path.name)
    overview = f"""# Documento técnico — Transit BI

## Propósito y alcance
Plataforma académica sobre NYC Yellow Taxi, enero de 2024, para analizar movilidad, importes registrados, calidad y anomalías. La entrega visual principal autorizada es HTML, disponible en navegador y VS Code. Se conservan modelo TMSL, consultas M y DAX; no se afirma un reporte PBIP terminado.

## Arquitectura e implementación
Fuente oficial Parquet/CSV, ingesta acotada, manifiesto SHA-256 y posición original, Bronze inmutable, Silver multicausa y Gold dimensional. SQL Server 2022, Python 3.14.7, FastAPI, worker con cola/lease, Docker Compose y dieciocho migraciones Flyway. Cuentas separadas y acceso de consumo de solo lectura.

## Datos publicados
2,964,624 recibidos = 2,963,720 aceptados + 904 rechazados; 869,209 filas distintas observadas. Total firmado conservado: USD {delivery["signed_total_usd"]}. El importe elegible del dashboard es USD {metrics["total_amount_usd"]:,.2f}: otra población, no una diferencia de conciliación. Snapshot {delivery["snapshot_id"]}; análisis {delivery["analysis_id"]}.

## Modelo y métricas
Diez tablas, catorce relaciones unidireccionales y diecisiete medidas DAX contractuales. Fecha/hora de inicio, zonas por rol y filtros de alertas compatibles. Viajes con importe, distancia/duración y propinas tienen denominadores propios. La prueba PR-015 es semántica aislada y no cambia las reglas Silver.

## Detector e interpretación
580,320 evaluaciones y 1,793 alertas, mediante demanda, importe y duración con mediana/MAD, soporte y referencia retrospectiva comparables. No evaluable no equivale a normal. La IA interpreta agregados, sin herramientas ni cambios de cifras/severidad. Siete explicaciones reales históricas cubren tres reglas en alza/caída; la revisión final no llamó al proveedor.

## Validación
330 unitarias en CI, SQL Server real desde vacío, migraciones, pruebas de 21 alertas simuladas y presupuesto 20, recuperación, backup/restore y build. Diecisiete medidas verificadas en el motor DAX nativo; filtros y refresh HTML/API conciliados; navegador de escritorio/móvil y reinicio con persistencia. El manifiesto de cada tarea identifica fuente, comando, versión, commit y hash.

## Aceptación
85 tareas conciliadas y 194 IDs con trazabilidad. Once CA acreditados para contrato 5.1, con el riesgo de credencial expresamente aceptado. El acta no inventa un PBIP ni un proveedor nuevo: registra límites, pruebas históricas reutilizadas y pruebas nuevas separadamente.
"""
    word(
        out / "documento-tecnico-final.docx",
        "TRANSIT BI",
        "Documento técnico final · Datos, arquitectura y evidencia",
        [overview, ROOT / "docs/benchmark.md", ROOT / "docs/powerbi-validation.md", ROOT / "docs/acceptance.md"],
        picture="docs/evidence/bi/strategic-desktop.png",
    )
    word(
        out / "manual-usuario-y-runbook.docx",
        "TRANSIT BI",
        "Manual de usuario y operación",
        [
            ROOT / "docs/runbook.md",
            ROOT / "docs/powerbi-environment.md",
            ROOT / "docs/security-validation.md",
            ROOT / "docs/demo.md",
        ],
    )
    slides(out / "presentacion-comite-ejecutivo.pptx", delivery, metrics, ci)
    script = """# Guion de exposición — Transit BI

Duración sugerida: 12–15 minutos. No mostrar .env, tokens, claves ni consola con secretos.

## Apertura — 1 minuto
Presentar el problema: convertir registros de taxi en información consistente y trazable. Aclarar enero de 2024 y demanda observada, no demanda total no atendida.

## Arquitectura y calidad — 2 minutos
Recorrer fuente → Bronze → Silver → Gold → API/worker → visualización. Explicar file_id/source_row, hashes y conservación de originales. Mostrar 2,964,624 = 2,963,720 + 904; diferenciar observaciones multicausa de filas distintas.

## Dashboard estratégico — 3 minutos
Abrir http://127.0.0.1:8000/ en navegador o Simple Browser de VS Code; conectar fuera de la proyección con el token reader. Mostrar KPIs y explicar importe elegible frente al firmado. Filtrar un día y ambas zonas; revisar hora, orígenes, destinos, rutas y propinas tarjeta. No llamar importes utilidad.

## Dashboard operativo e IA — 3 minutos
Volver al mes y mostrar matriz día/hora/calidad por archivo. Explicar 1,793 alertas y estados no evaluables. Elegir Explicación válida; abrir una fila y distinguir datos deterministas, hipótesis, comprobaciones y limitaciones. El texto se lee de SQL y no genera una llamada pagada.

## Evidencias y cierre — 3 minutos
Mostrar prueba DAX nativa de 17 medidas, 330 unitarias, CI SQL verde, restore/checksum y reinicio sin pérdida. Explicar que HTML es la entrega visual autorizada y que el PBIP nativo no se presenta como finalizado. Registrar el riesgo de clave no rotada como aceptado, no remediado. Cerrar con las ocho preguntas y sus limitaciones en docs/demo.md.

## Respuestas ante preguntas
- ¿Rentabilidad? No: solo importes registrados; faltan costos.
- ¿Tiempo real? No: análisis retrospectivo de un mes histórico.
- ¿La IA detecta anomalías? No: interpreta evidencia ya calculada.
- ¿Todos los viajes son elegibles para todos los KPI? No: cada indicador tiene su población.
- ¿Se puede reproducir? Sí: locks/digests/migraciones, runbook y evidencias con hashes; CI usa fixtures, no el Parquet mensual.
- ¿Se entregó un PBIP completo? No; HTML fue autorizado como principal, con modelo y DAX conservados.
"""
    (out / "guion-exposicion.md").write_text(script, encoding="utf-8")
    # Parse generated packages again, rather than certifying files by existence.
    for name in ("documento-tecnico-final.docx", "manual-usuario-y-runbook.docx"):
        assert len(Document(out / name).paragraphs) > 20
    assert len(Presentation(out / "presentacion-comite-ejecutivo.pptx").slides) == 10
    report = {
        "result": "passed",
        "verified_at_utc": datetime.now(timezone.utc).isoformat(),
        "command": "python infra/reporting/build_deliverables.py",
        "generator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "task_count": 85,
        "criteria": 11,
        "slides": 10,
        "tools_lock": "infra/reporting/requirements.lock",
        "files": [
            {
                "path": path.relative_to(ROOT).as_posix(),
                "bytes": path.stat().st_size,
                "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            }
            for path in sorted(out.iterdir())
            if path.is_file()
        ],
    }
    (ROOT / "docs/evidence/final/deliverables.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"result": "passed", "documents": 2, "slides": 10, "script": True}))


if __name__ == "__main__":
    main()
