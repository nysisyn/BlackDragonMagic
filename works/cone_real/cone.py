"""Breath Cone (NY#BCON), adapted from the line breath's realistic version
(works/line_breath/real/realjet.py, 2026-12-11): a sheet of acid fanning out
over the 140-degree cone, tearing into threads and drops.

Original notes of the line breath (2026-12-11): a ballistic jet of dark acid.

Particles leave the mouth and follow real gravity (32 ft/s2 at 15 fps). The
jet speed ramps up at the start, so the landing point sweeps from Nysi to the
end of the line. A small per-drop speed jitter makes the jet coherent near the
mouth and break into blobs further away. A part of the flow is spray, slower
drops that fall all along the line. Every drop that lands splashes secondary
droplets and leaves a deposit that spreads into a puddle; fumes rise from it.

Rendering: screen-space metaballs (splat + blur + threshold), lit from the
field gradient: black where the liquid is thick, green where it is thin,
glossy specular. Same output as stream.render_layers (black layer
premultiplied RGBA, glow layer RGB, caster point), for build_v3."""
import math
import numpy as np
import cv2

PX_FT_X, PX_FT_Y, PZ = 16.0, 12.0, 12.0
NF = 30                             # 2026-12-11: slower (30 frames) and lower (Z0 2.8 ft.) after the test in game
TS = 20 / 30                        # physics time per frame
LEN = 26.6                          # 426 px: the cone projectile's size (NY#BCON)
HALF = 70.0                         # the cone: 140 degrees
Z0 = 2.8
G = 32.0 / 15 ** 2                  # ft per frame^2
VZ0 = 0.05
CONE = 0.05                         # 2026-12-11: the jet fans out (thin at the mouth, wide at the end)
T_EMIT = 7.0                       # frames of emission
SS = 2

# 2026-12-11: gradient fluo green (thin edges) -> black (thick core)
BLACK = np.array([0.004, 0.008, 0.004]); DEEPG = np.array([0.06, 0.30, 0.02])
THING = np.array([0.42, 1.00, 0.08]); SPEC = np.array([0.85, 1.00, 0.70])
FUME = np.array([0.30, 0.36, 0.26])


def direction_vector(d):
    a = math.radians(d * 22.5)
    return -math.sin(a), math.cos(a)


def _flight_time(vz, z0=Z0):
    return (vz + math.sqrt(vz * vz + 2 * G * z0)) / G


def _particles(rnd):
    """Ballistic drops: (te, s0, l0, z0, vs, vl, vz, w, kind). kind 0 the
    sheet, 1 drops, 2 splash. The sheet fans out over the cone (HALF degrees
    either side); each particle its own speed, so it thins and tears into
    threads and drops further away; the drops land all over the cone."""
    T = _flight_time(VZ0)
    vmax = (LEN - 0.8) / T
    P = []
    te = 0.0
    while te < T_EMIT:
        ramp = min(1.0, 0.25 + 0.75 * (te / 2.0) ** 0.8)
        for k in range(12):                                   # the sheet
            th = math.radians(-HALF + 2 * HALF * (k + rnd.random()) / 12)
            v = vmax * ramp * (0.55 + 0.45 * rnd.random() ** 0.6)
            P.append((te, 0.8 * math.cos(th), 0.8 * math.sin(th), Z0, v * math.cos(th), v * math.sin(th),
                      VZ0 + rnd.normal(0, 0.03), 0.55, 0))
        for k in range(2):                                    # drops, more in the axis
            th = math.radians(max(-HALF, min(HALF, rnd.normal(0, HALF * 0.55))))
            v = vmax * ramp * rnd.uniform(0.12, 1.0) ** 0.8
            P.append((te, 0.8 * math.cos(th), 0.8 * math.sin(th), Z0, v * math.cos(th), v * math.sin(th),
                      VZ0 + rnd.normal(0, 0.06), rnd.uniform(0.8, 1.8), 1))
        te += 1 / 22
    out = list(P)
    for (te, s0, l0, z0, vs, vl, vz, w, kind) in P:            # splashes where they land
        if kind == 0 and rnd.random() < 0.8:
            continue
        tl = _flight_time(vz, z0)
        sl, ll = s0 + vs * tl, l0 + vl * tl
        for _ in range(1 if kind == 1 else 1):
            a = rnd.uniform(0, 2 * math.pi)
            sp = rnd.uniform(0.1, 0.3) * (1 + 0.1 * math.hypot(vs, vl))
            out.append((te + tl, sl, ll, 0.02, 0.3 * vs * rnd.random() + sp * math.cos(a),
                        0.3 * vl * rnd.random() + sp * math.sin(a),
                        rnd.uniform(0.25, 0.5), rnd.uniform(0.4, 0.8), 2))
    return out


