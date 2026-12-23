"""The recoloured ooze at three sizes, beside a character, idle then crawling."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from ooze import frame
from ooze_preview import paste

W, H = 820, 370
G.W, G.H = W, H
BG = G.ground()[:H, :W].copy()
frames = []
seq = [('stand', 1, k) for k in range(24)] + [('walk', 1, k) for k in range(26)] + [('attack', 1, k) for k in range(16)]
for act, d, k in seq:
    img = G.people(BG.copy(), [(80, 240, G.BLUE, 1)])
    for x, sc in ((250, 2.0), (470, 2.5), (700, 3.0)):
        fr, gx, gy = frame(act, d, k, sc)
        img = paste(img, fr, gx, gy, x, 250)
        img = G.text(img, x - 18, 335, 'x%s' % ('%g' % sc).replace('.', ','), 1)
    frames.append(img)
G.save(frames, sys.argv[1]); print('ok')
