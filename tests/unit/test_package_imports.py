"""T-003: smoke de importación sin dependencias o servicios implícitos."""

import os
from pathlib import Path
import subprocess
import sys
import unittest


class PackageImportTests(unittest.TestCase):
    def test_imports_do_not_read_env_or_open_network(self):
        root = Path(__file__).resolve().parents[2]
        program = """
import builtins
import socket
from pathlib import Path
real_open = builtins.open
def guarded_open(file, *args, **kwargs):
    if isinstance(file, (str, bytes)) and str(file).endswith('.env'):
        raise AssertionError('unexpected local secret access')
    return real_open(file, *args, **kwargs)
def denied(*args, **kwargs):
    raise AssertionError('unexpected network or local configuration access')
builtins.open = guarded_open
socket.create_connection = denied
socket.socket.connect = denied
Path.read_text = denied
import transit_bi
import ingestion
assert transit_bi.__version__
"""
        env = dict(os.environ, PYTHONPATH=str(root / "src"))
        result = subprocess.run([sys.executable, "-c", program], env=env, capture_output=True, text=True, check=False)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
