# ADR-0012 — API con cola SQL y detección determinista por snapshot

Estado: implementada conforme a spec.md 5.0.0. T-026/T-027, T-048–T-061; OB-001/004/006/007/008; API-001–018/020–022, AN-001–014, IA-012.

## Contexto

El warehouse ya contiene un mes publicado. Los consumidores necesitan consultar una identidad estable, encolar trabajos y auditar decisiones sin bloquear solicitudes HTTP ni modificar Bronze. La explicación del LLM pertenece a una fase posterior.

## Alternativas

- Procesar dentro de cada solicitud: mantiene conexiones abiertas y dificulta recuperación.
- Incorporar otro broker: agrega infraestructura fuera de la arquitectura local acordada.
- Usar la cola SQL existente y separar lecturas, encolado y worker: permite conservar lease, auditoría e idempotencia.

## Decisión

Se utiliza la cola SQL existente. V015 agrega un procedimiento de encolado con contexto de propietario y permisos EXECUTE limitados para la API; los endpoints no reciben SQL. Vistas específicas permiten lectura con la identidad API. El worker conserva su propia cuenta. Los tokens reader/operator se comparan en tiempo constante y existen únicamente en configuración local.

Los endpoints relacionados residen en `src/api/routes/data.py`, con esquemas, seguridad, paginación y repositorio separados. Las rutas previstas en el plan se concilian con este artefacto real; no se crean archivos vacíos para representar funcionalidades.

El detector recorre una grilla completa del mes publicado y excluye la zona -1, informando su cobertura. Usa fracciones exactas para medias, medianas, MAD y puertas de desviación; solo el score robusto utiliza doble precisión conforme al contrato. Los valores se cuantizan únicamente después de decidir. Las evaluaciones, alertas y resumen se confirman en una transacción; un fallo revierte todas sus filas y conserva la publicación.

La identidad de análisis es snapshot + hash canónico de configuración. Una alerta es única por análisis/regla/hora/zona. La evidencia determinista y los intentos de explicación se almacenan por separado. Sin proveedor habilitado se registra una plantilla explícita `origin=template`, `skipped_disabled`; no se simula una respuesta de IA.

## Consecuencias

El MVP funciona localmente sin broker ni proveedor de IA. Las alertas son retrospectivas y heurísticas, sin atribuir causas. Una nueva configuración crea otro análisis; cambiar reglas de negocio sigue requiriendo aprobación humana. La API del proveedor, presupuesto y revisión semántica corresponden a T-062–T-068.

## Verificación

`tests/integration/api/test_data_contracts.py`, `test_metric_oracle.py` y `test_analyses.py` utilizan SQL Server real. PR-015 se prueba con un fixture semántico aislado, conforme a ADR-0008; la distancia NULL continúa rechazada en Silver. Resultados y hashes: `docs/evidence/api-anomalies/`.
