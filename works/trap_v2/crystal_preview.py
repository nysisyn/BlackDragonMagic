"""Meta-Breath: Trap, preview: the crystal thrown, waiting among the enemies,
then the whirl when it goes off."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'animate_breath')); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from bamread import read
from breath_ooze_preview import vvc_frame, put
D = os.environ.get('CRYSTAL_DIR', os.path.join(MOD, 'bam'))
CR = read(os.path.join(D, 'ny#btrps.bam')); SH = read(os.path.join(D, 'ny#btrph.bam'))
TR = read(os.path.join(MOD, 'bam', 'ny#btrpx.bam'))
NY = np.array([120.0, 330.0]); C = np.array([520.0, 280.0])
ens = [(430, 300), (600, 250), (560, 350)]
BG = G.ground(); frames = []
for f in range(80):
    pos = [(NY[0], NY[1], G.GREEN, 1)] + [(x, y, G.RED, 1) for x, y in ens]
    if f >= 30:                                          # an enemy walks onto the trap
        k = min(1.0, (f - 30) / 12); x, y = ens[0]
        pos[1] = (x + (C[0] - 18 - x) * k, y + (C[1] + 6 - y) * k, G.RED, 1)
    img = G.people(BG.copy(), pos)
    if f < 44:
        u = min(1.0, f / 12); p = NY + (C - NY) * u + np.array([0, -60 * 4 * u * (1 - u)])
        rgb, a, gx, gy = vvc_frame(SH, 0, 0, False, False); img = put(img, rgb, a, gx, gy, NY[0] + (C[0] - NY[0]) * u, NY[1] + (C[1] - NY[1]) * u, False)
        rgb, a, gx, gy = vvc_frame(CR, 0, f % 9, False, False); img = put(img, rgb, a, gx, gy, p[0], p[1] - 24, False)
    k = f - 44
    if 0 <= k < len(TR[2][0]):
        rgb, a, gx, gy = vvc_frame(TR, 0, k, False, False); img = put(img, rgb, a, gx, gy, C[0], C[1], False)
    img = G.caption(img, 'Méta-souffle : piège (niveau 3)')
    frames.append(np.clip(img, 0, 1))
G.save(frames, os.path.join(HERE, 'crystal_preview.gif')); print('ok')
