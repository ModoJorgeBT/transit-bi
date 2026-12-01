# Fixtures sintéticos — T-005

OB-002, OB-004, OB-006; PR-001 a PR-003, PR-007 a PR-010 y PR-015. Generadores en [builders.py](builders.py); verificación en [test_fixture_builders.py](../unit/test_fixture_builders.py).

| Generador | Entrada producida / propósito |
| --- | --- |
| yellow_trip / yellow_schema / yellow_table | Viaje de enero con 19 columnas y tipos físicos del perfil local, sin leer originales; tablas pequeñas con filas independientes |
| schema_cases | Válido, columna obligatoria/opcional ausente, extra, tipo incompatible, código integral/fraccionario/NULL/NaN/infinito/overflow y archivo vacío |
| quality_cases | Fechas, frontera 24 horas, cruce a febrero, NULL/negativos/cero de distancia, dinero, pasajeros 6/7, códigos/zonas, tolerancia 0,02 y causas simultáneas |
| duplicate_rows | Dos filas de contenido igual en posiciones distintas, conservadas; entradas para record_hash/idempotencia |
| quality_gate_rows | 1 rechazo de 20 (5 %) y 2 de 20 (>5 %), sin ejecutar la compuerta |
| semantic_oracle | Cuatro tuplas exactas de PR-015: prueba semántica aislada conforme ADR-0008; no pasa por Silver |
| anomaly_cases | Series para tres reglas, normales/anómalas/no evaluables, MAD cero/positivo, referencias 5/6, soporte 29/30, caída a cero, zona -1 y referencia cero |
| zone_rows / write_zone_csv | Dos zonas ficticias, ID duplicado y columna ausente |
| ai_failure_cases | Datos de errores/respuestas adversas para futuro proveedor simulado, sin conexiones |
| write_synthetic_parquet | Parquet determinista bajo la versión fijada de PyArrow; creación exclusiva sin sobrescribir |

Los nombres de zonas son ficticios y no se copian filas TLC. Las fábricas no leen `.env`, no usan red/SQL ni escriben al importar. Los escritores requieren un directorio explícito, rechazan `data/raw`, traversal y archivos existentes; las pruebas usan temporales. Bytes idénticos se garantizan para mismas entradas y versión de PyArrow, no entre versiones de librerías distintas.

`expected_rules_at_least` identifica causas mínimas que el caso pretende probar; puede haber otras observaciones simultáneas. `expected_general_contract` describe el contrato general, no promete que el CLI legado ya acepte columnas opcionales ausentes o códigos no representables por ODBC. Las series ya contienen referencias comparables; no implementan selección de buckets, publicación o detección.

El resultado de PR-015 es 4 viajes, 2 con importe, USD 30, promedio USD 15, distancia 5/3 millas, duración 25 minutos y USD 5/milla. Su fila con distancia NULL solo pertenece al modelo de prueba semántico; DQ-005 sigue rechazándola en el pipeline.

Ejecutar desde la raíz: `.\.venv\Scripts\python.exe -m pytest tests/unit/test_fixture_builders.py`. Esto valida los generadores y sus entradas/expectativas. No acredita ejecución de reglas SQL, detector, API, DAX, proveedor IA ni suites PR completas. Las pruebas existentes de capas permanecen independientes con sus evidencias históricas; su adaptación progresiva se hará al implementar las tareas correspondientes, sin alterar retroactivamente sus hashes.
