# EV-T-019 ? n?cleo Gold verificado

- Objetivos: OB-001, OB-003, OB-004.
- Requisitos: DW-008, DW-009, DW-014, DW-015; spec.md 4.0.0.
- C?digo: sql/03_gold.sql original completo, helpers y verificadores identificados en [artifacts.json](../gold/artifacts.json).
- Fecha UTC: 2026-12-01T19:13:24.826139+00:00; file_id=1.
- Entrada: Silver elegible 2963720 registros; CSV oficial de 265 zonas; hashes en [bootstrap.json](../gold/bootstrap.json).
- Resultado: 2963720 hechos despu?s de dos construcciones, seis dimensiones y cero diferencias de medidas/claves con Silver.
- Pruebas: PR-004/PR-005 parcialmente; 20 verificaciones sint?ticas y 23 reales. [Informe y comandos](../gold/README.md), [pruebas](../gold/rule-tests.json), [validaci?n](../gold/validation.json).
- Criterios relacionados: CA-003/CA-004 parcialmente. No acredita toda la plataforma, migraciones, hechos complementarios ni snapshots hist?ricos.
- Estado del plan: avance verificado; quedan dependencias y formalizaciones de la tarea completa. No se declara cerrado todo el criterio de aceptaci?n por esta evidencia.
