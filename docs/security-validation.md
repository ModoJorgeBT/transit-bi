# Validación de seguridad

CI y escaneo local: historial/candidatos sin hallazgos de secretos; control positivo activo. Cuenta API/worker/Power BI separadas, puertos loopback, SQL cifrado con excepción local explícita de certificado. Tests de auth 401/403, SQL parametrizado, UUID/enums/campos extra, Idempotency-Key, límites de contexto/cuerpo/descarga y confinamiento de rutas/redirects forman parte de las suites vigentes.

El navegador mantiene el token en memoria y limpia el campo. Las explicaciones persistidas se muestran como texto escapado; los números y severidad provienen del servidor y la prosa no altera evidencia. Las verificaciones de cierre emplearon proveedor simulado o lectura de respuestas existentes: cero llamadas pagadas nuevas.

La excepción de Gitleaks es un fingerprint exacto de una clave sintética histórica en un test (commit f34fc8f, test_ai_provider.py:45). Se comprobó el marcador sintético y que no coincide con credenciales de .env. No es una exclusión de archivos/directorios ni un silenciamiento de claves reales.

Riesgo aceptado: el handoff reportó una clave Azure expuesta en chat; el usuario decidió no rotarla el 2026-12-02. No está remediada y no se reproduce aquí. El worker quedó con AI_ENABLED=false durante el cierre. Activar llamadas nuevas requiere autorización, independiente del acceso reader al dashboard.

Evidencias: `evidence/final/security.json`, `github-run.json`, `ai-budget.json`, `ai-existing-review.json`, `runtime.json` y `evidence/bi/browser.json`. No se afirma una auditoría de penetración externa ni rotación de credenciales.
