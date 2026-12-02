# T-036 — verificada

Objetivos: OB-002. Requisitos: DQ-001 a DQ-004, DAT-011 a DAT-013.

Reglas temporales integradas: fecha nula, fuera de mes, duración no positiva, 86400/>86400 y cruce a febrero; no DELETE persistente.

Límite: No se generaliza la resta local a meses con cambio horario.

Criterio: Igualdad fin/inicio y más de 86 400 segundos rechazan; 86 400 pasa; viaje iniciado en enero y terminado en febrero se evalúa por inicio y duración.

Comandos, fecha, versiones, commit base y hashes en [validation.json](validation.json).
Pruebas comunes: [pipeline](../pipeline/integration.json), [mensual](../pipeline/monthly-ingestion.json), [oráculo](../pipeline/metric-oracle.json), [runtime](../pipeline/runtime.json), [readiness](../pipeline/readiness.json).
261 unitarias y 45 controles SQL aprobados; 25 controles de vistas.
Originales y Gold mensual conservados. Decisión: [ADR-0011](../../adr/0011-modular-pipeline-adoption.md).
