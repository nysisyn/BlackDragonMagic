"""Meta-Breath: Ball, preview: the sphere a third smaller (top) next to the
current one (bottom), flying slowly to the enemies, then the burst."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'animate_breath')); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from bamread import read
from breath_ooze_preview import vvc_frame, put
NEW = read(os.environ.get('BALL_BAM', os.path.join(MOD, 'bam', 'ny#bbalo.bam')))
OLD = read(os.path.join(MOD, 'bam', 'ny#bbalo.bam')) if 'BALL_BAM' in os.environ else NEW
X = read(os.path.join(MOD, 'bam', 'ny#bbalx.bam'))
G.W, G.H = 900, 640
BG = G.ground(); frames = []
rows = [(NEW, 200.0), (OLD, 500.0)]
for f in range(64):
    folks = []
    for _, y in rows:
        folks += [(110, y, G.GREEN, 1), (640, y - 30, G.RED, 1), (720, y + 20, G.RED, 1)]
    img = G.people(BG.copy(), folks)
    for bam, y in rows:
        if f < 30:
            u = f / 30; x = 130 + (680 - 130) * u
            rgb, a, gx, gy = vvc_frame(bam, 4, f % len(bam[2][4]), True, False); img = put(img, rgb, a, gx, gy, x, y, False)
        elif f - 30 < len(X[2][0]):
            rgb, a, gx, gy = vvc_frame(X, 0, f - 30, False, False); img = put(img, rgb, a, gx, gy, 680, y, False)
    img = G.caption(img, 'Sphère : nouvelle (haut)  —  actuelle (bas)')
    frames.append(np.clip(img, 0, 1))
G.save(frames, os.path.join(HERE, 'ball_preview.gif')); print('ok')