def _fbm(shape, rnd, scale):
    h, w = shape
    acc = np.zeros(shape, np.float32); amp = 1.0; tot = 0
    for o in range(4):
        gh, gw = max(2, int(h / scale * 2 ** o)), max(2, int(w / scale * 2 ** o))
        g = rnd.random((gh, gw)).astype(np.float32)
        acc += amp * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    return acc / tot


def render_layers(d, seed=3, out_scale=1):
    S = SS * out_scale
    rnd = np.random.default_rng(seed + 31 * d)
    vx, vy = direction_vector(d); px, py = -vy, vx
    pts = [((vx * s + px * l) * PX_FT_X, (vy * s + py * l) * PX_FT_Y - z * PZ)
           for s in (-3, LEN + 4) for l in (-(LEN + 4), LEN + 4) for z in (0, Z0 + 5)]
    x0 = math.floor(min(p[0] for p in pts)) - 8; y0 = math.floor(min(p[1] for p in pts)) - 8
    W = math.ceil(max(p[0] for p in pts)) - x0 + 8; H = math.ceil(max(p[1] for p in pts)) - y0 + 8
    HH, WW = H * S, W * S

    def proj(s, l, z):
        return ((vx * s + px * l) * PX_FT_X - x0) * S, ((vy * s + py * l) * PX_FT_Y - z * PZ - y0) * S

    P = _particles(rnd)
    noise = _fbm((HH, WW), rnd, 60 * S)
    noise2 = _fbm((HH, WW), rnd, 25 * S)
    sig_air = 3.6 * S                                   # jet thickness (2026-12-11: 6.0 was twice too thick in game)
    thr = 0.30

    def splat(img, x, y, w):
        xi, yi = int(x), int(y)
        if 0 <= xi < WW and 0 <= yi < HH:
            img[yi, xi] += w

    black, glow = [], []
    for t_ in range(NF):
        t = t_ * TS
        air = np.zeros((HH, WW), np.float32)
        shadow = np.zeros((HH, WW), np.float32)
        ground = {}                                     # age bucket -> deposit image
        fumes = np.zeros((HH, WW), np.float32)
        for pi_, (te, s0, l0, z0, vs, vl, vz, w, kind) in enumerate(P):
            if te > t:
                continue
            tl = _flight_time(vz, z0)
            age = t - te
            if age < tl:                                # in flight; short motion streak
                for k in range(4):
                    a = max(0.0, age - k * 0.05)
                    s, l, z = s0 + vs * a, l0 + vl * a, z0 + vz * a - 0.5 * G * a * a
                    x, y = proj(s, l, max(0.0, z))
                    splat(air, x, y, w / 4 * (max(0.0, 1 - math.hypot(s, l) / 9.0) ** 1.5 if kind == 0 else 1.0))   # the sheet tears within 9 ft
                gx, gy = proj(s0 + vs * age, l0 + vl * age, 0)
                splat(shadow, gx, gy, w * 0.5)
            else:                                       # landed: deposit
                s, l = s0 + vs * tl, l0 + vl * tl
                if math.hypot(s, l) > LEN + 0.5 or math.hypot(s, l) < 0.6:
                    continue
                x, y = proj(s, l, 0)
                b = min(8, int(age - tl))
                img = ground.get(b)
                if img is None:
                    img = ground[b] = np.zeros((HH, WW), np.float32)
                splat(img, x, y, (0.0 if kind == 0 else 0.8) * w)
                da = age - tl
                if kind != 2 and 0.5 < da < 16 and pi_ % 4 == 0:   # fumes rising
                    fx, fy = proj(s + 0.05 * da * math.sin(pi_), l + 0.04 * da * math.cos(pi_ * 1.7), 0.3 * da)
                    splat(fumes, fx, fy, 1.0)
        # ---- fields
        k = int(sig_air * 3) | 1
        F = cv2.GaussianBlur(air, (k * 2 + 1, k * 2 + 1), sig_air) * (2 * math.pi * sig_air ** 2)
        Gf = np.zeros((HH, WW), np.float32)
        for b, img in ground.items():
            sg = (3.2 + 2.2 * math.sqrt(b)) * S                           # the puddle spreads
            Gf += cv2.GaussianBlur(img, (0, 0), sigmaX=sg, sigmaY=sg * PX_FT_Y / PX_FT_X) * \
                (2 * math.pi * sg * sg * PX_FT_Y / PX_FT_X) * (3.2 * S / sg)
        Gf *= 0.6 + 0.8 * noise2                                          # irregular edges
        Sh = cv2.GaussianBlur(shadow, (0, 0), 7 * S) * (2 * math.pi * 49 * S * S) * 0.15
        Fu = cv2.GaussianBlur(fumes, (0, 0), 9 * S) * (2 * math.pi * 81 * S * S) * (0.5 + noise)
        fade = 1.0 if t_ < NF - 6 else (NF - t_) / 6

        cb = np.zeros((HH, WW, 4), np.float32); cg = np.zeros((HH, WW, 3), np.float32)

        def over(col_pm, a):                              # premultiplied over
            nonlocal cb
            cb = np.concatenate([col_pm, a[..., None]], -1) + cb * (1 - a[..., None])

        def liquid(Fd, thr_, sig, flat, ripple):
            """Coverage, lit colour and specular of a metaball field. The height
            sigma*sqrt(2 ln(F/thr)) is exactly a sphere/cylinder over one blob."""
            cov = np.clip((Fd - thr_) / (0.25 * thr_), 0, 1)
            h = sig * np.sqrt(2 * np.log(np.maximum(Fd / thr_, 1.0)))
            h = h * (1 + ripple * (noise2 - 0.5)) * flat
            gx = cv2.Sobel(h, cv2.CV_32F, 1, 0, ksize=3) / 8
            gy = cv2.Sobel(h, cv2.CV_32F, 0, 1, ksize=3) / 8
            nl = np.sqrt(gx * gx + gy * gy + 1)
            nx, ny, nz = -gx / nl, -gy / nl, 1 / nl
            L = np.array([-0.5, -0.75, 0.45]); L /= np.linalg.norm(L)
            Hv = L + np.array([0, 0, 1.0]); Hv /= np.linalg.norm(Hv)
            dif = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
            sp = np.clip(nx * Hv[0] + ny * Hv[1] + nz * Hv[2], 0, 1) ** 40
            rim = (1 - nz) ** 3                                   # grazing edges: thin, translucent green
            # thickness smoothed over the neighbourhood: the colour follows the
            # body of the liquid, not the distance to its edge (no coloured outline)
            hb = cv2.GaussianBlur(h, (0, 0), sig * 0.9) / np.maximum(cv2.GaussianBlur(cov, (0, 0), sig * 0.9), 0.05)
            th = np.clip(hb / (sig * flat * 1.7), 0, 1)[..., None] ** 1.3   # 2026-12-11: thinner jet, darker scale
            base = THING * (1 - th) ** 3 + DEEPG * 3 * th * (1 - th) ** 2 + BLACK * (1 - (1 - th) ** 3 - 3 * th * (1 - th) ** 2)
            col = base * (0.5 + 0.7 * dif[..., None]) * (0.55 + 0.45 * nz[..., None]) + SPEC * (0.9 * sp)[..., None]
            edge = cov * (1 - th[..., 0]) ** 2 * nz ** 2
            return cov, np.clip(col, 0, 1), sp, edge

        # shadow of the jet on the ground
        a_sh = np.clip(Sh, 0, 1) * 0.35
        over(np.zeros((HH, WW, 3), np.float32), a_sh)
        # the puddle
        cov, col, sp, edge = liquid(Gf, thr * 1.2, 4 * S, 0.35, 0.6)
        a_p = cov * 0.96 * fade
        over(col * a_p[..., None], a_p)
        cg += (SPEC * 0.12)[None, None] * (sp * cov * fade)[..., None]
        cg += (THING * 0.05)[None, None] * (edge * fade)[..., None]
        # fumes
        a_f = np.clip(Fu * 0.12, 0, 0.30) * fade
        over(FUME * a_f[..., None], a_f)
        # the jet and the drops in the air
        cov, col, sp, edge = liquid(F, thr, sig_air, 1.0, 0.25)
        over(col * cov[..., None], cov)
        cg += (SPEC * 0.22)[None, None] * (sp * cov)[..., None]
        cg += (THING * 0.06)[None, None] * edge[..., None]
        
        cb = cv2.resize(cb, (W * out_scale, H * out_scale), interpolation=cv2.INTER_AREA)
        cg = np.clip(cv2.resize(cg, (W * out_scale, H * out_scale), interpolation=cv2.INTER_AREA), 0, 1)
        black.append(cb); glow.append(cg)
    return black, glow, -x0 * out_scale, -y0 * out_scale
