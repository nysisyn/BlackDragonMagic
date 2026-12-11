"""Breath Ball (NY#BBAL, after Vitriolic Sphere), its look (2026-12-11), in
the style of the Breath Weapon, Acid Reflux and Skull Trap (works/spit_real/
spit.py: same shading and colours):
  orb(d)  the slow ball: a big wobbling sphere of acid, smoking, losing drops
          that fall to the ground; 12 frames looping, 9 orientations (the
          smoke trails behind), drawn OZ px above its ground point, with its
          shadow.
  coat()  on each creature hit: acid splashed over it, clinging, running
          down into a puddle at its feet, smoking; 24 frames.
The explosion is Skull Trap's burst (works/skull_trap/burst.py) at the
ball's height, smokier."""
import math, os, sys
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS, FUME

OW, OH, OX, OY = 200, 200, 100, 150      # canvas, ground point of the ball
OZ = 42                                  # the ball's height above the ground (px)
NO = 12
CW, CH_, CX, CY = 120, 150, 60, 126      # the coat: canvas, the creature's feet
NC = 24


def _smoke(pts, shape, noise, sig, k, cap):
    Fu = _field(pts, shape, sig) * (0.5 + noise)
    return np.clip(Fu * k, 0, cap)


def orb(d, seed=21):
    rnd = np.random.default_rng(seed + d)
    a = math.radians(d * 22.5)
    ux, uy = -math.sin(a) * 16, math.cos(a) * 12
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    shape = (OH * SS, OW * SS)
    noise = _noise(shape, rnd, 26 * SS); noise3 = _noise(shape, rnd, 16 * SS)
    cx, cy = OX, OY - OZ
    drips = [dict(ph=k / 4 + rnd.uniform(-0.05, 0.05), ox=rnd.normal(0, 5), w=rnd.uniform(0.5, 0.9)) for k in range(4)]
    wisps = [dict(ph=k / 12 + rnd.uniform(-0.03, 0.03), ox=rnd.normal(0, 8)) for k in range(12)]
    out = []
    for t in range(NO):
        ph = 2 * math.pi * t / NO
        pts = []
        for k in range(10):                          # the sphere, wobbling
            ang = k / 10 * 2 * math.pi
            r = 10.5 + 2.0 * math.sin(ph * 2 + k * 1.7) + 1.2 * math.sin(ph + k * 0.9)
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r * 0.9, 1.3))
        pts.append((cx, cy, 4.0))
        for k in range(5):
            ang = k / 5 * 2 * math.pi - ph
            pts.append((cx + math.cos(ang) * 5, cy + math.sin(ang) * 4.5, 1.2))
        pts.append((cx - ux * 6, cy - uy * 6 + 3, 1.0))   # a little tail of liquid
        for dp in drips:                             # drops sliding off and falling
            f = (t / NO + dp['ph']) % 1.0
            if f < 0.25:
                pts.append((cx + dp['ox'] - ux * 4 * f, cy + 12 + 10 * f, dp['w'] * (0.6 + f)))
            else:
                g = (f - 0.25) / 0.75
                y = cy + 12 + (OZ - 12) * g * g
                if y < OY - 2:
                    pts.append((cx + dp['ox'] - ux * (4 + 26 * g), y, dp['w']))
        smoke = []
        for wp in wisps:                             # fumes rising, trailing behind
            f = (t / NO + wp['ph']) % 1.0
            smoke.append((cx + wp['ox'] - ux * 36 * f, cy - 10 - 40 * f - uy * 36 * f, 1.2 * (1.0 - f)))
        cb = np.zeros(shape + (4,), np.float32)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / SS
        sh = np.exp(-(((xx - OX) / 18) ** 2 + ((yy - OY) / 7) ** 2)) * 0.4
        cb = _over(cb, np.zeros(shape + (3,), np.float32), sh)
        F = _field(pts, shape, 5.4)
        cov, col = shade(F, 0.3, 5.4 * SS, 1.0, 0.45, noise3)
        cb = _over(cb, col, cov)
        a_f = _smoke(smoke, shape, noise, 7.0, 0.4, 0.6)
        cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
        out.append(_finish(cb, OW, OH))
    return out


def coat(seed=33):
    """Acid over a creature: patches clinging to it, runs down to its feet,
    a puddle, fumes."""
    rnd = np.random.default_rng(seed)
    shape = (CH_ * SS, CW * SS)
    noise = _noise(shape, rnd, 20 * SS); noise2 = _noise(shape, rnd, 10 * SS)
    patches = [dict(x=rnd.normal(0, 7), z=rnd.uniform(18, 62), w=rnd.uniform(0.9, 1.6),
                    slide=rnd.uniform(0.6, 1.6), t0=rnd.uniform(0, 2)) for _ in range(9)]
    runs = [dict(x=rnd.normal(0, 7), z=rnd.uniform(30, 60), v=rnd.uniform(2.5, 4.5), t0=rnd.uniform(0.5, 5),
                 w=rnd.uniform(0.5, 0.8), wob=rnd.uniform(0, 6.3)) for _ in range(8)]
    out = []
    for t in range(NC):
        fade = 1.0 if t < NC - 5 else (NC - t) / 5
        air, gnd, smk = [], [], []
        for p in patches:                            # clinging, sliding slowly
            age = t - p['t0']
            if age < 0:
                continue
            z = max(4, p['z'] - p['slide'] * age)
            grow = min(1.0, age / 2 + 0.3)
            air.append((CX + p['x'], CY - z, p['w'] * grow))
            air.append((CX + p['x'] + 1.5, CY - z + 3, p['w'] * 0.6 * grow))
            if int(p['x'] * 10) % 2 == 0:
                smk.append((CX + p['x'] + 0.5 * age, CY - z - 6 - 3 * age, 0.7))
        for r in runs:                               # running down to the feet
            age = t - r['t0']
            if age < 0:
                continue
            front = min(r['z'], age * r['v'])
            z = r['z']
            while z > r['z'] - front:
                air.append((CX + r['x'] + 1.0 * math.sin(z * 0.15 + r['wob']), CY - z, 0.3 * r['w']))
                z -= 1.5
            air.append((CX + r['x'] + 1.0 * math.sin((r['z'] - front) * 0.15 + r['wob']), CY - (r['z'] - front), 0.8 * r['w']))
            if age * r['v'] > r['z']:                # reached the ground
                sp = min(1.0, (age * r['v'] - r['z']) / 12)
                for j in range(3):
                    gnd.append((CX + r['x'] + math.cos(j * 2.1) * 4 * sp, CY + 2 + math.sin(j * 2.1) * 2.5 * sp, 0.8))
        cb = np.zeros(shape + (4,), np.float32)
        Gf = _field(gnd, shape, 4.5, 0.75) * (0.6 + 0.8 * noise2)
        cov, col = shade(Gf, 0.36, 4 * SS, 0.5, 0.6, noise)
        cb = _over(cb, col, cov * 0.96 * fade)
        F = _field(air, shape, 3.2)
        cov, col = shade(F, 0.3, 3.2 * SS, 1.0, 0.3, noise2)
        cb = _over(cb, col, cov * fade)
        a_f = _smoke(smk, shape, noise, 5.0, 0.2, 0.35) * fade
        cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
        out.append(_finish(cb, CW, CH_))
    return out
