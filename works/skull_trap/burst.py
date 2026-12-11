"""Skull Trap (NY#BTRP), its explosion (2026-12-11), in the style of the
Breath Weapon and Acid Reflux (works/spit_real/spit.py: same shading and
colours): the skull bursts into a ball of acid that breaks into drops thrown
all over the 20-ft. area (an ellipse of RX x RY px, as the projectile's
size 256); they splash into puddles that spread, and fumes rise.
One RGBA layer, NB frames, centred on the trap's point."""
import math, os, sys
import numpy as np
import cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS, FUME

RX, RY = 256, 192                       # 20 ft.: the projectile's size, on screen
PXF, PYF, PZF = RX / 20.0, RY / 20.0, 12.0
G = 32.0 / 15 ** 2                      # ft per frame^2
Z0 = 2.5                                # the skull's height (ft)
W, H = 2 * RX + 60, 2 * RY + 150
CX, CY = W // 2, RY + 110               # the trap's point
NB = 34


def proj(x, y, z):
    return CX + x * PXF, CY + y * PYF - z * PZF


def burst(seed=13, smoky=False, fumes=False, swell=True):
    """smoky: more fumes (Breath Ball, set Z0 to its height first). fumes:
    off since 2026-12-11 (half-transparent, they looked coarse in game as the
    projectile's explosion animation). swell: the ball of acid swelling at
    the start (off for Breath Ball: it looked like a second, huge ball)."""
    rnd = np.random.default_rng(seed)
    shape = (H * SS, W * SS)
    noise = _noise(shape, rnd, 40 * SS); noise2 = _noise(shape, rnd, 14 * SS)
    drops = []

    def add(r, el_deg, w, t0):
        a = rnd.uniform(0, 2 * math.pi)
        el = math.radians(el_deg)
        c, s_ = math.cos(el), math.sin(el)
        v = math.sqrt(G * r * r / (2 * c * c * max(0.05, r * math.tan(el) + Z0)))
        drops.append(dict(dx=math.cos(a), dy=math.sin(a), vh=v * c, vz=v * s_, T=r / (v * c), w=w, t0=t0))
    for _ in range(60):                 # the bulk of the acid slumps around the point
        add(3.5 * rnd.random() ** 0.7 + 0.2, rnd.uniform(15, 50), rnd.uniform(1.4, 2.6), rnd.uniform(0.3, 1.8))
    for _ in range(190):                # drops thrown all over the area, fewer far away
        big = rnd.random() < 0.2
        add(19.0 * rnd.random() ** 1.1 + 0.5, rnd.uniform(15, 65),
            rnd.uniform(1.0, 1.8) if big else rnd.uniform(0.45, 0.9), rnd.uniform(0, 1.0))
    out = []
    for t in range(NB):
        fade = 1.0 if t < NB - 6 else (NB - t) / 6
        air, gnd, fum = [], [], []
        if swell and t < 3:             # the burst: a ball of acid swelling
            k = (t + 1) / 3
            for j in range(16):
                a = j / 16 * 2 * math.pi
                rr = 0.4 + 1.4 * k
                air.append((*proj(math.cos(a) * rr, math.sin(a) * rr, Z0 + math.sin(a * 2) * rr * 0.6), 1.0))
            air.append((*proj(0, 0, Z0), 2.5 * (1.2 - k)))
        for i, dp in enumerate(drops):
            age = t - dp['t0']
            if age < 0:
                continue
            if age < dp['T']:
                for k in range(3):      # a short streak
                    aa = max(0.0, age - k * 0.15)
                    h = dp['vh'] * aa
                    z = Z0 + dp['vz'] * aa - 0.5 * G * aa * aa
                    air.append((*proj(dp['dx'] * h, dp['dy'] * h, max(0.0, z)), dp['w'] / 3))
            else:                       # landed: a puddle spreading
                h = dp['vh'] * dp['T']
                gx, gy = proj(dp['dx'] * h, dp['dy'] * h, 0)
                sp = min(1.0, (age - dp['T']) / 6)
                for j in range(3):
                    aj = j * 2.1 + i
                    gnd.append((gx + math.cos(aj) * 4 * sp, gy + math.sin(aj) * 3 * sp, dp['w'] * 0.7))
                da = age - dp['T']
                if i % (2 if smoky else 4) == 0 and da > 1:
                    fum.append((*proj(dp['dx'] * h + 0.03 * da * math.sin(i), dp['dy'] * h, 0.35 * da), 1.0))
        cb = np.zeros(shape + (4,), np.float32)
        Gf = _field(gnd, shape, 6.5, 0.75) * (0.6 + 0.8 * noise2)
        cov, col = shade(Gf, 0.36, 5 * SS, 0.5, 0.6, noise)
        cb = _over(cb, col, cov * 0.96 * fade)
        Fu = _field(fum, shape, 9.0) * (0.5 + noise)
        a_f = np.clip(Fu * (0.24 if smoky else 0.16), 0, 0.45 if smoky else 0.35) * fade
        if fumes:
            cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
        F = _field(air, shape, 3.4)
        cov, col = shade(F, 0.3, 3.4 * SS, 1.0, 0.25, noise)
        cb = _over(cb, col, cov * fade)
        out.append(_finish(cb, W, H))
    return out
