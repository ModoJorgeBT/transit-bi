> Registro histórico del avance inicial. El cierre posterior está en [pipeline/README.md](pipeline/README.md).

# Avance T-030 a T-047

Implementadas y probadas funciones de entrada local segura (T-030), hash de
contenido y posiciones duplicadas sin borrar filas (T-034), componentes monetarios
y predicados KPI (T-039), conciliación y frontera exacta de rechazo 5 % (T-041).

Verificación: `python -m pytest tests/unit -q` — 219 aprobadas; `python -m ruff
check src tests infra` — aprobado. Resultado y hashes en
[ingestion-quality-progress.json](ingestion-quality-progress.json).

Estas funciones todavía no acreditan persistencia SQL ni orquestación por worker.
Permanecen pendientes adquisición oficial Parquet, registro UUID/conflictos,
carga con checkpoints, normalización completa, incidencias persistidas,
compuerta transaccional y hechos de calidad/publicación. No se cierra ninguna
tarea por este avance. Las evidencias SQL históricas de las capas siguen vigentes
para su alcance; no se reejecutaron ni se modificaron datos reales.
