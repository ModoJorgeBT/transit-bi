# CI inicial — T-006

[`ci.yml`](ci.yml) configura el CI inicial para push a main o ramas ci/**, pull requests y ejecución manual. Esto permite probar una rama de CI sin modificar main ni abrir una PR. Usa Windows 2025/Python 3.14.7, igual que el lock de desarrollo validado, permisos contents:read y checkout sin persistir credenciales. Las acciones están fijadas por SHA y las herramientas externas por versión/checksum en `infra/ci/tool-versions.json`.

Pasos: política de archivos, instalación con `--require-hashes`, pip check, Ruff de src/tests/infra, unitarias sintéticas, build sin red y Gitleaks sobre historial/candidatos con control positivo. Solo se conservan JUnit y resúmenes sanitizados durante siete días. No se leen credenciales locales, no se descarga el mes TLC, no se inicia SQL ni se llama a un proveedor IA.

La prueba local de Gitleaks exporta únicamente archivos permitidos a un snapshot de caché; nunca copia `.env` ni raw/processed. El escáner funciona sin claves de licencia de una acción externa y no imprime sus salidas detalladas. Sus reportes locales se redactan al 100 %; el artefacto público solo contiene conteos.

Validación y límites: [EV-T-006](../../docs/evidence/T-006/evidence.md). El usuario autorizó publicar `ci/t006-20261201`; el [run 46750060317](https://github.com/ModoJorgeBT/transit-bi/actions/runs/46750060317) terminó verde en commit `701aeb5295ee393179ee8b1bd0bee8ef78dfcd60`. El primer run detectó que faltaba crear `.cache` en checkout limpio; se corrigió explícitamente y se repitió. JUnit real: 95 pruebas iniciales y Gitleaks aprobado con control positivo. T-007/T-008 amplían después la suite local a 141 pruebas. Los artefactos y el commit probado quedan registrados; no se fusionó la rama con main.

T-080 ampliará el pipeline con contratos, migraciones, integración SQL real, APIs y seguridad del producto cuando existan. Los fixtures IA actuales son datos para pruebas; no se presenta como implementado un adaptador simulado que todavía no existe.
