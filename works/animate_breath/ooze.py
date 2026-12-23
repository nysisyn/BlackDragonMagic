"""The game's slime animation (MSLI: grey ramp + palette) recoloured as black
dragon acid, at the game's size or upscaled (a giant ooze)."""
import numpy as np, cv2
from PIL import Image
from bamread import read
import os
HERE = os.path.dirname(os.path.abspath(__file__))
G1 = read(os.path.join(HERE, 'game', 'mslig1.bam')); G1E = read(os.path.join(HERE, 'game', 'mslig1e.bam'))
G2 = read(os.path.join(HERE, 'game', 'mslig2.bam')); G2E = read(os.path.join(HERE, 'game', 'mslig2e.bam'))
ACT1 = {'walk': 0, 'stand': 1, 'ready': 2, 'hit': 3, 'die': 4, 'twitch': 5}; ACT2 = {'attack': 0, 'attack2': 1, 'attack3': 2}


def ramp():
    """palette index (grey level) -> black acid: black body, dark olive, acid-yellow shine"""
    x = np.linspace(0, 1, 256)
    keys = [(0.0, (0, 0, 0)), (0.55, (3, 4, 1)), (0.72, (10, 13, 4)), (0.82, (24, 28, 8)), (0.89, (90, 80, 14)), (0.93, (215, 185, 40)), (0.97, (250, 228, 100)), (1.0, (255, 248, 190))]
    out = np.zeros((256, 3))
    for c in range(3):
        out[:, c] = np.interp(x, [k[0] for k in keys], [k[1][c] for k in keys])
    return out / 255


RAMP = ramp()


def frame(action, d, k, scale=1.0, rim=True):
    """direction d 0..7 (0 S, 2 W, 4 N, 6 E), frame k: RGBA float image and its centre"""
    if action in ACT1: base, ext, a = G1, G1E, ACT1[action]
    else: base, ext, a = G2, G2E, ACT2[action]
    src = base if d <= 4 else ext
    frames, pal, cyc, tr = src
    c = cyc[a * 8 + d]
    idx, gx, gy = frames[c[k % len(c)]]
    lum = pal[idx, 0].astype(np.float32) / 255; mask = (idx != tr).astype(np.float32)
    # the palette index is the grey level of its BAM palette
    H, W = idx.shape
    if scale != 1:
        nw, nh = int(round(W * scale)), int(round(H * scale))
        lum = cv2.resize(lum * mask, (nw, nh), interpolation=cv2.INTER_CUBIC)
        m = cv2.resize(mask, (nw, nh), interpolation=cv2.INTER_LINEAR)
        lum = np.where(m > 0.02, lum / np.maximum(m, 1e-3), 0); mask = np.clip((m - 0.3) / 0.4, 0, 1).astype(np.float32)
        gx, gy = gx * scale, gy * scale
    rgb = RAMP[np.clip(lum * 255, 0, 255).astype(int)]
    if rim:                                                      # lit from inside at its edges, as the line breath
        dist = cv2.distanceTransform((mask > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
        e = np.clip(1 - dist / (2.5 * scale), 0, 1)[..., None] * 0.85
        rgb = rgb * (1 - e) + np.array([0.93, 0.8, 0.16]) * e
    return np.dstack([rgb, mask]).astype(np.float32), gx, gy


def nframes(action, d):
    if action in ACT1: base, ext, a = G1, G1E, ACT1[action]
    else: base, ext, a = G2, G2E, ACT2[action]
    return len((base if d <= 4 else ext)[2][a * 8 + d])
