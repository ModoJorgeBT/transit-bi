# Preparación Python — T-003

El proyecto mantiene Python 3.14.7. Las tres dependencias CLI de `requirements-windows-py314.lock` conservan sus versiones (PyArrow 23.0.1, PyODBC 5.5.0 y python-dotenv 1.2.4). `requirements.txt` conserva los rangos originales. `requirements-dev.lock` fija con hashes el entorno ampliado Windows; se resuelve desde pyproject usando el lock anterior como restricción.

`pyproject.toml` prepara empaquetado setuptools, dependencias de API, extras `data` y `dev`, pytest y Ruff. `src/transit_bi/` contiene solo metadatos del paquete y `src/ingestion/__init__.py` declara el módulo; ninguno acredita la implementación del pipeline. El CLI legado `src/dw.py` sigue ejecutándose desde el repositorio; no se publica un comando instalado cuya resolución de rutas no se haya adaptado.

## Verificación completada

- Usuario autorizó expresamente la descarga antes rechazada. Herramientas y dependencias instaladas solo dentro de `.venv`; el entorno limpio de prueba está anidado en `.venv/verification-t003`, sin paquetes del sistema.
- Lock generado con hashes SHA-256, descarga de wheels verificada e instalación offline con `--require-hashes` en ambos entornos. Versiones exactas y resultado de pip check en EV-T-003.
- Wheel construido sin aislamiento ni red e instalado en ambos entornos. Imports con `python -I` comprueban que se resuelve desde el entorno limpio y no desde el código fuente.
- Ruff aprobado en `src/transit_bi`, `src/ingestion`, `tests/unit` y `tests/fixtures`; 70 pruebas unitarias aprobadas también en el entorno limpio.
- La revisión más amplia de `src tests infra` detecta 36 incidencias legacy (E701/E702/E402 y un F401). Están inventariadas, sin ocultarlas con exclusiones ni alterar scripts de evidencia histórica. Es el estado histórico de T-003. Posteriormente T-006 corrigió esas 36 incidencias con equivalencia AST y aprobó Ruff src/tests/infra y 95 unitarias; CI inicial terminó después en verde (EV-T-006); T-007/T-008 amplían a 141 unitarias y agregan jsonschema al lock con las tres versiones CLI conservadas.

## Reproducción desde la raíz

```powershell
# Preparar herramientas solo en .venv; las versiones resueltas constan en el lock.
.\.venv\Scripts\python.exe -m pip --isolated install --index-url https://pypi.org/simple "pip-tools>=7.5,<8" "build>=1,<2" "setuptools>=77,<83" "wheel>=0.45,<1"
.\.venv\Scripts\python.exe -m piptools compile --extra dev --extra data --allow-unsafe --strip-extras --generate-hashes --index-url https://pypi.org/simple --no-emit-index-url --no-emit-trusted-host --cache-dir .cache/pip-tools --output-file requirements-dev.lock pyproject.toml --constraint requirements-windows-py314.lock
.\.venv\Scripts\python.exe -m pip --isolated download --require-hashes --only-binary=:all: --index-url https://pypi.org/simple --cache-dir .cache/pip --dest .cache/wheels --disable-pip-version-check -r requirements-dev.lock
.\.venv\Scripts\python.exe -m pip --isolated install --no-index --find-links .cache/wheels --require-hashes --disable-pip-version-check -r requirements-dev.lock
# Crear el entorno de verificación solo si no existe; no sobreescribir uno ajeno.
.\.venv\Scripts\python.exe -m venv .venv/verification-t003
.\.venv\verification-t003\Scripts\python.exe -m pip --isolated install --no-index --find-links .cache/wheels --require-hashes --disable-pip-version-check -r requirements-dev.lock
.\.venv\verification-t003\Scripts\python.exe -m build --wheel --no-isolation --outdir .cache/package-dist
.\.venv\Scripts\python.exe -m pip --isolated install --no-index --no-deps .cache/package-dist/transit_bi-0.1.0-py3-none-any.whl
.\.venv\verification-t003\Scripts\python.exe -m pip --isolated install --no-index --no-deps .cache/package-dist/transit_bi-0.1.0-py3-none-any.whl
.\.venv\Scripts\python.exe docs/evidence/T-003/verify_environment.py
```

Los wheels, venv, cachés, binarios y resultados temporales permanecen excluidos de Git. El script final verifica sin red los entornos ya instalados y genera evidencia T-003/T-004/T-005. No se instala nada como efecto de un import. Linux/Docker de API/worker se validará en T-013; este lock solo acredita Windows x64/Python 3.14, y no se presupone universal.

Referencias: [pip-tools](https://pip-tools.pypa.io/en/latest/), [Ruff](https://docs.astral.sh/ruff/installation/), [pytest](https://docs.pytest.org/en/stable/getting-started.html).

Actualización T-008: el extra data incorpora jsonschema fijado con hashes; los contratos se validan sin recuperar esquemas remotos. El perfil y los contratos se empaquetan como ingestion.profile/contracts, sin ejecutar red, SQL ni instalaciones al importar.
