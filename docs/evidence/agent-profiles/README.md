# Evidencia de configuración de agentes Copilot

Fecha de configuración: 2026-12-01. Objetivo OB-008; requisitos SDD-001 a SDD-005 y ARQ-009; apoyo documental a T-001/T-002 y preparación de T-085, sin cierre de tareas.

Entrada: ocho roles solicitados por el usuario, documentos SDD 4.1.0 y perfil previo de revisión. Resultado: ocho archivos `.agent.md`, instrucciones compartidas, guía de selección manual y referencia en `plan.md`. El perfil anterior se trasladó a `reviewer.agent.md`, preservando sus diez puntos y límites de revisión.

La comprobación local con `.venv/Scripts/python.exe` inspecciona archivos UTF-8, cabeceras y campos esperados, nombres únicos, herramientas permitidas, activación manual, enlaces relativos, diez puntos del revisor y ausencia de enlaces obsoletos. No ejecuta código del warehouse ni inicia servicios. El manifiesto [validation.json](validation.json) registra comando, entorno, resultados y hashes SHA-256 de los artefactos verificados; los hashes identifican los bytes probados sin depender de un commit nuevo.

Pendiente: abrir Copilot Chat en VS Code, confirmar los ocho nombres en el selector y probar cada perfil con una tarea autorizada. La disponibilidad real de herramientas y el cumplimiento del perfil durante una sesión no se acreditan mediante esta inspección estática. Tampoco se acreditan nuevas pruebas SQL, Power BI, CI o IA por configurar estos agentes.
