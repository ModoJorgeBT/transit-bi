# Proveedor de IA para explicaciones (T-064, T-065)

Estado: **adaptador implementado y validado en una llamada real autorizada (T-065)**. La respuesta de esa llamada fue rechazada por el validador de prosa por repetir un nombre de zona; el prompt `v1.txt` se ajustó después para prohibirlo. El ajuste **no** se ha verificado en vivo: hace falta otra llamada autorizada (T-068).

## Adaptador (T-065)

- `AzureResponses` en `src/ai_agent/providers.py`: envía `json_schema` estricto (`EXPLANATION_JSON_SCHEMA`, espejo de `Explanation`), la clave solo en el header `api-key`.
- Errores HTTP: 401/403 son de autenticación y no se reintentan; 429, 5xx y timeout son transitorios.
- `invoke` reintenta solo errores transitorios, hasta 3 intentos, con espera de 1 s y 2 s.
- Pruebas sin red: `tests/unit/test_ai_provider.py`, `test_ai_evidence.py` y `test_ai_validation.py` (36 pruebas).
- Evidencia: `docs/evidence/T-065/validation.json`.

## Llamadas realizadas

| Fecha | Formato | Resultado |
|---|---|---|
| Diagnóstico 1 | `json_object` | HTTP 400: el input debe contener la palabra "json". |
| Diagnóstico 2 | `json_object` | HTTP 200, pero la salida no cumplió el contrato (campos distintos). |
| Llamada autorizada (T-065) | `json_schema` estricto | HTTP 200, `completed`, 480 tokens de entrada y 234 de salida (≈ 0.00057 USD). El validador rechazó la prosa por nombre de zona. |

## Selección

| Campo | Valor |
|---|---|
| `model_config_id` | `azure-foundry-gpt-4-1-mini-v1` |
| Proveedor | Azure AI Foundry, API de respuestas (`provider: azure_openai_responses`) |
| Modelo | `gpt-4.1-mini` |
| Límites | 30 s de timeout, 800 tokens de salida, 6 000 caracteres de contexto, 3 intentos, 20 explicaciones por análisis |
| Costo | USD por millón de tokens (Standard, Global): entrada 0.40, entrada en caché 0.10, salida 1.60. Fuente: tarifa capturada por el usuario; confirmar vigencia y tipo de despliegue (Global, Data Zone o Regional) antes de presupuestar. |

Registro: `infra/docker/config/models.json`.

## Variables de entorno

Los valores reales van solo en `.env` local (ignorado por Git). `.env.example` contiene nombres sin valores.

| Variable | Uso |
|---|---|
| `AI_ENABLED` | `false` por defecto; desactiva la explicación si es `false`. |
| `AI_PROVIDER` | Proveedor; `azure_openai_responses`. |
| `AI_MODEL_CONFIG_ID` | Identificador del registro de modelos. |
| `AI_ENDPOINT` | URL del recurso de Azure AI Foundry (no es secreta, pero no se versiona). |
| `AI_API_KEY` | Clave de la API. Secreta: no se registra en logs, prompts ni evidencias. |

## Restricciones

- Si la clave falta o es inválida, la integración real queda bloqueada y se informa como tal; no se usan respuestas simuladas como si fueran del proveedor.
- La clave que se compartió en una conversación debe regenerarse en Azure antes de usarse.
- El LLM solo explica evidencia existente; no decide severidad, cifras ni anomalías (IA-003, IA-004).
