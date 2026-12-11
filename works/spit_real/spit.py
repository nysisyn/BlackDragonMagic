"""Acid Reflux (NY#BSPT), realistic look (2026-12-11), in the validated style
of the line breath (works/line_breath/real/realjet.py): glossy metaball
liquid, fluo green where thin, black where thick.

  glob(d)   the projectile: a wobbling glob of acid with a dripping tail,
            8 frames looping, 9 orientations (0 south, 4 west, 8 north; the
            engine mirrors the east), drawn GZ px above its ground point,
            with its shadow on the ground.
  splash()  the hit on the target: the glob bursts on the creature, drops
            fly and fall, acid runs down the body into a puddle at its feet,
            fumes; 16 frames, not looping.
Both are single RGBA layers (palette alpha BAMs)."""
import math
import numpy as np
import cv2

SS = 4
GREEN = 2.2                     # thickness scale of the gradient (2026-12-11: darker, as the breath)
BLACK = np.array([0.004, 0.008, 0.004]); DEEPG = np.array([0.06, 0.30, 0.02])
THING = np.array([0.42, 1.00, 0.08]); SPEC = np.array([0.85, 1.00, 0.70])
FUME = np.array([0.30, 0.36, 0.26])

# the glob
GW, GH, GX, GY = 300, 260, 150, 180     # canvas, ground point of the projectile
GZ = 22                                 # glob height above the ground (px; 2026-12-11: 40 looked far too high in game)
NG = 8
# the splash
SW, SH_, SX, SY = 170, 176, 85, 132     # canvas, the target's feet
CH = 42                                 # impact height (px)
NS = 16


