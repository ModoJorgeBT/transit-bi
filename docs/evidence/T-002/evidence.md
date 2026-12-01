# EV-T-002 — repositorio y exclusiones

- OB-008; ARQ-009, RNF-001 y SEG-001. Dependencia: T-001.
- Decisión humana: conservar ModoJorgeBT/transit-bi privado; remoto ya configurado. Consulta GitHub CLI real: PRIVATE, rama main. No se cambia visibilidad ni se ejecuta push/merge.
- Entrega: estructura existente, `.gitignore`, `.dockerignore`, plantilla de PR con IDs y `docs/repository.md`.
- Comando: `.\.venv\Scripts\python.exe docs/evidence/T-002/validate_repository.py`.
- Esperado: exclusiones efectivas, sin datos/secretos prohibidos seguidos, remoto sin tokens, originales intactos y entregables presentes.
- Resultado: aprobado en [validation.json](validation.json), con fecha UTC, hashes de artefactos y originales. Python 3.14.7 y python-dotenv 1.2.4.
- Alcance: árbol actual y auditoría acotada de texto seguido. No certifica todo el historial ni archivos binarios grandes; CI/escáner completo pertenecen a T-006/T-079/T-080.
- Estado: terminada una vez registrada la evidencia de cierre T-001 y actualizados matriz/registro. No cierra requisitos globales de seguridad ni CA-010.
