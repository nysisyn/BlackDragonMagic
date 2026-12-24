"""Write NY#BCOK / NY#BCOG from the nine directions of render_dir.py (build_v3's
palette and frame step, one layer at a time to keep memory low)."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'line_breath', 'source'))
import numpy as np
from bamlib import Bam
from build_v2 import quantize, to_frame, A_MIN, G_MIN
MOD = os.path.join(HERE, '..', '..')
for li, (key, with_alpha, name) in enumerate((('k', True), ('g', False)) and (('k', True, 'ny#bcok'), ('g', False, 'ny#bcog'))):
    layer = [pickle.load(open(f'/tmp/cone_dirs/{d}.pkl', 'rb'))[li] for d in range(9)]
    rng = np.random.default_rng(0); samples = []
    for cyc in layer:
        for c, _, _ in cyc:
            if c is None: continue
            img = c[0].astype(np.float32) / 255
            if with_alpha:
                px = img.reshape(-1, 4); px = px[px[:, 3] >= A_MIN]
                px = np.concatenate([px[:, :3] * px[:, 3:], px[:, 3:]], axis=1)
            else:
                px = img.reshape(-1, 3); px = px[px.max(axis=1) >= G_MIN]
            if len(px): samples.append(px[rng.choice(len(px), min(len(px), 1500), replace=False)])
    pal, tree = quantize(np.concatenate(samples), with_alpha)
    bam = Bam(); bam.palette = pal
    for cyc in layer:
        idx = []
        for c, cx, cy in cyc:
            idx.append(len(bam.frames))
            if c is None:
                img = np.zeros((1, 1, 4 if with_alpha else 3), np.float32); ox = oy = 0
            else:
                img = c[0].astype(np.float32) / 255; ox, oy = c[1], c[2]
            bam.frames.append(to_frame(img, cx - ox, cy - oy, tree, with_alpha))
        bam.cycles.append(idx)
    bam.save(os.path.join(MOD, 'bam', name + '.bam'))
    print('saved', name, len(bam.frames), flush=True)
    del layer, bam
