"""Dissolving Presence (NY#BCLD, the former Cloud), its look (2026-12-11):
an aura of acid around the disciple, looping, attached to him:
  - a low mist of acid fumes turning slowly around him over the 10 ft.
    (an ellipse of RX x RY px), denser near him, three-fold so that the loop
    is seamless after a third of a turn;
  - acid dripping from him into a small puddle at his feet, fuming;
  - a few drops circling low, glossy (the Breath Weapon's shading).
One RGBA layer (works/spit_real/spit.py helpers), NV frames looping."""
import math, os, sys
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS

RX, RY = 128, 96                        # 10 ft.
W, H = 2 * RX + 40, 2 * RY + 110
CX, CY = W // 2, RY + 80                # the disciple's feet
NV = 24
MIST = np.array([0.12, 0.22, 0.08]); MIST2 = np.array([0.34, 0.66, 0.12])


def aura(seed=41, mist=True):
    rnd = np.random.default_rng(seed)
    shape = (H * SS, W * SS)
    noise = _noise(shape, rnd, 16 * SS); noise2 = _noise(shape, rnd, 8 * SS)
    # a three-fold symmetric mist texture, turned in circle space (a square
    # canvas) and squashed to the ground's ellipse
    Sc = W * SS
    base = _noise((Sc, Sc), rnd, 40 * SS) * 0.65 + _noise((Sc, Sc), rnd, 18 * SS) * 0.35
    base = cv2.GaussianBlur(base, (0, 0), 5 * SS)
    def rot(img, deg):
        M = cv2.getRotationMatrix2D((Sc / 2, Sc / 2), deg, 1.0)
        return cv2.warpAffine(img, M, (Sc, Sc), borderMode=cv2.BORDER_WRAP)
    def to_ground(img):
        hq = int(Sc * RY / RX)
        sq = cv2.resize(img, (Sc, hq))
        outi = np.zeros(shape, np.float32)
        y0 = int(CY * SS - hq / 2)
        a0, a1 = max(0, y0), min(shape[0], y0 + hq)
        outi[a0:a1] = sq[a0 - y0:a1 - y0]
        return outi
    yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / SS
    # the ground is an ellipse: work in a circle and squash
    ex, ey = (xx - CX) / RX, (yy - CY) / RY
    rr = np.sqrt(ex * ex + ey * ey)
    radial = np.clip(1 - rr ** 3, 0, 1) * (0.8 + 0.2 * np.exp(-rr * 3))   # over the whole 10 ft., soft edge
    drips = [dict(ph=k / 6 + rnd.uniform(-0.04, 0.04), x=rnd.normal(0, 5), z=rnd.uniform(26, 52), w=rnd.uniform(0.6, 1.0)) for k in range(6)]
    orbit = [dict(a=k / 5 * 2 * math.pi + rnd.uniform(-0.3, 0.3), r=rnd.uniform(0.35, 0.8), z=rnd.uniform(3, 10), w=rnd.uniform(0.6, 1.0)) for k in range(5)]
    t0 = sum(rot(base, k * 120) for k in range(3)) / 3
    tmean, tstd = float(t0.mean()), float(t0.std()) + 1e-6
    out = []
    for t in range(NV):
        ph = t / NV
        ang = ph * 120.0                                     # a third of a turn per loop
        # squash the circle to the ellipse: rotate the texture in circle space
        tex = to_ground(sum(rot(base, ang + k * 120) for k in range(3)) / 3)
        z = (tex - tmean) / tstd
        m = 1 / (1 + np.exp(-2.4 * z))                                     # soft
        cb = np.zeros(shape + (4,), np.float32)
        a_m = np.clip((0.2 + 0.75 * m ** 1.2) * radial, 0, 0.75)
        k = np.clip((m - 0.55) * 2.2, 0, 1)[..., None]                 # the densest wisps greener
        col = MIST * (1 - k) + MIST2 * k
        if mist:
            cb = _over(cb, col.astype(np.float32), a_m)
        air, gnd = [], []
        for j in range(5):                                   # the puddle at his feet
            a = j / 5 * 2 * math.pi + math.sin(2 * math.pi * ph + j)
            gnd.append((CX + math.cos(a) * 7, CY + 2 + math.sin(a) * 3, 1.0))
        gnd.append((CX, CY + 2, 1.4))
        for dp in drips:                                     # dripping from him
            f = (ph + dp['ph']) % 1.0
            z = dp['z'] * (1 - f * f)
            air.append((CX + dp['x'], CY - z, dp['w']))
            if f < 0.2:
                air.append((CX + dp['x'], CY - dp['z'] + 3, 0.5))
        for o in orbit:                                      # drops circling low
            a = o['a'] + 2 * math.pi * ph / 3
            for k in range(3):
                aa = a - k * 0.06
                air.append((CX + math.cos(aa) * RX * o['r'], CY + math.sin(aa) * RY * o['r'] - o['z'], o['w'] / 3))
        Gf = _field(gnd, shape, 4.0, 0.75) * (0.7 + 0.6 * noise2)
        cov, col2 = shade(Gf, 0.36, 4 * SS, 0.5, 0.6, noise)
        cb = _over(cb, col2, cov * 0.96)
        F = _field(air, shape, 2.6)
        cov, col2 = shade(F, 0.3, 2.6 * SS, 1.0, 0.3, noise2)
        cb = _over(cb, col2, cov)
        out.append(_finish(cb, W, H))
    return out


