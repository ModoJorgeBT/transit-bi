# EV-T-006 — lint y CI inicial

- Fecha local: 2026-12-01. OB-008; RNF-006, PR-014, SEG-001. Dependencias T-002/T-003/T-005 verificadas.
- Implementado: workflow ci.yml, pines SHA de acciones, Gitleaks fijado/checksum, política de candidatos, control positivo de secretos y pruebas unitarias de la política.
- Deuda resuelta: 36 incidencias en nueve archivos. Formato, eliminación de un import sys sin uso y resolución explícita de imports de helpers. Sin cambios en reglas, SQL, consultas ni datos. [Equivalencia AST normalizada](legacy-equivalence.json) respecto al commit baseline; no sustituye integración SQL.
- Pruebas locales: Ruff src/tests/infra, 95 unitarias, build/pip check, actionlint y Gitleaks sin hallazgos en historial/candidatos; control positivo detectado. Comandos, herramientas, versiones y hashes en [validation.json](validation.json).
- No se sobrescriben reportes históricos de Bronze/Silver/Gold/vistas. El código reformateado tiene hashes nuevos y evidencia de equivalencia; las validaciones SQL antiguas siguen identificando sus bytes/fechas originales.
- Datos: exclusivamente fixtures sintéticos en unitarias. No se ejecutaron cargas, SQL, migraciones, API, detector, IA, DAX o notificaciones externas. El escáner revisa el historial/código local, sin enviar contenido a servicios.
- Estado: en_curso. Falta aprobación de publicación de una rama con cambios y dependencias locales no confirmadas, y ejecución verde real en GitHub con URL/commit. No se declara satisfecho el criterio de salida de T-006 ni el CI completo de T-080.
