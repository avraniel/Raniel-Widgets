import os
import subprocess
import sys
from pathlib import Path


def test_smoke_shutdown(tmp_path):
    env = dict(os.environ, TEMP=str(tmp_path), TMP=str(tmp_path))
    subprocess.run([sys.executable,"src/launch.py","--smoke"],env=env,check=True,timeout=25)
    log = (tmp_path/"RanielWidgetsSmoke/runtime.log").read_text()
    assert "Smoke check True" in log
    assert "ERROR" not in log and "WARNING" not in log, log
