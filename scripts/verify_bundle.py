"""Check the archive in isolation on the current Windows profile."""
from pathlib import Path
import hashlib
import json
import os
import subprocess
import tempfile
import zipfile

import sys
archive = Path(sys.argv[1] if len(sys.argv)>1 else "dist")/"RanielWidgets.zip"
with archive.open("rb") as stream:
    digest = hashlib.file_digest(stream,"sha256").hexdigest()
assert digest == archive.with_suffix(".zip.sha256").read_text().split()[0]
print("SHA256",digest)

with tempfile.TemporaryDirectory(prefix="RanielBundle-") as directory:
    root = Path(directory)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        z.extractall(root)
    bundle = root/"RanielWidgets"
    assets = bundle/"_internal/raniel_widgets/widgets"
    source = Path("src/raniel_widgets/widgets/split_flap_board")
    expected = {p.relative_to(source) for pattern in ("ui/*.qml","manifest.json","fonts/*.ttf","fonts/*-OFL.txt") for p in source.glob(pattern)}
    packaged = assets/"split_flap_board"
    assert {p.relative_to(packaged) for p in packaged.rglob("*") if p.is_file()} == expected
    for name in expected:
        assert (source/name).read_bytes() == (packaged/name).read_bytes()
    assert (bundle/"licenses/LGPL-3.0-only.txt").is_file()
    assert (bundle/"README.md").read_bytes()==Path("README.md").read_bytes()
    print("CRC, Windows assets, notices and README verified")
    env = os.environ.copy()
    for key in ("PYTHONHOME","PYTHONPATH","QML_IMPORT_PATH","QML2_IMPORT_PATH","QT_PLUGIN_PATH","VIRTUAL_ENV"):
        env.pop(key,None)
    system = Path(env["SYSTEMROOT"])
    env.update(TEMP=directory,TMP=directory,PATH=os.pathsep.join(map(str,[system/"System32",system])))
    smoke = root/"RanielWidgetsSmoke"
    smoke.mkdir()
    (smoke/"settings.json").write_text(json.dumps(dict(version=1,appearance=dict(colorTheme=3),host={})))
    startup = subprocess.STARTUPINFO()
    startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW
    startup.wShowWindow = 0
    subprocess.run([bundle/"RanielWidgets.exe","--smoke"],cwd=root,env=env,
                   startupinfo=startup,check=True,timeout=30)
    log=(smoke/"runtime.log").read_text()
    print(log)
    assert "Smoke check True" in log
    assert "ERROR" not in log and "WARNING" not in log
    assert json.loads((smoke/"settings.json").read_text())["appearance"]["colorTheme"]==3
    print("Extracted app and settings passed with isolated temp directory and system-only PATH")

