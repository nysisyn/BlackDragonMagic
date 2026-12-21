"""Dream Breath's look (2026-12-21, from the preview dream.py): a luminous
exhalation in a 30-ft. cone (60 degrees) from the caster's mouth, warm gold at
the mouth turning to emerald, thousands of streaks of light and twinkling
motes in a pale green mist, each mote fading at its own distance. Rendered
for the 9 directions of the VVCs (mirrored to 16) as the breaths are
(works/line_breath/source/build_v3.py): render_layers(d) -> the mist (black
layer: premultiplied RGBA, alpha) and the light (glowing layer: RGB, blended).
Same scale as the Breath Cone (works/cone_real/cone.py): 16 px a foot."""
import math
import numpy as np, cv2

PX_FT_X, PX_FT_Y, PZ = 16.0, 12.0, 12.0
Z0 = 2.8                                 # mouth height (ft.), as the Breath Cone
LEN, HALF = 30.0, math.radians(30)       # 30 ft., 60 degrees
NF = 54                                  # 3.6 s at 15 fps
N = 2600
GOLD = np.array([1.00, 0.86, 0.45]); EMER = np.array([0.30, 1.00, 0.42]); TEAL = np.array([0.30, 0.85, 1.00])
MIST = np.array([120, 200, 150]) / 255.0


def direction_vector(d):
    a = math.radians(d * 22.5)
    return -math.sin(a), math.cos(a)


def _particles(rng):
    return [dict(t0=rng.uniform(0, 22), a=rng.normal(0, HALF * 0.55), v=rng.uniform(0.9, 1.25),
                 lift=rng.uniform(-0.3, 0.6), sz=rng.uniform(0.6, 1.4), kind=0 if rng.random() < 0.8 else 1,
                 ph=rng.uniform(0, 2 * math.pi), life=rng.uniform(14, 24), reach=rng.uniform(0.55, 1.05))
            for _ in range(N)]


