# EV-T-016 ? avance parcial

- Fecha UTC de validaci?n: 2026-12-01T18:35:42.484242+00:00.
- Objetivos: OB-001, OB-002.
- Requisitos relacionados: DAT-004, DW-002, DW-003, DW-018.
- C?digo/artefactos: sql/00_database.sql; sql/01_bronze.sql; infra/docker/initialize_bronze.py.
- Identificaci?n del c?digo: hashes en [artifacts.json](../bronze/artifacts.json); sin afirmar commit.
- Verificaci?n sobre SQL Server real: [informe](../bronze/README.md), [bootstrap](../bronze/bootstrap.json), [validaci?n](../bronze/validation.json).
- Entrada: Parquet enero 2024, SHA-256 c4d59da7bbc8abaeeeb1727947ee93d9891a71acb42854bd80db1571b2030510, file_id=1.
- Resultado obtenido: 2964624 filas; 18 comprobaciones aprobadas; reingesta sin filas/ejecuciones nuevas.
- Suites PR relacionadas: PR-002/PR-004 parcialmente; no se afirma completar todos sus casos.
- Criterios relacionados: CA-001, CA-002 y CA-003 parcialmente, sin cierre de aceptaci?n.
- Estado: en_curso. Bronze del ZIP creada; cat?logo, migraciones y nombres del contrato pendientes.

Los comandos reproducibles, versiones y l?mites constan en el informe. No se registra esta evidencia como cierre de tarea ni como cumplimiento completo del contrato SDD.
