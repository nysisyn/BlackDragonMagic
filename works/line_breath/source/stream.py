"""Line breath v3 (2026-12-11): a stream of acid that runs forward from the
disciple's mouth to 30 ft., yellow acid streaked with black, then splashes,
smokes and dies away. Same output as compose.render_layers: per direction,
black frames (premultiplied RGBA, alpha over) and glow frames (RGB, added),
on one canvas, with the caster point."""
import math
import numpy as np
from compose import direction_vector, PX_FT_X, PX_FT_Y

SS = 2                       # supersampling
NF = 30                      # frames (12 fps: 2.5 s)
LEN = 30.0                   # ft
MOUTH = 1.2                  # ft in front of the caster
Z0, Z1 = 4.2, 0.6            # height (ft) at the mouth, at the far end
PZ = 12.0                    # px per foot of height
EMIT = 13                    # frames of emission
YEL = np.array([1.0, 0.86, 0.16], np.float32)
HOT = np.array([1.0, 0.98, 0.62], np.float32)
DARK = np.array([0.035, 0.035, 0.015], np.float32)
GREEN = np.array([0.45, 0.95, 0.10], np.float32)      # acid green (2026-12-11)
DKGREEN = np.array([0.04, 0.10, 0.02], np.float32)    # the liquid's dark body


def _stamp(canvas, x, y, r, col, a, add, hard=False, union=False, flat=1.25):
    """a round blob, radius r px, on the canvas: soft (gaussian) or, hard,
    a liquid drop with a crisp edge"""
    H, W = canvas.shape[:2]
    R = int(r * 2.2) + 1
    x0, x1 = max(0, int(x) - R), min(W, int(x) + R + 1)
    y0, y1 = max(0, int(y) - R), min(H, int(y) + R + 1)
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1]
    d2 = ((xx - x) ** 2 + ((yy - y) * flat) ** 2) / (r * r)
    if hard:
        g = np.clip((1.0 - d2) * 2.5, 0, 1)[..., None] * a
    else:
        g = np.exp(-d2)[..., None] * a
    if union:                                   # a continuous shape: no stacked edges
        dst = canvas[y0:y1, x0:x1]
        src = col * g if add else np.concatenate([col * g, g], axis=2)
        np.maximum(dst, src, out=dst)
    elif add:
        canvas[y0:y1, x0:x1] += col * g
    else:
        dst = canvas[y0:y1, x0:x1]
        src = np.concatenate([col * g, g], axis=2)
        dst[:] = src + dst * (1 - g)


def particles(seed=3):
    """the stream, as particles: (t_emit, speed ft/frame, side ft, kind, size)"""
    rnd = np.random.default_rng(seed)
    ps = []
    for t in range(EMIT):
        for _ in range(9):
            ps.append(dict(t=t + rnd.uniform(0, 1), v=rnd.uniform(3.0, 3.8),
                           side=rnd.normal(0, 0.35), kind='black' if rnd.random() < 0.38 else 'acid',
                           size=rnd.uniform(0.8, 1.25), wob=rnd.uniform(0, 6.3)))
    return ps


