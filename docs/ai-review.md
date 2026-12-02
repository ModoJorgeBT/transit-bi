# Revisión semántica de explicaciones IA (T-068)

Trazabilidad: tarea T-068, objetivo OB de IA, requisitos IA-003 y evidencia `docs/evidence/T-068/manifest.json`.

## Método

- Proveedor: Azure AI Foundry, modelo `gpt-4.1-mini`, configuración `azure-foundry-gpt-4-1-mini-v1`, prompt `v1`, salida con `json_schema` estricto.
- Fuente: explicaciones `succeeded` en `ops.AlertExplanation` de `TransitBI`, generadas desde paquetes de evidencia de alertas publicadas.
- Revisión por lectura de cada explicación contra su paquete de evidencia. Criterios: (a) el resumen solo menciona hechos presentes en el paquete; (b) no aparecen cifras, fechas, códigos ni nombres de zona en prosa; (c) las hipótesis están formuladas como posibilidades y no como causas confirmadas; (d) los límites reconocen el carácter retrospectivo y heurístico del análisis; (e) las comprobaciones recomendadas son accionables.
- La revisión la realizó el agente por lectura directa; no sustituye una validación de negocio por parte del equipo.

## Resultados por explicación

| Alerta (alert_id) | Regla / dirección / severidad | Resultado | Observaciones |
|---|---|---|---|
| 6E04F307-BE2C-4D3F-8182-FBEE10B38ACA | amount_hourly / increase / high | Aprobada | Hipótesis condicionales; sin cifras en prosa. |
| 2D7C99AE-BA05-4185-87EB-511B189A1ED2 | amount_hourly / decrease / medium | Aprobada | Menciona "clima" como hipótesis externa no verificable; está formulada como posibilidad. |
| A44EB7ED-882F-4EE9-B73D-C900C7C7060C | amount_hourly / increase / high | Aprobada | Una sola hipótesis, condicional. |
| A1AF1655-9FB3-4DBA-A793-C9F3410597D1 | demand_hourly / decrease / high | Aprobada | Hipótesis condicionales y límite de causalidad explícito. |
| E8863742-4A57-4BF7-909E-D2BFDA035862 | demand_hourly / increase / high | Aprobada | Hipótesis condicionales; el resumen no cita valores. |
| D0471CD8-3F2B-42C5-A4DE-8977088111A1 | duration_hourly / decrease / high | Aprobada | El resumen compara "mucho menor" con la referencia; coherente con 25,09 frente a 50,42 en el paquete. |
| 937048D8-2A99-4A50-9D19-ABC4F3B45076 | duration_hourly / increase / high | Aprobada | Menciona "umbrales establecidos", que figuran en el paquete (`thresholds`). |

Cobertura: 3 reglas × alza y caída (6 combinaciones), con 7 explicaciones aprobadas.

## Fallos registrados (no visibles al usuario)

Cuatro llamadas no produjeron explicación válida: tres `invalid_output` (respuesta que no cumple `Explanation`) y una `unsupported_prose_claim` (prosa que repetía el nombre de una zona sintética). Se conservan en `ops.AlertExplanation` como `failed`; el mensaje de error no se guarda y la explicación se sustituye por plantilla determinista.

## Limitaciones

- Las explicaciones son retrospectivas y heurísticas; no establecen causalidad.
- Las explicaciones reales revisadas corresponden al snapshot mensual de enero de 2024; las suites de integración separadas usan datos sintéticos. Procedencia cotejada en docs/evidence/final/ai-existing-review.json.
- El costo registrado es 0,0057 USD en 11 llamadas. Las llamadas fallidas no registran tokens, por lo que el costo real puede ser algo mayor.
- Se realizaron llamadas adicionales a las cinco autorizadas inicialmente (ver el historial de la tarea). La autorización posterior cubrió dos llamadas; el resto quedó registrado en el manifiesto.
- No se ha medido la tasa de fallos sobre un lote representativo; el intento con 11 llamadas no es una estimación estadística.
