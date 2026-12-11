"""Meta-Breath: Rain's opening (2026-12-11): an orb of green and black acid
rises from the target point, swells, then bursts high above it, its drops
scattering outward and starting to fall. orb() -> (black, glow) frames,
W x H, the ground point at (GX, GY)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'line_breath', 'source'))
from stream import _stamp, GREEN, HOT, DARK, DKGREEN

W, H, GX, GY = 520, 360, 260, 330
SS = 2
RISE, BURST = 14, 12
TOP = 220                                   # burst height (px)


def orb(seed=4, top=None):
    TOP_ = TOP if top is None else top
    rnd = np.random.default_rng(seed)
    shards = [dict(a=rnd.uniform(0, 2 * math.pi), v=rnd.uniform(6, 19), up=rnd.uniform(-1, 4), r=rnd.uniform(1.6, 3.2),
                   black=rnd.random() < 0.4) for _ in range(90)]
    blacks, glows = [], []
    for t in range(RISE + BURST):
        cb = np.zeros((H * SS, W * SS, 4), np.float32)
        cg = np.zeros((H * SS, W * SS, 3), np.float32)
        if t < RISE:
            k = t / (RISE - 1)
            z = TOP_ * (1 - (1 - k) ** 2)                       # slows as it rises
            r = (9 + 11 * k) * (1 + 0.06 * math.sin(t * 1.9))
            x, y = GX * SS, (GY - z) * SS
            for j in range(1, 6):                              # dripping trail
                _stamp(cb, x + math.sin(t + j) * 2 * SS, y + j * 7 * SS, (r * (0.5 - j * 0.07)) * SS, DARK, 0.7 * (1 - j / 6), False, hard=True)
            _stamp(cb, x, y, r * 1.5 * SS, DKGREEN, 0.35, False)                       # haze
            _stamp(cb, x, y, r * 1.15 * SS, DARK, 0.95, False, hard=True)              # black skin
            _stamp(cg, x, y, r * 0.85 * SS, GREEN, 0.85, True, hard=True)              # green acid
            for j in range(3):                                                         # black swirls
                a = t * 0.8 + j * 2.1
                _stamp(cg, x + math.cos(a) * r * 0.45 * SS, y + math.sin(a) * r * 0.35 * SS, r * 0.3 * SS, -GREEN * 0.7, 0.9, True, hard=True)
            _stamp(cg, x - r * 0.35 * SS, y - r * 0.35 * SS, r * 0.25 * SS, HOT, 0.7, True, hard=True)
            # its shadow on the ground
            _stamp(cb, GX * SS, GY * SS, (10 + 4 * k) * SS, DARK, 0.35 * (1 - k * 0.6), False, flat=2.2)
        else:
            k = (t - RISE) / (BURST - 1)
            x0, y0 = GX * SS, (GY - TOP_) * SS
            if k < 0.4:                                        # the burst: a dark flash, a green core
                kb = k / 0.4
                _stamp(cb, x0, y0, (30 + 70 * kb) * SS, DKGREEN, 0.7 * (1 - kb), False)
                _stamp(cg, x0, y0, (22 + 36 * kb) * SS, GREEN, 0.75 * (1 - kb), True)
                _stamp(cg, x0, y0, (10 + 14 * kb) * SS, HOT, 0.6 * (1 - kb), True)
            tt = t - RISE
            for d in shards:                                   # drops flung out, then falling
                x = x0 + math.cos(d['a']) * d['v'] * tt * SS
                y = y0 + (math.sin(d['a']) * d['v'] * 0.55 - d['up']) * tt * SS + 1.3 * tt * tt * SS
                if y > GY * SS:
                    continue
                fade = 1 if k < 0.75 else (1 - k) / 0.25
                _stamp(cb, x, y, d['r'] * 1.45 * SS, DARK, 0.9 * fade, False, hard=True)
                if not d['black']:
                    _stamp(cg, x, y, d['r'] * SS, GREEN, 0.85 * fade, True, hard=True)
        cb = cb.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
        cg = np.clip(cg.reshape(H, SS, W, SS, 3).mean(axis=(1, 3)), 0, 1)
        blacks.append(cb); glows.append(cg)
    return blacks, glows