# 2026-12-11: the vapour in volume (the user: why on the ground only?). Puffs
# born on the ground all over the 10 ft., rising while turning around the
# disciple, growing and fading; split into the puffs behind him (back layer,
# drawn under the creatures) and in front of him (front layer, over them).
# Each puff fades in and out over its life, so the loop is seamless.
PZ = 12.0                               # px per ft. of height
NP = 110                                # 2026-12-11: more discreet in game (was 190)
# 2026-12-11: darker and thicker: black where dense, green at the thin edges
VAP = np.array([0.18, 0.32, 0.10]); VAP2 = np.array([0.07, 0.10, 0.06])        # less black (v4)


def _puffs(rnd):
    P = []
    for _ in range(NP):
        P.append(dict(th=rnd.uniform(0, 2 * math.pi), r=math.sqrt(rnd.uniform(0.02, 1.0)),
                      ph=rnd.random(), om=rnd.uniform(0.5, 1.0) * 2 * math.pi / 3,
                      top=rnd.uniform(2.5, 4.5), s0=rnd.uniform(5, 7), s1=rnd.uniform(10, 16),
                      a=rnd.uniform(0.6, 1.0)))
    return P


def vapour(seed=43):
    """(back, front): NV frames each, RGBA, same canvas as aura()."""
    rnd = np.random.default_rng(seed)
    shape = (H * SS, W * SS)
    tex = _noise(shape, rnd, 14 * SS); tex2 = _noise(shape, rnd, 30 * SS)
    P = _puffs(rnd)
    backs, fronts = [], []
    for t in range(NV):
        layers = {0: [[], [], []], 1: [[], [], []]}           # behind / in front, 3 sizes
        for p in P:
            f = (t / NV + p['ph']) % 1.0
            th = p['th'] + p['om'] * f
            r = p['r'] * (0.85 + 0.25 * f)
            x = CX + math.cos(th) * RX * r
            gy = CY + math.sin(th) * RY * r
            z = p['top'] * f ** 0.8
            y = gy - z * PZ
            size = p['s0'] + (p['s1'] - p['s0']) * f
            w = p['a'] * math.sin(math.pi * f) ** 1.2              # fades in and out
            side = 0 if math.sin(th) < 0 else 1
            b = 0 if size < 8 else (1 if size < 12 else 2)
            layers[side][b].append((x, y, w))
        out = []
        for side in (0, 1):
            F = np.zeros(shape, np.float32)
            for b, sig in ((0, 6.0), (1, 9.0), (2, 12.0)):
                if layers[side][b]:
                    F += _field(layers[side][b], shape, sig)
            F *= (0.45 + 0.9 * tex) * (0.7 + 0.5 * tex2)
            a = np.clip(F * 0.3, 0, 0.45)
            k = np.clip((F - 0.8) * 0.5, 0, 1)[..., None]
            col = (VAP * (1 - k) + VAP2 * k).astype(np.float32)
            cb = np.zeros(shape + (4,), np.float32)
            cb = _over(cb, np.broadcast_to(col, shape + (3,)).astype(np.float32) if col.ndim == 1 else col, a)
            out.append(_finish(cb, W, H))
        backs.append(out[0]); fronts.append(out[1])
    return backs, fronts
