# Proveedor de IA para explicaciones (T-064)

Estado: **configurado, pendiente de validación en vivo**. La llamada real al proveedor pertenece a T-068 y no se ha ejecutado.

## Selección

| Campo | Valor |
|---|---|
| `model_config_id` | `azure-foundry-gpt-4-1-mini-v1` |
| Proveedor | Azure AI Foundry, API de respuestas (`provider: azure_openai_responses`) |
| Modelo | `gpt-4.1-mini` |
| Límites | 30 s de timeout, 800 tokens de salida, 6 000 caracteres de contexto, 3 intentos, 20 explicaciones por análisis |
| Costo | USD por millón de tokens (Standard, Global): entrada 0.40, entrada en caché 0.10, salida 1.60. Fuente: tarifa capturada por el usuario; confirmar vigencia antes de presupuestar. |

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
