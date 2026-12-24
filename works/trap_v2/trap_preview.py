"""Meta-Breath: Trap, preview: the new burst (left) next to the Ball's (right),
each among three enemies."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'animate_breath')); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from bamread import read
from breath_ooze_preview import vvc_frame, put
TR = read(os.environ.get('TRAP_BAM', os.path.join(MOD, 'bam', 'ny#btrpx.bam')))
BA = read(os.path.join(MOD, 'bam', 'ny#bbalx.bam'))
G.W, G.H = 1100, 520
BG = G.ground(); frames = []
C1, C2 = np.array([280.0, 290.0]), np.array([820.0, 290.0])
folks = []
for C in (C1, C2):
    folks += [(C[0] - 90, C[1] + 30, G.RED, 1), (C[0] + 80, C[1] - 40, G.RED, 1), (C[0] + 30, C[1] + 80, G.RED, 1)]
for f in range(48):
    img = G.people(BG.copy(), folks)
    k = f - 4
    if 0 <= k < len(TR[2][0]):
        rgb, a, gx, gy = vvc_frame(TR, 0, k, False, False); img = put(img, rgb, a, gx, gy, C1[0], C1[1], False)
    if 0 <= k < len(BA[2][0]):
        rgb, a, gx, gy = vvc_frame(BA, 0, k, False, False); img = put(img, rgb, a, gx, gy, C2[0], C2[1], False)
    img = G.caption(img, 'Piège (nouveau)  —  Sphère (actuelle)')
    frames.append(np.clip(img, 0, 1))
G.save(frames, os.path.join(HERE, 'trap_preview.gif')); print('ok')
