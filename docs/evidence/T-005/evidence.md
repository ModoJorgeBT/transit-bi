# EV-T-005 — generadores de fixtures sintéticos

- Fecha local: 2026-12-01. OB-002, OB-004, OB-006; PR-001 a PR-003, PR-007 a PR-010 y PR-015. Dependencia: T-003.
- Artefactos: tests/fixtures/builders.py y README, tests/unit/test_fixture_builders.py; versiones exactas en requirements-dev.lock.
- Comando reproducible: `.\.venv\Scripts\python.exe docs/evidence/T-003/verify_environment.py`; ejecuta pytest tests/unit desde el entorno limpio y registra fecha UTC, versiones y hashes. Para ver solo fixtures: `.\.venv\Scripts\python.exe -m pytest tests/unit/test_fixture_builders.py`.
- Entrada: viajes/zonas/series completamente sintéticos; ninguna fila copiada del Parquet original. El esquema usa los tipos físicos documentados, sin lectura del raw por los generadores.
- Esperado/obtenido: entradas pequeñas, deterministas, independientes y con casos límite; cuatro tuplas exactas de PR-015 y denominadores; series de tres reglas y casos adversos; escritores sin sobrescritura ni acceso a raw. 70 pruebas aprobadas incluyendo el smoke de empaquetado. Detalle en [validation.json](validation.json).
- Estado: terminada para la generación/verificación de fixtures. Esto no cierra las suites PR referenciadas: los controles SQL, API, DAX, detector, reanálisis/proveedor IA y CI se implementarán/probarán en sus tareas. El oráculo es semántico aislado; DQ-005 conserva rechazo de distancia NULL.
