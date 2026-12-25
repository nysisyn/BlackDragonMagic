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
    import masculine as M
    lying = os.path.basename(path)[4:6] in ('de', 'sl', 'gu', 'tw')
    done, rel = {}, {}
    for i, (f, gx, gy) in enumerate(frs):                       # pass 1: each frame on its own
        done[i] = transform(f, pal, H, lying=lying); rel[i] = M.LAST.get('rel')
    for cy in cyc:                                              # pass 2: a chin straying from its cycle's
        r = [rel[i] for i in cy if rel[i] is not None]
        if not r: continue
        med = int(np.median(r))
        for i in cy:
            if rel[i] is not None and abs(rel[i] - med) > 3:
                f, gx, gy = frs[i]; done[i] = transform(f, pal, H, med, lying=lying); rel[i] = med
    frames = [(done[i][0], done[i][1], frs[i][1], frs[i][2]) for i in range(len(frs))]
    name = os.path.basename(path).replace('nyhd', 'nynd')
    n = cbam.write(os.path.join(out, name), frames, cyc)
    print(name, len(frs), n, flush=True)
