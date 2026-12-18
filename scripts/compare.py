"""Compare same-sized RGBA captures using structural similarity and absolute differences."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from PIL import Image
from skimage.metrics import structural_similarity

parser=ArgumentParser()
parser.add_argument("reference",type=Path)
parser.add_argument("windows",type=Path,default=Path("docs/previews"),nargs="?")
args=parser.parse_args()
out=Path("captures/diffs")
out.mkdir(parents=True,exist_ok=True)
failed=False
images=list(args.windows.glob("*.png"))
if not images:
    parser.error("No PNG files")
for path in images:
    a,b=[np.array(Image.open(f).convert("RGBA")) for f in (args.reference/path.name,path)]
    if a.shape!=b.shape:
        raise ValueError(f"{path.name} size mismatch")
    scores=[structural_similarity(a[:,:,i],b[:,:,i],data_range=255) for i in range(4)]
    diff=np.abs(a.astype(int)-b)
    Image.fromarray(diff.max(axis=2).astype("uint8")).save(out/path.name)
    print(path.name,"RGBA SSIM",scores,"max delta",diff.max())
    failed |= min(scores)<.99
raise SystemExit(int(failed))

