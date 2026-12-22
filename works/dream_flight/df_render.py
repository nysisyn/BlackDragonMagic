"""Dream Flight's look in the game (2026-12-22, from preview.py, validated):
RGBA frames (straight alpha, PIL) for BAMs with the palette alpha.
  dragon(d): the dragon of the Dream flying, IE direction d (0 south, 4 west,
      8 north), 12 frames of a wing beat; translucent dream green, pale
      outline and wing fingers, a soft halo, a few motes trailing behind, its
      shadow on the ground at the anchor (the projectile's point), the dragon
      LIFT px above it;
  dissolve(): Nysi turning to mist, motes leaving his body (14 frames);
  reform(): the mist gathering back into him (16 frames);
  motes(): a few motes rising round a creature regenerating (16 frames).
Each returns (W, H, GX, GY, frames)."""
import math
import numpy as np, cv2, cairocffi as cairo
from PIL import Image

DREAM = (0.45, 1.0, 0.62); PALE = (0.72, 1.0, 0.80)
LIFT, S = 46, 1.2


def _surf(W, H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def _rgba(s, W, H):                          # premultiplied BGRA -> premultiplied RGBA float
    s.flush()
    return np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255


def _over(top, bot):                         # premultiplied 'over'
    return top + bot * (1 - top[..., 3:])


def _pil(pm):                                # premultiplied float -> straight RGBA PIL
    a = pm[..., 3:]
    rgb = np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0)
    out = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], axis=2)
    return Image.fromarray((out * 255 + 0.5).astype(np.uint8), 'RGBA')


def heading(d):                              # IE direction -> screen unit vector
    a = math.radians(d * 22.5)
    v = np.array([-math.sin(a) * 16, math.cos(a) * 12]); return v / np.linalg.norm(v)


def _shape(c, p, d, flap, s=S, ribs=None):
    n = np.array([-d[1], d[0]]); n2 = n * np.array([1, 0.72])
    P = lambda a, b: p + d * a * s + n * b * s
    W_ = lambda a, b: p + d * a * s + n2 * b * s
    span = 70 * (0.40 + 0.60 * flap)
    for side in (1, -1):
        sh = P(8, side * 3); el = W_(6 - 4 * flap, side * span * 0.42)
        f1 = W_(-4, side * span); f2 = W_(-16, side * span * 0.82); f3 = W_(-24, side * span * 0.5)
        c.move_to(*sh); c.curve_to(*W_(12, side * span * 0.2), *el, *el); c.line_to(*f1)
        for a0, b0, q in ((-14, 0.86, f2), (-22, 0.62, f3)):
            c.curve_to(*W_(a0 + 3, side * span * (b0 + 0.04)), *W_(a0, side * span * (b0 - 0.08)), *q)
        c.curve_to(*W_(-24, side * span * 0.3), *P(-18, side * 6), *P(-16, side * 2))
        c.close_path()
        if ribs is not None:
            for q in (f1, f2, f3): ribs.append((el, q))
    pts = []
    for i in range(30):
        a = 32 - i * 3.0
        wv = math.sin(i * 0.32 - flap * 2.0) * (i / 29) ** 1.5 * 9
        w = (2.6 + 3.2 * math.exp(-((i - 2) / 2.2) ** 2) if i < 6 else
             (6.5 * math.sin(math.pi * min(1, (i - 4) / 10)) + 1.5 if i < 12 else 7.0 * (1 - (i - 11) / 19) + 0.8))
        pts.append((a, wv, w))
    left = [P(a, b + w) for a, b, w in pts]; right = [P(a, b - w) for a, b, w in pts][::-1]
    c.move_to(*P(42, 0)); c.line_to(*left[0])
    for q in left[1:]: c.line_to(*q)
    for q in right: c.line_to(*q)
    c.close_path()
    for side in (1, -1):
        c.move_to(*P(33, side * 3)); c.line_to(*P(25, side * 9)); c.line_to(*P(30, side * 2)); c.close_path()