def render_layers(d, seed=3, out_scale=1):
    rng = np.random.default_rng(seed)                  # the same breath in every direction
    vx, vy = direction_vector(d); px, py = -vy, vx
    reach = LEN * 1.1
    pts = [((vx * s + px * l) * PX_FT_X, (vy * s + py * l) * PX_FT_Y - z * PZ)
           for s in (-2, reach) for l in (-reach * 0.65, reach * 0.65) for z in (0, Z0 + 6)]
    x0 = math.floor(min(p[0] for p in pts)) - 24; y0 = math.floor(min(p[1] for p in pts)) - 24
    W = math.ceil(max(p[0] for p in pts)) - x0 + 24; H = math.ceil(max(p[1] for p in pts)) - y0 + 24

    def proj(s, l, z):
        return (vx * s + px * l) * PX_FT_X - x0, (vy * s + py * l) * PX_FT_Y - z * PZ - y0

    P = _particles(rng)
    black, glow = [], []
    for t in range(NF):
        g = np.zeros((H, W, 3), np.float32); sp = np.zeros((H, W, 3), np.float32); mist = np.zeros((H, W), np.float32)
        for p in P:
            age = t - p['t0']
            if age < 0 or age > p['life']:
                continue
            tt = age / 15.0
            s = LEN * (1 - math.exp(-2.2 * tt * p['v'])) / (1 - math.exp(-2.2 * 1.2)) * 0.98
            s = min(s, LEN * 1.02) * p['reach']
            ta = math.tan(p['a'])
            z = Z0 * (1 - min(1.0, s / LEN) ** 1.5) + p['lift'] * tt * 1.5 + 0.3 * math.sin(p['ph'] + age * 0.4)
            x, y = proj(s, s * ta, max(0.0, z))
            xi, yi = int(x), int(y)
            if not (0 <= xi < W and 0 <= yi < H):
                continue
            f = min(1.0, s / LEN)
            col = GOLD * (1 - f) ** 2 + EMER * 2 * f * (1 - f) + EMER * f * f * 0.85 + TEAL * f * f * 0.25
            fade = min(1.0, age / 2.0) * max(0.0, 1 - (age / p['life']) ** 2)
            if p['kind'] == 0:                             # a streak along its motion
                for k in range(5):
                    s2 = max(0.0, s - k * 0.35 * (1 - f))
                    x2, y2 = proj(s2, s2 * ta, max(0.0, z))
                    xj, yj = int(x2), int(y2)
                    if 0 <= xj < W and 0 <= yj < H:
                        g[yj, xj] += col * fade * p['sz'] * 0.5
                mist[yi, xi] += fade * 0.6
            else:                                          # a twinkling mote
                tw = 0.5 + 0.5 * math.sin(p['ph'] + age * 1.3)
                sp[yi, xi] += (col * 0.5 + 0.5) * fade * tw * 2.2
        q = (W // 4, H // 4)
        m = cv2.resize(cv2.GaussianBlur(cv2.resize(mist, q, interpolation=cv2.INTER_AREA) * 16, (0, 0), 6), (W, H))
        g1 = cv2.resize(cv2.GaussianBlur(cv2.resize(g, q, interpolation=cv2.INTER_AREA) * 16, (0, 0), 5), (W, H))
        g2 = cv2.GaussianBlur(g, (0, 0), 3.0) * 6
        s_ = cv2.GaussianBlur(sp, (0, 0), 1.2) * 9 + cv2.GaussianBlur(sp, (0, 0), 4) * 5
        light = cv2.GaussianBlur(g1 * 170 + g2 * 120 + s_ * 110, (0, 0), 1.0)
        cg = 1 - np.exp(-light / 255.0 * 1.4)              # light added to the scene
        ma = np.clip(m * 0.22, 0, 0.45)
        cb = np.concatenate([MIST[None, None] * ma[..., None], ma[..., None]], -1).astype(np.float32)
        if out_scale != 1:
            cb = cv2.resize(cb, (W * out_scale, H * out_scale)); cg = cv2.resize(cg, (W * out_scale, H * out_scale))
        black.append(cb); glow.append(np.clip(cg, 0, 1).astype(np.float32))
    return black, glow, -x0 * out_scale, (-y0) * out_scale


def heal_frames(nf=40):
    """On each ally healed: a green ring at its feet and motes rising round
    it, 2.7 s; RGB light (glowing layer), feet at (CX, CY)."""
    Wd, Hd, CX, CY = 90, 130, 45, 112
    out = []
    rng = np.random.default_rng(8)
    motes = [(rng.uniform(0, 2 * math.pi), rng.uniform(0, 70), rng.uniform(10, 16)) for _ in range(12)]
    for t in range(nf):
        a = min(1.0, t / 6) * max(0.0, 1 - max(0, t - nf + 12) / 12)
        L = np.zeros((Hd, Wd, 3), np.float32)
        r = 16 + 8 * min(1.0, t / 10)
        cv2.ellipse(L, (CX, CY), (int(r), int(r * 0.42)), 0, 0, 360, (a * 120 / 255, a * 1.0 * 200 / 255, a * 130 / 255), 3, cv2.LINE_AA)
        for ph, off, rad in motes:
            hb = (t * 2.2 + off) % 80
            bx = CX + rad * math.sin(ph + t * 0.2); by = CY - 6 - hb
            k = a * (1 - hb / 80)
            cv2.circle(L, (int(bx), int(by)), 2, (k * 0.75, k * 1.0, k * 0.65), -1, cv2.LINE_AA)
        L = cv2.GaussianBlur(L, (0, 0), 1.0) * 1.2 + cv2.GaussianBlur(L, (0, 0), 4) * 1.5
        out.append(np.clip(1 - np.exp(-L * 1.6), 0, 1).astype(np.float32))
    return out, CX, CY
