"""Meta-Breath: Trap, third look (2026-12-24, the user's idea): the skull
bursts into a whirl of acid. A swirling pool at the point, a funnel of acid
spinning up from it, its drops flung off sideways onto the creatures around,
splashing into puddles; then the funnel collapses. Same canvas, frames and
shading as works/skull_trap/burst.py (NY#BTRPX)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'skull_trap')); sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS
from burst import RX, RY, PXF, PYF, PZF, G, W, H, CX, CY, NB, proj
OM = 0.55                               # turn speed (rad per frame)


def vortex(seed=13):
    rnd = np.random.default_rng(seed)
    shape = (H * SS, W * SS)
    noise = _noise(shape, rnd, 40 * SS); noise2 = _noise(shape, rnd, 14 * SS)
    P = []
    for _ in range(420):                # drops spinning up the funnel, some flung off
        t0 = rnd.uniform(0, 20) ** 1.0
        P.append(dict(t0=t0, th=rnd.uniform(0, 2 * math.pi), vz=rnd.uniform(0.5, 1.0),
                      tr=rnd.uniform(3, 9) if rnd.random() < 0.7 else 99, w=rnd.uniform(0.5, 1.1),
                      om=OM * rnd.uniform(0.8, 1.2)))
    out = []
    for t in range(NB):
        fade = 1.0 if t < NB - 6 else (NB - t) / 6
        life = min(1.0, t / 5) * (1.0 if t < 22 else max(0.0, 1 - (t - 22) / 7))   # the funnel builds, then collapses
        air, gnd = [], []
        for i, p in enumerate(P):
            age = t - p['t0']
            if age < 0:
                continue
            def pos(a):                                   # on the funnel: up and out as it turns
                z = p['vz'] * a
                r = 0.9 + 0.62 * z
                th = p['th'] + p['om'] * a
                return r, th, z
            if age < p['tr']:
                if p['tr'] == 99 and (p['vz'] * age > 9.0 or t >= 29):   # carried to the top: gone
                    continue
                if life <= 0.05 and p['tr'] == 99:
                    continue
                for k in range(3):                        # a short streak along the turn
                    a = max(0.0, age - k * 0.18)
                    r, th, z = pos(a)
                    air.append((*proj(math.cos(th) * r, math.sin(th) * r, z * (0.4 + 0.6 * life)), p['w'] / 3))
            else:                                         # flung off: flying on, falling
                r, th, z = pos(p['tr'])
                v = p['om'] * r * 1.1
                tx, ty = -math.sin(th), math.cos(th)      # along the turn
                ox, oy = math.cos(th), math.sin(th)       # and out
                vx, vy = tx * v + ox * 0.35 * v, ty * v + oy * 0.35 * v
                b = 0.12; T = (b + math.sqrt(b * b + 2 * G * z)) / G
                fa = age - p['tr']
                if fa < T:
                    for k in range(3):
                        a = max(0.0, fa - k * 0.15)
                        air.append((*proj(math.cos(th) * r + vx * a, math.sin(th) * r + vy * a, z + b * a - 0.5 * G * a * a), p['w'] / 3))
                else:                                     # a puddle where it lands
                    x, y = math.cos(th) * r + vx * T, math.sin(th) * r + vy * T
                    if x * x + y * y < 20.5 ** 2:
                        sp = min(1.0, (fa - T) / 5)
                        for j in range(3):
                            aj = j * 2.1 + i
                            gx, gy = proj(x, y, 0)
                            gnd.append((gx + math.cos(aj) * 3.5 * sp, gy + math.sin(aj) * 2.5 * sp, p['w'] * 0.6))
        HF = 9.0 * life                                   # the funnel: spiral bands of acid turning
        for band in range(6):
            for j in range(60):
                u = j / 59; z = HF * u
                r = 0.9 + 0.62 * z
                th = band * 2 * math.pi / 6 + u * 5.5 - t * OM * 1.3 + 0.4 * math.sin(band * 1.7)
                front = math.sin(th) > -0.2                      # the bands at the back thinner
                w = (0.55 + 0.35 * math.sin(u * 9 + band * 2.1 + t * 0.7)) * (1.0 if front else 0.55) * (0.5 + 0.5 * life) * (1 - 0.75 * u ** 2)
                if w > 0.05 and HF > 0.3:
                    air.append((*proj(math.cos(th) * r, math.sin(th) * r * 0.85, z), w))
        for j in range(26):                               # the swirling pool at its foot
            u = j / 26
            for arm in range(3):
                th = arm * 2 * math.pi / 3 + u * 4.0 + t * OM * 0.8
                r = (0.5 + 3.2 * u) * min(1.0, t / 6)
                gnd.append((*proj(math.cos(th) * r, math.sin(th) * r, 0), (1.3 - 0.9 * u) * (0.6 + 0.4 * life)))
        cb = np.zeros(shape + (4,), np.float32)
        Gf = _field(gnd, shape, 5.0, 0.75) * (0.7 + 0.6 * noise2)
        cov, col = shade(Gf, 0.36, 4.5 * SS, 0.45, 0.6, noise)
        cb = _over(cb, col, cov * 0.96 * fade)
        F = _field(air, shape, 3.0)
        cov, col = shade(F, 0.3, 3.0 * SS, 1.0, 0.25, noise)
        cb = _over(cb, col, cov * fade)
        out.append(_finish(cb, W, H))
    return out
