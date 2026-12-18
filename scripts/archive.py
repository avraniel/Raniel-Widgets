from pathlib import Path
import hashlib,zipfile
import sys
folder=Path(sys.argv[1] if len(sys.argv)>1 else "dist")/"RanielWidgets"
archive=folder.with_suffix(".zip")
with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for path in sorted(folder.rglob("*")):
        if path.is_file():
            z.write(path,path.relative_to(folder.parent))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
with archive.open("rb") as f:
    digest=hashlib.file_digest(f,"sha256").hexdigest()
archive.with_suffix(".zip.sha256").write_text(digest+"  "+archive.name+"\n")
print(digest)