def dragon(d, nf=12, seed=11):
    W, H, GX, GY = 300, 260, 150, 192
    hv = heading(d); rng = np.random.default_rng(seed + d)
    trail = [(rng.uniform(10, 70), rng.normal(0, 12), rng.uniform(1.4, 3.0), rng.uniform(0, 1)) for _ in range(22)]
    frames = []
    for f in range(nf):
        flap = 0.5 + 0.5 * math.sin(2 * math.pi * f / nf)
        q = np.array([GX, GY - LIFT], float) - hv * 6
        # shadow
        ss, sc = _surf(W, H)
        sc.save(); sc.translate(GX, GY); sc.scale(1, 0.42); sc.arc(0, 0, 40, 0, 2 * math.pi); sc.restore()
        sc.set_source_rgba(0, 0, 0, 0.26); sc.fill()
        sh = _rgba(ss, W, H); sh = cv2.GaussianBlur(sh, (0, 0), 5)
        # body
        bs, bc = _surf(W, H); ribs = []
        _shape(bc, q, hv, flap, ribs=ribs)
        bc.set_source_rgba(*[k * 0.55 for k in DREAM], 0.55); bc.fill_preserve()
        bc.set_source_rgba(*[k * 0.92 for k in PALE], 0.92); bc.set_line_width(1.4); bc.stroke()
        for a0, b0 in ribs: bc.move_to(*a0); bc.line_to(*b0)
        bc.set_source_rgba(*[k * 0.8 for k in PALE], 0.8); bc.set_line_width(1.6); bc.stroke()
        body = _rgba(bs, W, H)
        halo = cv2.GaussianBlur(body, (0, 0), 7) * np.array([0.6, 1.0, 0.7, 0.55], np.float32)
        # motes trailing behind, drifting back along the flight
        ms, mc = _surf(W, H)
        for dist, off, r, ph in trail:
            u = (ph + f / nf) % 1
            p = q - hv * (dist + 40 * u) + np.array([-hv[1], hv[0]]) * off + np.array([0, 10 * u])
            a = (1 - u) * 0.8
            mc.set_source_rgba(*[k * a for k in PALE], a); mc.arc(p[0], p[1], r * (1 - 0.4 * u), 0, 2 * math.pi); mc.fill()
        motes = _rgba(ms, W, H)
        img = _over(body, _over(motes, _over(halo, sh)))
        frames.append(_pil(img))
    return W, H, GX, GY, frames


def _particles(n, rng, height=64):
    return [(rng.normal(0, 9), -rng.uniform(4, height), rng.uniform(0, 2 * math.pi), rng.uniform(0.5, 1.6),
             rng.uniform(1.3, 3.0)) for _ in range(n)]


def _mist(nf, out, seed):
    """Motes leaving the body outward and up (out=True), or the reverse."""
    W, H, GX, GY = 180, 170, 90, 140
    rng = np.random.default_rng(seed); P = _particles(70, rng)
    frames = []
    for f in range(nf):
        t = f / (nf - 1); u = t if out else 1 - t
        s, c = _surf(W, H)
        for x, y, ang, sp, r in P:
            px = GX + x + math.cos(ang) * 46 * sp * u; py = GY + y + math.sin(ang) * 22 * sp * u - 30 * u
            a = (1 - u) ** 0.7 * 0.9 if out else (1 - u) * 0.9 * min(1, t * 3)
            if not out and t > 0.75: a *= (1 - t) / 0.25
            c.set_source_rgba(*[k * a for k in PALE], a); c.arc(px, py, r, 0, 2 * math.pi); c.fill()
        glow = (1 - t) if out else math.sin(math.pi * t)
        c.save(); c.translate(GX, GY - 32); c.scale(1, 1.6)
        g = cairo.RadialGradient(0, 0, 0, 0, 0, 30)
        g.add_color_stop_rgba(0, *[k * 0.45 * glow for k in DREAM], 0.45 * glow); g.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(g); c.arc(0, 0, 30, 0, 2 * math.pi); c.fill(); c.restore()
        frames.append(_pil(_rgba(s, W, H)))
    return W, H, GX, GY, frames


