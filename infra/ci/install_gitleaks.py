"""Instalar CLI fijado en la caché local; sin efectos al importar."""

import hashlib
import io
import json
from pathlib import Path
import platform
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[2]


def main():
    if platform.system() != "Windows" or platform.machine().lower() not in {"amd64", "x86_64"}:
        raise SystemExit("El CI inicial usa Windows x64, igual que requirements-dev.lock")
    pin = json.loads((ROOT / "infra/ci/tool-versions.json").read_text(encoding="utf-8"))["gitleaks"]
    request = urllib.request.Request(pin["url"], headers={"User-Agent": "transit-bi-ci"})
    with urllib.request.urlopen(request, timeout=60) as response:
        payload = response.read(30_000_001)
    if len(payload) > 30_000_000 or hashlib.sha256(payload).hexdigest() != pin["sha256"]:
        raise SystemExit("Archive Gitleaks: tamaño o SHA-256 inesperado")
    output = ROOT / ".cache/tools/gitleaks"
    output.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        # Extraer solo el ejecutable esperado, sin rutas del archivo ZIP.
        binary = archive.read("gitleaks.exe")
    (output / "gitleaks.exe").write_bytes(binary)
    print(f"Gitleaks {pin['version']}: SHA-256 verificado; ejecutable local en .cache")


if __name__ == "__main__":
    main()
