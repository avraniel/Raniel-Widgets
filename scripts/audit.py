from pathlib import Path
import hashlib, zipfile, subprocess, json

root = Path("reference")
sha = "e7eb473551b7cc01f13bca21f34aaa41fdbef31b"
def git(*args):
    return subprocess.check_output(["git","-C",".source",*args])

manifest = {}
for path in git("ls-tree","-r","--name-only",sha).decode().splitlines():
    data = (root/path).read_bytes()
    assert data == git("show",sha+":"+path), path
    manifest[path] = hashlib.sha256(data).hexdigest()
assert len(manifest)==18
with zipfile.ZipFile(root/"split-flap-board.plasmoid") as z:
    assert z.testzip() is None
    files=[n for n in z.namelist() if not n.endswith("/")]
    assert len(files)==16
    for name in files:
        assert z.read(name)==(root/"split-flap-board"/name).read_bytes()
Path("docs/hashes.json").write_text(json.dumps(manifest,indent=2))
print("Verified 18 blobs and 16 ZIP files")
