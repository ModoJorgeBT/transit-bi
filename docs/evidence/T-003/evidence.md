# EV-T-003 — entorno Python de desarrollo verificado

- OB-008; ARQ-002, SDD-005, DEC-002. Dependencia T-002.
- Entrega: pyproject, lock completo con hashes, paquete wheel y configuración pytest/Ruff. Se conservan las tres versiones verificadas del CLI. Dependencias instaladas solo en `.venv` y en su entorno limpio anidado, sin instalación global.
- Usuario autorizó explícitamente continuar tras el rechazo inicial. La evidencia anterior queda en validation-before-authorization.json; no se eludió el rechazo mientras estuvo vigente.
- Comandos de descarga/instalación/build en [development.md](../../development.md). Verificación reproducible sin red: `.\.venv\Scripts\python.exe docs/evidence/T-003/verify_environment.py`.
- Resultado esperado/obtenido: versiones del lock coinciden en ambos entornos; pip check sin conflictos; wheel instalado e imports aislados desde el entorno limpio; Ruff del código nuevo aprobado; 70 unitarias aprobadas. Versiones, comandos, hashes y alcance en [validation.json](validation.json).
- Alcance de lint: paquetes nuevos y unitarias/fixtures. La revisión amplia detecta 36 incidencias legacy, registradas para T-006; no se declara aprobado el lint global ni CI. No se cambian fuentes de las pruebas históricas para ocultar esos hallazgos.
- Estado: terminada para empaquetado y herramientas Windows/Python 3.14. Linux/ODBC en imagen API/worker corresponde a T-013; no se acredita ejecución SQL, API, IA, DAX ni aceptación del MVP.
