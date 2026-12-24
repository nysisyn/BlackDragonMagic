"""Meta-Breath: Spit, preview: the spray at the mouth, the jet flying to the
target, the hit (the mod's NY#BSPM and NY#BSPH, the new NY#BSPTM)."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'animate_breath')); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from bamread import read
from breath_ooze_preview import vvc_frame, put
PRO = read(os.environ.get('SPIT_BAM', os.path.join(MOD, 'bam', 'ny#bsptm.bam')))
MO = read(os.environ.get('SPIT_MOUTH', os.path.join(MOD, 'bam', 'ny#bspm.bam'))); HI = read(os.path.join(MOD, 'bam', 'ny#bsph.bam'))
NY = np.array([150.0, 300.0]); EN = np.array([600.0, 250.0]); AL = np.array([110.0, 170.0])
BG = G.ground(); frames = []
NT = 12
for f in range(60):
    img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1), (EN[0], EN[1], G.RED, 1)])
    k = f % 30
    if k < 14:
        rgb, a, gx, gy = vvc_frame(MO, 4, k, True, False); img = put(img, rgb, a, gx, gy, NY[0], NY[1], False)
    if 2 <= k < 2 + NT:
        u = (k - 1) / NT; p = NY + (EN - NY) * u
        rgb, a, gx, gy = vvc_frame(PRO, 4, k % 8, True, False); img = put(img, rgb, a, gx, gy, p[0], p[1], False)
    if 2 + NT <= k < 2 + NT + 16:
        rgb, a, gx, gy = vvc_frame(HI, 0, k - 2 - NT, False, False); img = put(img, rgb, a, gx, gy, EN[0], EN[1], False)
    img = G.caption(img, 'Méta-souffle : crachat (niveau 2)')
    frames.append(np.clip(img, 0, 1))
G.save(frames, os.path.join(HERE, 'spit_preview.gif')); print('ok')
