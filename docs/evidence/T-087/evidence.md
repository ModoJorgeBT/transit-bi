# EV-T-087 — Asistente Azure integrado en HTML

Fecha local: 2026-12-08. Contrato 5.3.0. T-087 / OB-004, OB-007, OB-008 / CHAT-001 a CHAT-005, RNF-001/006/007, SEG-001.

## Resultado

Chat habilitado en API/worker Docker, accesible desde **Asistente IA ↓** en el dashboard. Usa snapshot/filtros aplicados, consultas parametrizadas, cola persistente e idempotencia. Azure selecciona IDs de hechos; el servidor presenta sus cifras/textos originales con fuentes y límites. Activación independiente de las explicaciones masivas. Una llamada como máximo por trabajo, sin reintento automático una vez reservado el proveedor. Presupuesto global: 20 preguntas nuevas por día UTC. V020 es aditiva; API no obtiene permiso de actualización de resultados ni credenciales Azure.

## Verificaciones ejecutadas

| Comando | Entrada | Resultado |
| --- | --- | --- |
| `python -m pytest tests/unit -q --basetemp=.cache/pytest-chat-final2 --junitxml=.cache/chat-unit.xml` | Datos sintéticos, sin red Azure | 374 aprobadas; 24 del chat. `unit.json` registra versión y hash del JUnit. |
| `python -m ruff check src tests infra` | Código actual | Aprobado. |
| `python infra/ci/check_repository.py` | Seguidos y nuevos no ignorados | Sin archivos prohibidos. |
| `python tests/integration/test_data_chat.py` | Base nueva SQL Server, enero/febrero sintéticos y selector explícitamente sintético | 26 controles: API/worker reales, aislamiento, evidencia, persistencia, presupuesto concurrente, idempotencia, recuperación, permisos y lease. `integration.json`. |
| `python infra/bi/deploy_chat.py` | Datos publicados existentes; imágenes locales | 20 migraciones, API ready, worker/configuración presentes. Enero 2.963.720 y febrero 3.006.696 hechos conservan sus snapshots. Sin llamada Azure durante despliegue. `runtime.json`. |
| `python tests/integration/test_browser_chat.py` | Edge real y API real; respuesta de prueba interceptada solo en navegador | 11 controles: conexión, filtros aplicados, fuentes, escape HTML, reutilización, limpiar historial y móvil sin desbordamiento. `browser.json`, capturas desktop/mobile. No inserta trabajos ni consume Azure. |
| `python docs/evidence/T-001/validate_sdd.py` | intent/spec/plan actuales | 199 IDs, 87 tareas, ocho objetivos y grafo sin ciclos. `sdd.json`; evidencia histórica T-086 conservada. |
| `python infra/bi/verify_chat_live.py --resume-before-provider` | Una pregunta y paquete concreto autorizados por usuario | Azure real: selección correcta de `metric.accepted_trips`, 2.963.720 viajes de enero. 1.283 tokens de entrada, 18 de salida. Reenvío reutiliza el trabajo. `live.json`. |

Los paquetes de ambos meses reales caben dentro de 6000 caracteres, incluyendo margen para pregunta de 500 caracteres: `contexts.json`.

## Prueba Azure y corrección del contenedor

El usuario autorizó una consulta y luego autorizó explícitamente el paquete concreto `azure-payload-review.json` solicitado por revisión automática. Son 34 hechos agregados de NYC TLC, zonas públicas, período y IDs de snapshot/análisis; sin viajes individuales ni credenciales. La primera ejecución falló antes de reservar/contactar al proveedor: la instalación Python del contenedor resolvía mal la ruta del registro de modelos. Se añadió `AI_MODELS_PATH` explícito en worker, una prueba de regresión y manejo de configuración ausente. Se reanudó exclusivamente el mismo trabajo fallido bajo guardas que exigen ausencia de reserva y de resultado. Solo entonces se efectuó la única llamada Azure. No hubo reintentos del proveedor ni otra pregunta.

## Versiones y trazabilidad

`validation.json` y `unit.json` registran Python, commit base, hashes de archivos actuales y reportes. `runtime.json` identifica imágenes exactas y snapshots antes/después. El cambio está en el árbol de trabajo; no se atribuye a un commit nuevo ni a una ejecución CI remota. CI incorpora la suite SQL del chat sin llamadas externas.

## Límites

Cada pregunta es independiente y usa un solo snapshot. No cubre comparaciones entre meses, causas, predicción, herramientas externas ni SQL arbitrario. Rankings acotados al volumen; calidad de archivo no responde a filtros y alertas no responden a destino, visibles en los hechos. Un resultado real verifica conectividad y selección de ese hecho, no precisión semántica general ni resistencia estadística a instrucciones maliciosas. Deshabilitar IA o fallar el proveedor mantiene los dashboards disponibles. Los entregables binarios históricos no fueron regenerados por esta ampliación.
