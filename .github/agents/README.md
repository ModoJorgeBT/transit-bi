# Agentes de desarrollo — TRANSIT BI

Ocho perfiles personalizados de GitHub Copilot para construir y verificar el proyecto bajo SDD. Comparten [AGENTS.md](../../AGENTS.md) y [copilot-instructions.md](../copilot-instructions.md). Las herramientas disponibles no amplían el alcance autorizado.

| Nombre en Copilot | Archivo | Responsabilidad |
| --- | --- | --- |
| Solution Architect | [architect.agent.md](architect.agent.md) | Arquitectura, interfaces, ADR y dependencias. Lectura, búsqueda y edición documental. |
| Data Engineer | [data-engineer.agent.md](data-engineer.agent.md) | Adquisición, ingesta, pipelines Python, calidad, transformación y orquestación/API de datos. |
| Database Engineer | [database-engineer.agent.md](database-engineer.agent.md) | SQL Server, scripts, migraciones, integridad, estrella y vistas. |
| BI Engineer | [bi-engineer.agent.md](bi-engineer.agent.md) | Power BI Desktop, modelo semántico, DAX, dashboards y conciliación SQL. |
| AI Engineer | [ai-engineer.agent.md](ai-engineer.agent.md) | Detección determinista, evidencia, alertas y explicaciones del LLM. |
| DevOps Engineer | [devops.agent.md](devops.agent.md) | Compose, dependencias, CI y operación local. Terraform permanece reservado fuera del MVP. |
| QA Engineer | [qa-engineer.agent.md](qa-engineer.agent.md) | Pruebas, controles negativos, trazabilidad y aceptación con evidencia real. |
| Code Reviewer | [reviewer.agent.md](reviewer.agent.md) | Revisión de código/SDD y warehouse: informe primero, propuestas después. |

El antiguo perfil `transit-bi-reviewer.agent.md`, llamado **Revisor TRANSIT BI**, se trasladó a `reviewer.agent.md`, ahora **Code Reviewer**. Conserva sus diez puntos, la actualización de criterios verificables de `plan.md` y la prohibición de implementar automáticamente sus propuestas. Solo existe una definición del revisor.

## Uso en VS Code

Abre esta carpeta de proyecto en VS Code, entra a Copilot Chat y selecciona el perfil en el selector de agentes. Indica una tarea concreta de `plan.md` y el resultado necesario. Puedes empezar con una revisión:

> Revisa el proyecto siguiendo tu perfil Code Reviewer. Lee todos los archivos requeridos y presenta primero el informe y posteriormente las propuestas. Conserva los originales y no ejecutes operaciones destructivas.

Para implementar, selecciona el especialista e indica:

> Implementa la tarea T-NNN de plan.md dentro de tu responsabilidad. Lee los documentos SDD, comprueba dependencias y evidencias, completa la salida autorizada y registra las pruebas y la trazabilidad. Si falta una decisión de negocio, presenta sus impactos antes de cambiar la regla.

Sustituye `T-NNN` por una tarea real. La selección de un agente no ejecuta tareas ni inicia el resto de perfiles. Si no aparece, comprueba la carpeta abierta y la detección del archivo en la configuración de agentes de Copilot.

## Flujo de trabajo

1. Solution Architect resuelve el diseño o las decisiones necesarias; no es obligatorio repetirlo cuando el contrato ya es suficiente.
2. El especialista implementa el trabajo autorizado y verifica su comportamiento. Data Engineer coordina pipelines; Database Engineer mantiene objetos SQL; BI Engineer consume sus contratos; AI Engineer usa las vistas/evidencias disponibles; DevOps Engineer prepara entorno y CI.
3. QA Engineer contrasta requisitos y criterios de aceptación con pruebas y evidencia independiente.
4. Code Reviewer presenta hallazgos y propuestas; las correcciones se implementan en una tarea posterior autorizada con el especialista adecuado.

La coordinación es manual y por dependencias, sin delegación ni ejecución paralela automática. Ningún perfil cambia reglas de negocio sin aprobación humana. No se pide aprobación para cada paso rutinario ya autorizado.

Estos son agentes para desarrollar el software. El agente analítico en `src/ai_agent/` será un componente del producto: solo explicará evidencia y no heredará las herramientas de desarrollo.

## Validación y trazabilidad

Esta configuración apoya OB-008, SDD-001 a SDD-005 y ARQ-009; se relaciona con la base de T-001/T-002 y la futura revisión T-085. No acredita el cierre de esas tareas ni la implementación de sus responsabilidades de producto.

Se verifican archivos, cabeceras, nombres únicos, herramientas, enlaces y preservación del prompt de revisión. La selección y ejecución efectiva en Copilot deben comprobarse en VS Code; la creación de perfiles no constituye esa prueba. Evidencia de configuración en [docs/evidence/agent-profiles/](../../docs/evidence/agent-profiles/README.md).

Formato y herramientas contrastados con la [referencia oficial de agentes personalizados de VS Code](https://code.visualstudio.com/docs/agents/reference/custom-agent-file-reference). Los perfiles usan `name`, `description`, `tools`, `user-invocable` y `disable-model-invocation`, sin fijar un modelo ni añadir servidores MCP.