def render_layers(d, seed=3, out_scale=1):
    """out_scale 2: the same breath, everything twice as big (Dragon Apotheosis)"""
    S = SS * out_scale
    vx, vy = direction_vector(d)
    px, py = -vy, vx
    # canvas: the whole line with margins
    pts = []
    for s in (0, LEN + 3):
        for sd in (-4, 4):
            for z in (0, Z0 + 4):
                pts.append(((vx * s + px * sd) * PX_FT_X, (vy * s + py * sd) * PX_FT_Y - z * PZ))
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    x0, y0 = math.floor(min(xs)) - 8, math.floor(min(ys)) - 8
    W, H = math.ceil(max(xs)) - x0 + 8, math.ceil(max(ys)) - y0 + 8
    rnd = np.random.default_rng(seed + d)
    ps = particles(seed)
    splashes, smokes = [], []
    black, glow = [], []

    def proj(s, side, z):
        return (((vx * s + px * side) * PX_FT_X - x0) * S,
                ((vy * s + py * side) * PX_FT_Y - z * PZ - y0) * S)

    ph = rnd.uniform(0, 6.3, 8)

    def noise(u, v):
        return 0.5 + 0.5 * (0.5 * math.sin(u * 0.9 + v * 1.1 + ph[0]) + 0.3 * math.sin(u * 2.1 - v * 1.7 + ph[1])
                            + 0.2 * math.sin(u * 4.3 + v * 2.9 + ph[2]))

    SPEED = 3.4
    pools, hops = [], []                 # acid spreading on the ground all along the way (2026-12-11)
    prev_head = MOUTH + 1.5
    for t in range(NF):
        cb = np.zeros((H * S, W * S, 4), np.float32)
        cg = np.zeros((H * S, W * S, 3), np.float32)
        # the acid lands all along its path: puddles that spread, splash and sizzle
        head_now = min(LEN, MOUTH + (t + 1) * SPEED)
        sp_ = prev_head
        while t < EMIT + 2 and sp_ < head_now:
            u = sp_ / LEN
            for _ in range(5):
                pools.append(dict(t=t + rnd.uniform(0, 1.5), s=sp_ + rnd.uniform(-0.5, 0.5),
                                  side=rnd.normal(0, 0.3 + 0.7 * u), size=rnd.uniform(0.45, 0.85) * (0.7 + 0.6 * u),
                                  black=rnd.random() < 0.4))
            sp_ += 0.8
        prev_head = max(prev_head, sp_)
        lb = np.zeros_like(cb); lg = np.zeros_like(cg)     # one wet stain: puddles merged (union)
        for pl in pools:
            age = t - pl['t']
            if age < 0 or age > 18:
                continue
            grow = min(1.0, (age + 1) / 3)
            fade = 1.0 if age < 11 else 1 - (age - 11) / 7
            x, y = proj(pl['s'], pl['side'], 0.0)
            r = (3.5 + 3.5 * grow) * pl['size'] * S
            _stamp(lb, x, y, r * 1.45, DARK, 0.85 * fade, False, hard=True, union=True, flat=2.0)   # black, like the jet
            if not pl['black']:                                                                    # green acid, black patches
                _stamp(lg, x, y, r * 0.9, GREEN, 0.42 * fade, True, hard=True, union=True, flat=2.0)
            if pl['size'] > 0.7 and not pl['black']:
                _stamp(lg, x - r * 0.35, y - r * 0.12, r * 0.3, HOT, 0.3 * fade, True, union=True, flat=2.0)
            if age == 0 and rnd.random() < 0.45:           # the splash: a few drops thrown up
                for _ in range(2):
                    hops.append(dict(t=t, s=pl['s'], side=pl['side'], ds=rnd.normal(0, 0.25), dside=rnd.normal(0, 0.35),
                                     vz=rnd.uniform(0.9, 1.6), col=GREEN if rnd.random() < 0.5 else YEL))
            if age in (4, 9) and rnd.random() < 0.25:      # sizzling
                smokes.append(dict(t=t, s=pl['s'], side=pl['side'], z=0.3, size=pl['size'] * 0.9))
        a = lb[..., 3:]; cb[:] = lb + cb * (1 - a)
        cg += lg
        for hp in hops:
            age = t - hp['t']
            if age < 0 or age > 5:
                continue
            z = hp['vz'] * age - 0.32 * age * age
            if z < 0:
                continue
            x, y = proj(hp['s'] + hp['ds'] * age, hp['side'] + hp['dside'] * age, z)
            _stamp(cb, x, y, 2.2 * S, DKGREEN, 0.8, False, hard=True)
            _stamp(cg, x, y, 1.5 * S, hp['col'], 0.8, True, hard=True)
        # the jet itself: a continuous, wavering ribbon from its tail to its head,
        # drawn as one shape (union) on its own layers
        rb = np.zeros_like(cb); rg = np.zeros_like(cg)
        head = min(LEN, MOUTH + (t + 1) * SPEED)
        tail = MOUTH if t < EMIT else MOUTH + (t - EMIT + 1) * SPEED
        sj = tail
        while sj < head:
            u = sj / LEN
            w = (0.55 + 1.5 * u) * (0.8 + 0.4 * noise(sj * 0.7, t * 0.6))
            side = 0.45 * math.sin(sj * 0.45 - t * 1.2 + ph[3]) * u
            z = Z0 + (Z1 - Z0) * u ** 0.8
            x, y = proj(sj, side, z)
            n = noise(sj * 0.55 - t * 1.1, 3.0)
            fade = min(1.0, (head - sj) / 2.5 + 0.35) * min(1.0, (sj - tail) / 2.0 + 0.3)
            _stamp(cb, x, y, w * PX_FT_X * 1.25 * S, DARK, 0.08 * fade, False)                # a thin dark haze
            _stamp(rb, x, y, w * PX_FT_X * 0.75 * S, DKGREEN, 0.85 * fade, False, hard=True, union=True)   # the liquid body
            m = noise(sj * 0.9 + t * 0.4, 7.0)                                                  # green <-> yellow
            col = GREEN * (1 - m) + YEL * m
            if n > 0.38:                                                                        # glowing acid, black gaps
                k = min(1.0, (n - 0.38) / 0.25)
                _stamp(rg, x, y, w * PX_FT_X * 0.55 * S, col, 0.75 * k * fade, True, hard=True, union=True)
                hx, hy = x - px * 0.25 * w * PX_FT_X * S, y - 0.30 * w * PX_FT_Y * S        # specular streak
                _stamp(rg, hx, hy, w * PX_FT_X * 0.14 * S, HOT, 0.8 * k * fade, True, union=True)
            sj += 0.12
        a = rb[..., 3:]; cb[:] = rb + cb * (1 - a)
        cg += rg
        # smoke puffs left along the way: rise, grow, fade (drawn first, under)
        for sm in smokes:
            age = t - sm['t']
            if age < 0 or age > 14:
                continue
            k = age / 14
            x, y = proj(sm['s'], sm['side'], sm['z'] + age * 0.18)
            _stamp(cb, x, y, (7 + 12 * k) * S * sm['size'], DKGREEN, 0.38 * (1 - k) ** 1.3, False)
        for p in ps:
            age = t - p['t']
            if age < 0:
                continue
            s = MOUTH + age * p['v']
            if s > LEN:
                if not p.get('landed'):
                    p['landed'] = t
                    splashes.append(dict(t=t, s=LEN - rnd.uniform(0, 3), side=p['side'] * 2.2 + rnd.normal(0, 0.8),
                                         size=p['size']))
                continue
            if rnd.random() < 0.16:
                smokes.append(dict(t=t, s=s, side=p['side'] * 1.5, z=Z0 + (Z1 - Z0) * s / LEN, size=p['size']))
            spread = 1.4 + s / LEN * 3.0                  # the stream widens as it goes
            side = p['side'] * spread + 0.25 * math.sin(p['wob'] + age * 1.7)
            z = Z0 + (Z1 - Z0) * (s / LEN) ** 0.8
            x, y = proj(s, side, z)
            r = (1.8 + 2.4 * s / LEN) * p['size'] * S
            col = GREEN if p['wob'] < 2.5 else YEL
            bx, by = proj(max(MOUTH, s - p['v'] * 0.6), side, Z0 + (Z1 - Z0) * (max(MOUTH, s - p['v'] * 0.6) / LEN) ** 0.8)
            for k3 in range(3):                                     # the drop and its trail
                f3 = k3 / 3
                tx, ty = x + (bx - x) * f3, y + (by - y) * f3
                rr = r * (1 - 0.3 * f3)
                if p['kind'] == 'black':
                    _stamp(cb, tx, ty, rr, DKGREEN * 0.5, 0.95 * (1 - f3 * 0.6), False, hard=True)
                else:
                    _stamp(cb, tx, ty, rr * 1.25, DKGREEN, 0.7 * (1 - f3 * 0.6), False, hard=True)
                    _stamp(cg, tx, ty, rr * 0.8, col, 0.8 * (1 - f3 * 0.6), True, hard=True)
                    if k3 == 0:
                        _stamp(cg, tx - rr * 0.3, ty - rr * 0.3, rr * 0.3, HOT, 0.7, True, hard=True)
        # splashes at the far end: a flat yellow pool with black edges, then smoke
        for sp in splashes:
            age = t - sp['t']
            if age > 12:
                continue
            k = age / 12
            x, y = proj(sp['s'], sp['side'], 0.2)
            r = (3 + 4 * k) * S * sp['size']
            _stamp(cb, x, y, r * 1.3, DKGREEN, 0.8 * (1 - k), False, hard=True)
            _stamp(cg, x, y, r, GREEN * 0.5 + YEL * 0.5, 0.6 * (1 - k) ** 1.3, True, hard=True)
            _stamp(cg, x - r * 0.25, y - r * 0.2, r * 0.3, HOT, 0.4 * (1 - k), True, hard=True)
            if age == 3:
                smokes.append(dict(t=t, s=sp['s'], side=sp['side'], z=0.5, size=sp['size'] * 1.3))
        # downscale
        cb = cb.reshape(H * out_scale, SS, W * out_scale, SS, 4).mean(axis=(1, 3))
        cg = np.clip(cg.reshape(H * out_scale, SS, W * out_scale, SS, 3).mean(axis=(1, 3)), 0, 1)
        black.append(cb)
        glow.append(cg)
    return black, glow, -x0 * out_scale, -y0 * out_scale
