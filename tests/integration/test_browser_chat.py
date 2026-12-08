"""Run Node's built-in CDP client; keep the reader token out of command/logs."""

import os
from pathlib import Path
import subprocess

from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[2]


def main():
    environment = dict(os.environ)
    environment["TRANSIT_BI_READER_TOKEN"] = dotenv_values(ROOT / ".env")["API_READER_TOKEN"]
    result = subprocess.run(
        ["node", "infra/bi/browser_chat.mjs"], cwd=ROOT, env=environment, capture_output=True, text=True
    )
    if result.returncode:
        # The client does not print requests, expressions, headers or token values.
        message = (result.stdout + result.stderr).replace(environment["TRANSIT_BI_READER_TOKEN"], "[REDACTED]")
        raise RuntimeError(message)
    print(result.stdout.strip())


if __name__ == "__main__":
    main()
