"""Meta-Breath: Trap, second look (2026-12-24): the skull bursts at ground
level, unlike the Ball's burst in the air: a low crown of acid splashes up at
the point, then streaks of acid crawl over the ground out to the edge of the
20 ft., forking, a few drops hopping at their fronts; the thin parts sink in
first, leaving puddles that fade. Same canvas, frames and shading as
works/skull_trap/burst.py (NY#BTRPX, the projectile's explosion animation)."""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'skull_trap')); sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS
from burst import RX, RY, PXF, PYF, PZF, G, W, H, CX, CY, NB, proj
NS = 12                                 # streaks


def ground(seed=13):
    rnd = np.random.default_rng(seed)
    shape = (H * SS, W * SS)
    noise = _noise(shape, rnd, 40 * SS); noise2 = _noise(shape, rnd, 14 * SS)
    streaks = []                        # (angle, length, wiggle phases, start frame, parent fraction)
    for i in range(NS):
        a = (i + rnd.uniform(-0.3, 0.3)) / NS * 2 * math.pi
        L = rnd.uniform(15.5, 19.5)
        streaks.append(dict(a=a, L=L, p=rnd.uniform(0, 6.3, 3), t0=rnd.uniform(0.5, 2.0), x0=0.0, y0=0.0, w=rnd.uniform(0.9, 1.2)))
    for s in list(streaks):             # forks
        if rnd.random() < 0.6:
            f = rnd.uniform(0.35, 0.6)
            a = s['a'] + rnd.choice([-1, 1]) * rnd.uniform(0.25, 0.5)
            streaks.append(dict(a=a, L=s['L'] * (1 - f) * rnd.uniform(0.6, 0.95), p=rnd.uniform(0, 6.3, 3),
                                t0=s['t0'] + 9 * f ** 0.8, x0=math.cos(s['a']) * s['L'] * f, y0=math.sin(s['a']) * s['L'] * f,
                                w=s['w'] * 0.7))
    crown = []
    for _ in range(46):                 # the crown splashing up at the point
        a = rnd.uniform(0, 2 * math.pi); el = math.radians(rnd.uniform(55, 82)); v = rnd.uniform(0.35, 0.75)
        crown.append(dict(dx=math.cos(a), dy=math.sin(a), vh=v * math.cos(el), vz=v * math.sin(el), w=rnd.uniform(0.5, 1.1), t0=rnd.uniform(0, 1.2)))
    hops = [dict(s=rnd.integers(0, len(streaks)), ph=rnd.uniform(0, 1), w=rnd.uniform(0.4, 0.8), lat=rnd.normal(0, 0.6)) for _ in range(40)]
    pud = [rnd.uniform(0, 1, 6) for _ in streaks]   # where along each streak the puddles stay
    out = []
    for t in range(NB):
        fade = 1.0 if t < NB - 6 else (NB - t) / 6
        sink = max(0.0, (t - 14) / (NB - 20))       # the thin parts sink in first
        air, gnd = [], []
        for c in crown:
            age = t - c['t0']
            if age < 0:
                continue
            T = 2 * c['vz'] / G
            if age < T:
                for k in range(3):
                    aa = max(0.0, age - k * 0.15)
                    air.append((*proj(c['dx'] * c['vh'] * aa, c['dy'] * c['vh'] * aa, 0.2 + c['vz'] * aa - 0.5 * G * aa * aa), c['w'] / 3))
            else:
                h = c['vh'] * T
                gnd.append((*proj(c['dx'] * h, c['dy'] * h, 0), c['w'] * 0.8))
        gnd.append((*proj(0, 0, 0), 4.0 * (1 - 0.5 * sink)))          # the pool where it burst
        fronts = []
        for si, s in enumerate(streaks):
            age = t - s['t0']
            if age <= 0:
                continue
            reach = s['L'] * (1 - math.exp(-age / 4.2)) / (1 - math.exp(-12 / 4.2))   # fast, then slowing
            reach = min(s['L'], reach)
            ca, sa = math.cos(s['a']), math.sin(s['a'])
            n = int(reach / 0.35)
            for j in range(n + 1):
                r = j * 0.35; k = r / s['L']
                wig = 0.55 * math.sin(r * 0.9 + s['p'][0]) + 0.3 * math.sin(r * 2.3 + s['p'][1])
                x = s['x0'] + ca * r - sa * wig; y = s['y0'] + sa * r + ca * wig
                w = s['w'] * (1.0 - 0.5 * k) * (0.88 + 0.16 * math.sin(r * 1.7 + s['p'][2]))
                if sink > 0:                                           # thin parts go, puddles stay
                    keep = any(abs(k - q) < 0.045 for q in pud[si])
                    w *= (1 + 0.6 * sink) if keep else max(0.0, 1 - 1.4 * sink)
                if w > 0.02:
                    gnd.append((*proj(x, y, 0), w * 0.62))
            if reach < s['L'] - 0.05:                                  # a bulb at the moving front
                wig = 0.55 * math.sin(reach * 0.9 + s['p'][0]) + 0.3 * math.sin(reach * 2.3 + s['p'][1])
                fx, fy = s['x0'] + ca * reach - sa * wig, s['y0'] + sa * reach + ca * wig
                gnd.append((*proj(fx, fy, 0), 0.9 * s['w']))
                fronts.append((fx, fy, ca, sa, si))
        for hp in hops:                                                # drops hopping ahead of the fronts
            for fx, fy, ca, sa, si in fronts:
                if si != hp['s']:
                    continue
                q = (t * 0.35 + hp['ph']) % 1.0
                z = 1.6 * q * (1 - q) * 4 * 0.5
                air.append((*proj(fx + ca * (0.4 + 1.6 * q) - sa * hp['lat'], fy + sa * (0.4 + 1.6 * q) + ca * hp['lat'], z), hp['w']))
        cb = np.zeros(shape + (4,), np.float32)
        Gf = _field(gnd, shape, 4.2, 0.75) * (0.85 + 0.3 * noise2)
        cov, col = shade(Gf, 0.36, 4 * SS, 0.45, 0.6, noise)
        cb = _over(cb, col, cov * 0.96 * fade)
        F = _field(air, shape, 3.0)
        cov, col = shade(F, 0.3, 3.0 * SS, 1.0, 0.25, noise)
        cb = _over(cb, col, cov * fade)
        out.append(_finish(cb, W, H))
    return out
