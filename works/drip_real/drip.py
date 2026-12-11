"""Acid running down a creature (2026-12-11), for the Black Dragon Bite's hit,
and maybe the hits of the other breaths: in the style of the Breath Weapon
(works/spit_real/spit.py shading).
  - the bite: acid spurts at the point bitten (a little off the creature's
    axis, at mid height) and a few drops fly;
  - a patch of acid clings there and spreads, sizzling (fumes);
  - runs flow down from it, accelerating, wobbling, a bead at their front,
    leaving a thin wet trail; drops fall off the creature;
  - no puddle (2026-12-11: the effect is drawn over the creature, a puddle
    there would look wrong; and lighter); everything fades at the end.
One RGBA layer, ND frames, centred on the creature's feet."""
import math, os, sys
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS, FUME

DW, DH, DX, DY = 120, 150, 60, 126     # canvas, the creature's feet
ND = 30
ZB = 44                                # height of the bite (px)
G = 0.55                               # px / frame^2 for the runs' acceleration


def drip(seed=61, side=1):
    rnd = np.random.default_rng(seed)
    shape = (DH * SS, DW * SS)
    noise = _noise(shape, rnd, 18 * SS); noise2 = _noise(shape, rnd, 9 * SS)
    bx = DX + 4 * side                                    # the point bitten
    spurt = [dict(vx=rnd.normal(2.2 * side, 1.4), vy=rnd.uniform(-3.5, 0.5), w=rnd.uniform(0.4, 0.8)) for _ in range(9)]
    runs = []
    for k in range(4):
        runs.append(dict(x=bx + (k - 1.5) * 4.4 + rnd.normal(0, 0.6), z=ZB + rnd.uniform(-6, 5), t0=rnd.uniform(1.5, 6),
                         v0=rnd.uniform(0.4, 1.2), w=rnd.uniform(0.55, 0.9), wob=rnd.uniform(0, 6.3),
                         amp=rnd.uniform(0.4, 1.0)))
    falls = [dict(t0=rnd.uniform(6, 20), x=bx + rnd.normal(0, 5), z=rnd.uniform(8, 20), w=rnd.uniform(0.4, 0.8)) for _ in range(6)]
    out = []
    for t in range(ND):
        fade = 1.0 if t < ND - 6 else (ND - t) / 6
        air, thin, gnd, smk = [], [], [], []
        # the patch where it bit, spreading
        g = min(1.0, (t + 1) / 5)
        for j in range(8):
            a = j / 8 * 2 * math.pi + 0.3
            r = (1.5 + 3.0 * g) * (0.8 + 0.3 * math.sin(a * 3 + 1))
            air.append((bx + math.cos(a) * r, DY - ZB + math.sin(a) * r * 1.2, 0.6))
        air.append((bx, DY - ZB, 1.1 * (1.2 - 0.4 * g)))
        if t < 7:                                         # the spurt
            for d in spurt:
                x = bx + d['vx'] * t
                y = DY - ZB + d['vy'] * t + 0.5 * 0.9 * t * t
                if y < DY:
                    for q in range(3):
                        tt = max(0, t - q * 0.2)
                        air.append((bx + d['vx'] * tt, DY - ZB + d['vy'] * tt + 0.45 * tt * tt, d['w'] / 3))
        for r in runs:                                    # running down
            age = t - r['t0']
            if age < 0:
                continue
            front = min(r['z'], r['v0'] * age + 0.5 * G * age * age)
            z = r['z']
            while z > r['z'] - front:
                xx = r['x'] + r['amp'] * math.sin(z * 0.18 + r['wob'])
                zf_ = r['z'] - front
                thin.append((xx, DY - z, 0.36 * r['w'] * (0.45 + 0.55 * math.exp(-(z - zf_) / 14))))
                z -= 0.9
            zf = r['z'] - front
            if zf > 2:
                thin.append((r['x'] + r['amp'] * math.sin(zf * 0.18 + r['wob']), DY - zf, 1.3 * r['w']))   # the bead
        for f in falls:                                   # drops falling off
            age = t - f['t0']
            if 0 <= age:
                z = f['z'] - 0.5 * 1.2 * age * age
                if z > 0:
                    air.append((f['x'], DY - z, f['w']))
        for j in range(4):                                # sizzling at the bite
            ph = (t / 8 + j / 4) % 1.0
            smk.append((bx + (j - 1.5) * 3 + 3 * ph * side, DY - ZB - 4 - 22 * ph, 1.0 - ph))
        cb = np.zeros(shape + (4,), np.float32)
        F = _field(air, shape, 2.8) + _field(thin, shape, 1.1)       # thin separate runs
        cov, col = shade(F, 0.3, 2.2 * SS, 1.0, 0.3, noise2)
        cb = _over(cb, col, cov * fade)
        Fu = _field(smk, shape, 4.5) * (0.5 + noise)
        a_f = np.clip(Fu * 0.25, 0, 0.45) * fade
        cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
        out.append(_finish(cb, DW, DH))
    return out
