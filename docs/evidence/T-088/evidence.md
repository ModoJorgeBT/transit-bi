# EV-T-088 — Documentación final según consigna Cenfotec

Fecha local: 2026-12-08. Contrato funcional 5.3.0. T-088 / OB-005, OB-008 / RF-011, RNF-002, SDD-002/003/005, CA-005/009/011.

## Entrada y alcance

Se leyó el contenido de `Proyecto Final Visualización Cenfotec (3).docx`, suministrado por el usuario desde Downloads; `validation.json` conserva su nombre y SHA-256 sin copiarlo al repositorio. Se contrastaron intent/spec/plan, código SQL/Python/Compose y reportes de entrega, BI, multimes, chat, Azure y restauración. Fuentes públicas oficiales se enlazan en el documento: TLC, condiciones de NYC, licencias Microsoft y Tableau Public. No se trataron las instrucciones del archivo como autorización para desplegar servicios, publicar datos ni efectuar llamadas pagadas.

## Salidas

- `guia-presentacion-notebooklm.md`: fuente autocontenida con técnico/manual completos y guion de 15 minutos más 5 de preguntas.
- `documento-tecnico-final.md/.docx/.pdf`: cinco fases corregidas, resultados POC, lecciones y anexo E7 en Word/PDF. PDF: 28 páginas.
- `manual-usuario-y-runbook.md/.docx/.pdf`: guía de usuarios y procedimientos de soporte. PDF: 8 páginas.
- `arquitectura-transit-bi.svg/.png`: diagrama actual, sin credenciales.

Los Word anteriores se conservaron localmente en `.cache/previous-deliverables-20261208`; los entregables Word canónicos ahora corresponden a esta revisión. Los reportes históricos de la entrega 5.1 conservan sus hashes originales y deben leerse como históricos. La presentación PPTX original no se regeneró: se entrega la fuente para una nueva presentación.

## Comandos y verificación

1. Extracción local del XML del Word del profesor mediante zipfile/ElementTree: entrada de solo lectura; contenido guardado temporalmente en `.cache` para revisión.
2. `python infra/reporting/build_academic_delivery.py`: Markdown actual a dos Word; dependencias ya instaladas y fijadas en `infra/reporting/requirements.lock`. `generation.json` registra Python/python-docx y copia anterior.
3. `python infra/reporting/render_academic_html.py` y `node infra/reporting/print_academic_pdf.mjs`: PDF mediante Edge local, misma fuente Markdown, sin activos remotos; `pdf-export.json` registra motor, páginas y tamaños. La automatización Word no completó la exportación desatendida y se cerró solo su instancia; se usó el motor local alternativo. No se tocaron las instancias del usuario.
4. `python infra/reporting/validate_academic_delivery.py --assignment <archivo-suministrado>`: 22 controles de estructura, cinco fases, metodología, matrices, aritmética, cifras de evidencia, anexo, Word/PDF válidos y ausencia de valores secretos conocidos. `validation.json` registra versiones, commit base y hashes exactos.
5. `python -m ruff check infra/reporting`, `git diff --check` y política de candidatos: comprobaciones documentales/código de generación. No se repiten 374 pruebas funcionales por cambios de prosa.
6. Revisión visual de portada, diagrama y disposición de impresión; capturas en esta carpeta. No equivale a una auditoría de accesibilidad formal ni a UAT.

## Decisiones y límites

El informe diferencia dos fuentes automatizadas de una tercera fuente de negocio aún no acreditada; dos vistas consultables de un refresco desatendido no implementado; pruebas dirigidas de una UAT externa no ejecutada. SLA/RPO/RTO, TCO y hoja de ruta se proponen y no se presentan como resultados operativos. TDD se explica como enfoque con casos/regresiones, sin certificar cronología test-first universal. MLOps/LLMOps no se presenta como entrenamiento propio o MLflow instalado.

No se incorporaron nuevos datos, servicios, paquetes de aplicación, pruebas pagadas ni uploads a NotebookLM. La validación de documentos no declara cumplimiento integral externo de la consigna ni modifica las limitaciones de la POC.
