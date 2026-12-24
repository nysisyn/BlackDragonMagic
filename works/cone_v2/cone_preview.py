"""Preview of the remade Breath Cone (conejet.py), facing east (the west
direction mirrored, as in the game), at the game's speed (12 frames a second)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
B = np.load('/tmp/cone_b.npy'); GL = np.load('/tmp/cone_g.npy'); CX, CY = 498, 475
B = B[:, :, ::-1]; GL = GL[:, :, ::-1]; CX = B.shape[2] - CX              # mirrored: east
G.W, G.H = 820, 680; W, H = G.W, G.H
NY = np.array([120.0, 360.0]); ens = [np.array(p, float) for p in ((360, 290), (440, 400), (300, 470), (520, 330))]
AL = np.array([90.0, 160.0])
BG = G.ground(); frames = []
for f in range(int(44 * 15 / 12) + 12):
    img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1)] + [(e[0], e[1], G.RED, 1) for e in ens])
    k = int(f * 12 / 15)
    if k < 44:
        b, g = B[k], GL[k]
        x0, y0 = int(NY[0] - CX), int(NY[1] - CY); h, w = b.shape[:2]
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
        sb = b[ya - y0:yb - y0, xa - x0:xb - x0]; sg = g[ya - y0:yb - y0, xa - x0:xb - x0]
        img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - sb[..., 3:]) + sb[..., :3]
        img[ya:yb, xa:xb] += sg
    img = G.caption(img, 'Méta-souffle : cône (nouveau)')
    frames.append(np.clip(img, 0, 1))
G.save(frames, os.path.join(HERE, 'cone_preview.gif')); print('ok')
