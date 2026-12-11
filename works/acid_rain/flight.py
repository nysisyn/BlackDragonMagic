"""Meta-Breath: Rain, the orb's whole flight (2026-12-11, preview): it
leaves the disciple's mouth, rises, flies high to above the target point,
bursts there and falls as rain. In game: the rise on the disciple (VVC),
the flight as the projectile's travel animation (drawn high above its
ground track), the burst on the target point, then the rain."""
import math
import numpy as np
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "line_breath", "source"))
from stream import _stamp, GREEN, HOT, DARK, DKGREEN

H_FLY = 150          # flight height (px)


def draw_orb(cb, cg, x, y, r, t, SS, trail=(0, 1)):
    for j in range(1, 6):                                   # dripping trail, behind it
        tx, ty = x - trail[0] * j * 7 * SS, y - trail[1] * j * 7 * SS + j * 3 * SS
        _stamp(cb, tx, ty, r * (0.5 - j * 0.07) * SS, DARK, 0.7 * (1 - j / 6), False, hard=True)
    _stamp(cb, x, y, r * 1.5 * SS, DKGREEN, 0.35, False)
    _stamp(cb, x, y, r * 1.15 * SS, DARK, 0.95, False, hard=True)
    _stamp(cg, x, y, r * 0.85 * SS, GREEN, 0.85, True, hard=True)
    for j in range(3):
        a = t * 0.8 + j * 2.1
        _stamp(cg, x + math.cos(a) * r * 0.45 * SS, y + math.sin(a) * r * 0.35 * SS, r * 0.3 * SS, -GREEN * 0.7, 0.9, True, hard=True)
    _stamp(cg, x - r * 0.35 * SS, y - r * 0.35 * SS, r * 0.25 * SS, HOT, 0.7, True, hard=True)
