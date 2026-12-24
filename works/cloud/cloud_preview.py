"""Meta-Breath: Cloud, preview: the line breath, then the cloud's puffs
scattered over the 20-ft. area as the engine does with a spread animation."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'animate_breath')); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from bamread import read
from breath_ooze_preview import DK, GL, vvc_frame, put
F, PAL, CY, TR = read(os.environ.get('CLOUD_BAM', os.path.join(HERE, '..', '..', 'bam', 'ny#bcls.bam')))
rng = np.random.default_rng(2)


def puff_img(c, k):
    idx, gx, gy = F[CY[c][k]]
    rgba = PAL[idx].astype(np.float32) / 255; a = np.where(idx == TR, 0, np.where(PAL[idx, 3] == 0, 1, rgba[..., 3]))
    return rgba[..., :3], a, gx, gy


W, H = G.W, G.H
NY = np.array([90.0, 350.0]); C = np.array([520.0, 300.0])
ens = [C + np.array([-60, 20]), C + np.array([70, -25]), C + np.array([20, 50])]; AL = np.array([200.0, 260.0])
active = []; frames = []
BG = G.ground()
for f in range(150):
    img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1)] + [(e[0], e[1], G.RED, 1) for e in ens])
    kv = int(f * 12 / 15)
    if kv < 44:
        rgb, a, gx, gy = vvc_frame(DK, 4, kv, True, False); img = put(img, rgb, a, gx, gy, NY[0] + 8, NY[1], False)
        rgb, a, gx, gy = vvc_frame(GL, 4, kv, True, True); img = put(img, rgb, a, gx, gy, NY[0] + 8, NY[1], True)
    if 20 <= f < 135 and rng.random() < 0.45:                             # a new puff somewhere in the area
        ang = rng.uniform(0, 2 * math.pi); rr = 170 * math.sqrt(rng.uniform())
        active.append([C[0] + math.cos(ang) * rr, C[1] + math.sin(ang) * rr * 0.75, int(rng.integers(1, 6)), 0])
    active.sort(key=lambda p: p[1])
    for p in active:
        c = p[2]
        if p[3] < len(CY[c]):
            rgb, a, gx, gy = puff_img(c, p[3]); img = put(img, rgb, a, gx, gy, p[0], p[1], False)
        p[3] += 1
    active = [p for p in active if p[3] < len(CY[p[2]])]
    img = G.caption(img, 'Méta-souffle : nuage (niveau 6)')
    frames.append(np.clip(img, 0, 1))
G.save(frames, os.environ.get('CLOUD_GIF', os.path.join(HERE, 'cloud_preview.gif'))); print('ok')
