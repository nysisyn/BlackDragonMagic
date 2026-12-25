"""Builds the half black dragon variant of Nysi: every NYHD BAM through
masculine.transform, written to <out>/nyndXX.bam (resref NYND).
python3 build.py <out dir>"""
import sys, os, glob
sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '../mantidrake'); sys.path.insert(0, '.')
import bamread, cbam, numpy as np
from masculine import transform, hsv_pal
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
for path in sorted(glob.glob('../../bam/nyhd*.bam')):
    frs, pal, cyc, tr = bamread.read(path); H = hsv_pal(pal)
    frames = []
    for f, gx, gy in frs:
        img, sh = transform(f, pal, H)
        frames.append((img, sh, gx, gy))
    name = os.path.basename(path).replace('nyhd', 'nynd')
    n = cbam.write(os.path.join(out, name), frames, cyc)
    print(name, len(frs), n, flush=True)