def _noise(shape, rnd, scale):
    h, w = shape
    acc = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(4):
        gh, gw = max(2, int(h / scale * 2 ** o)), max(2, int(w / scale * 2 ** o))
        acc += amp * cv2.resize(rnd.random((gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.5
    return acc / tot


def shade(Fd, thr, sig, flat, ripple, noise):
    """Coverage and lit colour of a metaball field (as realjet.liquid)."""
    cov = np.clip((Fd - thr) / (0.25 * thr), 0, 1)
    h = sig * np.sqrt(2 * np.log(np.maximum(Fd / thr, 1.0)))
    h = h * (1 + ripple * (noise - 0.5)) * flat
    gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8
    gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
    nl = np.sqrt(gx * gx + gy * gy + 1)
    nx, ny, nz = -gx / nl, -gy / nl, 1 / nl
    L = np.array([-0.5, -0.75, 0.45]); L /= np.linalg.norm(L)
    Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
    dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
    sp = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** 40
    hb = cv2.GaussianBlur(h, (0, 0), sig * 0.9) / np.maximum(cv2.GaussianBlur(cov, (0, 0), sig * 0.9), 0.05)
    th = np.clip(hb / (sig * flat * GREEN), 0, 1)[..., None] ** 1.6
    base = THING * (1 - th) ** 3 + DEEPG * 3 * th * (1 - th) ** 2 + BLACK * (1 - (1 - th) ** 3 - 3 * th * (1 - th) ** 2)
    col = base * (0.5 + 0.7 * dif[..., None]) * (0.55 + 0.45 * nz[..., None]) + SPEC * (0.9 * sp)[..., None]
    # the breath's glowing layer (added in the game), folded into this single
    # layer so the acid has the Breath Weapon's colour (2026-12-11)
    edge = (1 - th[..., 0]) ** 2 * nz ** 2
    col = col + SPEC * (0.45 * sp)[..., None] + THING * (0.07 * edge)[..., None]
    return cov, np.clip(col, 0, 1)


def _splat(img, pts):
    H, W = img.shape
    for x, y, w in pts:
        xi, yi = int(x * SS), int(y * SS)
        if 0 <= xi < W and 0 <= yi < H:
            img[yi, xi] += w


def _field(pts, shape, sig, sy=1.0):
    a = np.zeros(shape, np.float32); _splat(a, pts)
    s = sig * SS
    return cv2.GaussianBlur(a, (0, 0), sigmaX=s, sigmaY=s * sy) * (2 * math.pi * s * s * sy)


def _over(cb, col, a):
    a3 = a[..., None]
    return np.concatenate([col * a3, a3], -1) + cb * (1 - a3)


def _finish(cb, W, H):
    cb = cv2.resize(cb, (W, H), interpolation=cv2.INTER_AREA)
    a = cb[..., 3:]
    rgb = np.where(a > 1e-4, cb[..., :3] / np.maximum(a, 1e-4), 0)
    return (np.clip(np.concatenate([rgb, a], -1), 0, 1) * 255).astype(np.uint8)


def glob(d, seed=7):
    """8 looping frames of the flying glob for orientation d (0..8)."""
    rnd = np.random.default_rng(seed + d)
    a = math.radians(d * 22.5)
    ux, uy = -math.sin(a) * 16, math.cos(a) * 12            # travel, on screen
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    px_, py_ = -uy, ux                                       # across
    shape = (GH * SS, GW * SS)
    noise = _noise(shape, rnd, 30 * SS)
    cx, cy = GX, GY - GZ
    drops = [dict(ph=k / 5 + rnd.uniform(-0.05, 0.05), off=rnd.normal(0, 3), w=rnd.uniform(0.4, 0.75),
                  pos=rnd.random()) for k in range(5)]
    beads = [dict(off=rnd.normal(0, 2.2), dz=rnd.normal(0, 1.5), s=rnd.uniform(0.8, 1.15), w=rnd.uniform(0, 6.3))
             for _ in range(14)]
    out = []
    for t in range(NG):
        ph = 2 * math.pi * t / NG
        pts = []
        for k in range(6):                                   # the head: a big wobbling glob
            ang = k / 6 * 2 * math.pi + ph * (1 if k % 2 else -1)
            r = 3.6 + 1.2 * math.sin(ph * 2 + k)
            pts.append((cx + ux * 1.5 + math.cos(ang) * r, cy + math.sin(ang) * r * 0.8, 1.7))
        # the chain of drops behind it, smaller and looser towards the mouth
        # (as Reptile's acid spit, 2026-12-11)
        bp = []
        for i, b in enumerate(beads):
            dd = 11 + i * 9.0 + 1.5 * math.sin(ph + b['w'])
            jit = b['off'] * min(1, i / 3) + 0.8 * math.sin(ph * 2 + b['w'])
            k_ = max(0.0, 1 - i / len(beads))
            bp.append((cx - ux * dd + px_ * jit, cy - uy * dd + b['dz'] * min(1, i / 4), (0.5 + 1.8 * k_ ** 1.2) * b['s']))
        for dp in drops:                                     # drops leaving the chain and falling
            f = (t / NG + dp['ph']) % 1.0
            dd = 30 + 80 * dp['pos'] + f * 10
            fall = 2 + 26 * f * f
            if f < 0.85:
                bp.append((cx - ux * dd + px_ * dp['off'], cy - uy * dd + fall, dp['w'] * (1 - f * 0.5)))
        F = _field(pts, shape, 4.2) + _field(bp, shape, 3.0)     # distinct round drops in the chain
        cov, col = shade(F, 0.3, 3.4 * SS, 1.0, 0.3, noise)
        cb = np.zeros(shape + (4,), np.float32)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / SS   # its shadow on the ground
        sh = np.exp(-(((xx - GX) / 9) ** 2 + ((yy - GY) / 4) ** 2)) * 0.35
        cb = _over(cb, np.zeros(shape + (3,), np.float32), sh)
        cb = _over(cb, col, cov)
        out.append(_finish(cb, GW, GH))
    return out


def splash(seed=11):
    """16 frames of the glob bursting on the target."""
    rnd = np.random.default_rng(seed)
    shape = (SH_ * SS, SW * SS)
    noise = _noise(shape, rnd, 30 * SS)
    noise2 = _noise(shape, rnd, 12 * SS)
    G = 0.9                                                  # px / frame^2
    drops = []
    for _ in range(26):                                      # drops thrown by the burst
        th = rnd.uniform(0, 2 * math.pi); el = rnd.uniform(-0.3, 0.9)
        v = rnd.uniform(4.0, 9.0)
        drops.append(dict(t0=rnd.uniform(0.0, 1.0), vx=v * math.cos(th) * math.cos(el), vy=v * math.sin(th) * math.cos(el),
                          vz=v * math.sin(el), w=rnd.uniform(0.7, 1.2)))
    runs = [dict(x=rnd.normal(0, 6), t0=rnd.uniform(0.8, 3), v=rnd.uniform(2.6, 4.2), w=rnd.uniform(0.5, 0.9),
                 wob=rnd.uniform(0, 6.3)) for _ in range(6)]
    deposits = []
    KD = 0.22                                                 # air drag on the drops
    dist = lambda a: (1 - math.exp(-KD * a)) / KD
    zof = lambda dp, a: CH + dp['vz'] * dist(a) - 0.5 * G * a * a
    for dp in drops:                                         # where the drops land
        tl = 0.0
        while zof(dp, tl) > 0:
            tl += 0.05
        deposits.append((dp['t0'] + tl, dp['vx'] * dist(tl), dp['vy'] * dist(tl), dp['w']))
    for r in runs:
        deposits.append((r['t0'] + CH / r['v'], r['x'], 2.0, 3.0 * r['w']))
    proj = lambda x, y, z: (SX + x, SY + y * 0.75 - z)
    out = []
    for t in range(NS):
        fade = 1.0 if t < NS - 4 else (NS - t) / 4
        air, gnd, fum = [], [], []
        if t < 2:                                            # the glob flattening on the body
            k = t / 1.5
            for j in range(12):
                a = j / 12 * 2 * math.pi
                r = 5 + 9 * k
                x, y = proj(math.cos(a) * r, 0, CH + math.sin(a) * r * 0.8)
                air.append((x, y, 0.75 * (1 - 0.4 * k)))
            air.append((*proj(0, 0, CH), 1.2 * (1 - k)))
        for dp in drops:
            age = t - dp['t0']
            if age < 0:
                continue
            if zof(dp, age) <= 0:
                continue
            for s in range(3):                               # a short streak
                aa = max(0, age - s * 0.15)
                x, y = proj(dp['vx'] * dist(aa), dp['vy'] * dist(aa), zof(dp, aa))
                air.append((x, y, dp['w'] / 3))
        for r in runs:                                       # acid running down the body
            age = t - r['t0']
            if age < 0:
                continue
            front = min(CH, age * r['v'])
            z = CH
            while z > CH - front:
                x, y = proj(r['x'] + 1.2 * math.sin(z * 0.15 + r['wob']), -1, z)
                air.append((x, y, 0.28 * r['w']))
                z -= 1.5
            x, y = proj(r['x'] + 1.2 * math.sin((CH - front) * 0.15 + r['wob']), -1, CH - front)
            air.append((x, y, 0.8 * r['w']))                 # the bead at its front
        for (tl, x, y, w) in deposits:                       # the puddle at the feet
            age = t - tl
            if age < 0:
                continue
            sp = min(1.0, age / 5)
            gx, gy = proj(x * 0.8, y * 0.8, 0)
            for j in range(4):
                a = j * 1.7 + x
                gnd.append((gx + math.cos(a) * 3 * sp, gy + math.sin(a) * 2 * sp, w * 0.5))
            if age > 1 and (int(x * 7) % 3 == 0):
                fx, fy = proj(x * 0.8 + 0.4 * age, y * 0.8, 3 * age)
                fum.append((fx, fy, 1.0))
        cb = np.zeros(shape + (4,), np.float32)
        Gf = _field(gnd, shape, 5.0, 0.75) * (0.6 + 0.8 * noise2)
        cov, col = shade(Gf, 0.36, 4 * SS, 0.35, 0.6, noise)
        cb = _over(cb, col, cov * 0.96 * fade)
        Fu = _field(fum, shape, 6.0) * (0.5 + noise)
        a_f = np.clip(Fu * 0.12, 0, 0.3) * fade
        cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
        F = _field(air, shape, 3.2)
        cov, col = shade(F, 0.3, 3.2 * SS, 1.0, 0.25, noise)
        cb = _over(cb, col, cov * fade)
        out.append(_finish(cb, SW, SH_))
    return out


# the spray at the mouth, on the caster, facing the target (VVC, 9 orientations)
MW, MH, MX, MY = 260, 200, 130, 140
NM = 14
PXF, PYF, PZF = 16.0, 12.0, 12.0
GFT = 32.0 / 15 ** 2


def mouth(d, seed=5):
    """14 frames: drops sprayed from the mouth with the spit, falling in front
    of the caster into small puddles."""
    rnd = np.random.default_rng(seed + 17 * d)
    a = math.radians(d * 22.5)
    vx, vy = -math.sin(a), math.cos(a); px_, py_ = -vy, vx
    shape = (MH * SS, MW * SS)
    noise = _noise(shape, rnd, 30 * SS); noise2 = _noise(shape, rnd, 12 * SS)
    proj = lambda s_, l, z: (MX + (vx * s_ + px_ * l) * PXF, MY + (vy * s_ + py_ * l) * PYF - z * PZF)
    Z0 = GZ / PZF
    drops = [dict(t0=rnd.uniform(0, 3.5), vs=rnd.uniform(0.25, 1.3), vl=rnd.normal(0, 0.12),
                  vz=rnd.uniform(-0.05, 0.2), w=rnd.uniform(0.8, 1.6)) for _ in range(40)]
    for dp in drops:
        b, c = dp['vz'], Z0
        dp['tl'] = (b + math.sqrt(b * b + 2 * GFT * c)) / GFT
    out = []
    for t in range(NM):
        fade = 1.0 if t < NM - 4 else (NM - t) / 4
        air, gnd = [], []
        for dp in drops:
            age = t - dp['t0']
            if age < 0:
                continue
            s0 = 0.9
            if age < dp['tl']:
                for k in range(3):
                    aa = max(0.0, age - k * 0.12)
                    x, y = proj(s0 + dp['vs'] * aa, dp['vl'] * aa, Z0 + dp['vz'] * aa - 0.5 * GFT * aa * aa)
                    air.append((x, y, dp['w'] / 3))
            else:
                x, y = proj(s0 + dp['vs'] * dp['tl'], dp['vl'] * dp['tl'], 0)
                sp = min(1.0, (age - dp['tl']) / 3)
                for j in range(3):
                    aj = j * 2.1 + dp['w'] * 9
                    gnd.append((x + math.cos(aj) * 2.5 * sp, y + math.sin(aj) * 1.6 * sp, dp['w'] * 0.55))
        cb = np.zeros(shape + (4,), np.float32)
        Gf = _field(gnd, shape, 3.6, 0.75) * (0.6 + 0.8 * noise2)
        cov, col = shade(Gf, 0.36, 3 * SS, 0.35, 0.6, noise)
        cb = _over(cb, col, cov * 0.96 * fade)
        F = _field(air, shape, 3.0)
        cov, col = shade(F, 0.3, 3.0 * SS, 1.0, 0.25, noise)
        cb = _over(cb, col, cov * fade)
        out.append(_finish(cb, MW, MH))
    return out