def dissolve(): return _mist(14, True, 5)
def reform(): return _mist(16, False, 6)


def motes(nf=16, seed=8):
    W, H, GX, GY = 90, 110, 45, 95
    rng = np.random.default_rng(seed)
    P = [(rng.normal(0, 10), rng.uniform(0, 1), rng.uniform(1.3, 2.4)) for _ in range(9)]
    frames = []
    for f in range(nf):
        s, c = _surf(W, H)
        for x, ph, r in P:
            u = (ph + f / nf) % 1 if f < nf - 4 else min(1, ((ph + f / nf) % 1))
            a = math.sin(math.pi * u) * 0.85 * min(1, (nf - f) / 4)
            c.set_source_rgba(*[k * a for k in PALE], a); c.arc(GX + x, GY - 6 - 60 * u, r, 0, 2 * math.pi); c.fill()
        c.save(); c.translate(GX, GY); c.scale(1, 0.72); c.arc(0, 0, 16, 0, 2 * math.pi); c.restore()
        a = 0.35 * math.sin(math.pi * f / (nf - 1))
        c.set_source_rgba(*[k * a for k in DREAM], a); c.set_line_width(2); c.stroke()
        frames.append(_pil(_rgba(s, W, H)))
    return W, H, GX, GY, frames


def dragon_glow(d, nf=12, seed=11):
    """The dragon for a blended projectile (2026-12-22: the palette alpha
    version came out miscoloured in the game, its projectile's flag 0x01 being
    the BAM colouring): light on black, added to the scene by the engine (flags
    0x280, translucent and blended, as the sparkles'). No shadow: a light."""
    W, H, GX, GY = 300, 260, 150, 192
    hv = heading(d); rng = np.random.default_rng(seed + d)
    trail = [(rng.uniform(10, 70), rng.normal(0, 12), rng.uniform(1.4, 3.0), rng.uniform(0, 1)) for _ in range(22)]
    frames = []
    for f in range(nf):
        flap = 0.5 + 0.5 * math.sin(2 * math.pi * f / nf)
        q = np.array([GX, GY - LIFT], float) - hv * 6
        bs, bc = _surf(W, H); ribs = []
        _shape(bc, q, hv, flap, ribs=ribs)
        bc.set_source_rgba(*[k * 0.30 for k in DREAM], 1); bc.fill_preserve()
        bc.set_source_rgba(*[k * 0.95 for k in PALE], 1); bc.set_line_width(1.6); bc.stroke()
        for a0, b0 in ribs: bc.move_to(*a0); bc.line_to(*b0)
        bc.set_source_rgba(*[k * 0.70 for k in PALE], 1); bc.set_line_width(1.6); bc.stroke()
        body = _rgba(bs, W, H)[..., :3]
        halo = cv2.GaussianBlur(body, (0, 0), 7) * np.array([0.45, 0.9, 0.55], np.float32)
        ms, mc = _surf(W, H)
        for dist, off, r, ph in trail:
            u = (ph + f / nf) % 1
            p = q - hv * (dist + 40 * u) + np.array([-hv[1], hv[0]]) * off + np.array([0, 10 * u])
            a = (1 - u) * 0.8
            mc.set_source_rgba(*[k * a for k in PALE], 1); mc.arc(p[0], p[1], r * (1 - 0.4 * u), 0, 2 * math.pi); mc.fill()
        img = np.clip(body + halo + _rgba(ms, W, H)[..., :3], 0, 1)
        frames.append(img)
    return W, H, GX, GY, frames


def glow_to_pil(img, floor=0.02):
    """Light on black -> RGBA for the BAM: opaque where lit, transparent elsewhere."""
    a = (img.max(axis=2) > floor).astype(np.float32)[..., None]
    return Image.fromarray((np.concatenate([img * a, a], 2) * 255 + 0.5).astype(np.uint8), 'RGBA')
