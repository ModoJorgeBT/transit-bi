# Architecture Decision Records

Cada ADR registra por qué se eligió una solución, qué alternativas se consideraron y qué consecuencias tiene. Una decisión aceptada expresa el contrato; su implementación debe acreditarse por separado con pruebas y evidencias.

| ADR | Decisión | Estado |
| --- | --- | --- |
| [0001](0001-sql-server.md) | SQL Server como motor del warehouse | Aceptada en la arquitectura de referencia |
| [0002](0002-docker-compose.md) | Docker Compose para servicios locales | Aceptada en la arquitectura de referencia |
| [0003](0003-anomalias-robustas.md) | Reglas transparentes con mediana/MAD y explicación IA separada | Aceptada como hipótesis inicial del contrato |
| [0004](0004-python-314.md) | Python 3.14 por elección del usuario y compatibilidad básica verificada | Aceptada para desarrollo; integraciones futuras pendientes |
| [0005](0005-silver-quality-no-delete.md) | Políticas Silver, precisión decimal y reproceso sin DELETE | Aceptada por solicitud del usuario; evidencia de pruebas separada |
| [0006](0006-gold-star-schema.md) | Seis dimensiones físicas y reemplazo Gold transaccional por archivo | Aceptada por solicitud del usuario; snapshots históricos pendientes |
| [0007](0007-views-and-layered-audit.md) | Vistas iniciales y auditoría complementaria por registros y agregados | Aceptada; verificar con controles negativos y datos reales |

Para una nueva decisión copiar [template.md](template.md), asignar el siguiente número y enlazar requisitos/tareas. Estados: propuesta, aceptada, rechazada o sustituida. Para reemplazar una decisión, crear otro ADR y enlazar ambos; conservar la historia de su justificación.
