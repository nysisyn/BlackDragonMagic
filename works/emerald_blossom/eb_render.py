"""Emerald Blossom's look in the game (2026-12-22, from preview.py, validated):
RGBA frames (straight alpha, PIL) for BAMs with the palette alpha, 15 fps.
  seed(): the seed of dream light flying to the point, golden (8 frames);
  flower(): at the point: a stem, two leaves, a bud glowing; it blooms at
      frame BLOOM (1.6 s) into a lotus of dream green, three rows of petals,
      a golden heart, then its petals drift away and it fades (60 frames);
  wave(): the bloom's light: a ring sweeping the 10 ft. (85 px, the game's
      own scale) and motes bursting from the flower (16 frames).
Each returns (W, H, GX, GY, frames)."""
import math
import numpy as np, cv2, cairocffi as cairo
from PIL import Image

DREAM = (0.40, 1.0, 0.58); PALE = (0.75, 1.0, 0.82); GOLD = (1.0, 0.92, 0.55)
K, BLOOM, NF = 1.9, 24, 60
R = 170                                  # 20 ft. (2026-12-22: 10 ft. was too little; doubled)


def _surf(W, H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def _rgba(s, W, H):
    s.flush()
    return np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255


def _over(top, bot): return top + bot * (1 - top[..., 3:])


def _pil(pm):
    a = pm[..., 3:]
    rgb = np.where(a > 1e-4, pm[..., :3] / np.maximum(a, 1e-4), 0)
    return Image.fromarray((np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], 2) * 255 + 0.5).astype(np.uint8), 'RGBA')


def _rgb(c, col, a):                     # cairo source, premultiplied-safe (cairo does it)
    c.set_source_rgba(*col, a)


def petal(c, base, ang, length, width, lift):
    dx, dy = math.sin(ang), -math.cos(ang)
    dy = dy * (0.45 + 0.55 * lift) if dy < 0 else dy * 0.55
    tip = base + np.array([dx, dy]) * length
    n = np.array([-dy, dx]); n /= (np.linalg.norm(n) + 1e-9)
    m1 = base + (tip - base) * 0.45 + n * width; m2 = base + (tip - base) * 0.45 - n * width
    c.move_to(*base); c.curve_to(*m1, *(tip + n * width * 0.25), *tip)
    c.curve_to(*(tip - n * width * 0.25), *m2, *base); c.close_path()


def _flower(bc, gc, f, spot):
    grow = min(1, f / 18)
    top = spot - np.array([0, 34 * grow])
    bc.move_to(*spot); bc.curve_to(*(spot + np.array([6, -12 * grow])), *(top + np.array([-5, 10])), *top)
    fade = 1 - max(0, (f - BLOOM - 22) / 14)
    bc.set_source_rgba(0.20, 0.55, 0.30, 0.95 * fade); bc.set_line_width(3); bc.stroke()
    for side in (1, -1):
        if grow > 0.4:
            g2 = min(1, (grow - 0.4) / 0.6); b = spot - np.array([0, 12])
            petal(bc, b, side * (1.1 + 0.2 * g2), 22 * g2, 7 * g2, 0.3)
            bc.set_source_rgba(0.18, 0.50, 0.28, 0.95 * fade); bc.fill()
    bloom = f - BLOOM
    if bloom < 0:
        bud = min(1, max(0, (f - 6) / 14)); pul = 0.5 + 0.5 * math.sin(f * 0.6)
        for k in range(5):
            petal(bc, top + np.array([0, 4]), (k - 2) * 0.22 * bud, 24 * bud, 7 * bud, 1.0)
            bc.set_source_rgba(0.30, 0.75, 0.45, 0.95); bc.fill()
        gc.set_source_rgba(*DREAM, (0.25 + 0.35 * pul) * bud); gc.arc(*(top - np.array([0, 10])), 16 * bud, 0, 2 * math.pi); gc.fill()
        return
    if fade <= 0: return
    op = min(1, bloom / 6)
    for ring, n, ln, wd, lift, col in ((0, 8, 32, 11, 0.15, (0.30, 0.80, 0.48)),
                                       (1, 6, 26, 9, 0.55, (0.45, 0.92, 0.60)),
                                       (2, 5, 18, 7, 0.85, (0.70, 1.0, 0.78))):
        for k in range(n):
            a = (k + 0.5 * ring) / n * 2 * math.pi
            ang = a * op if ring < 2 else (a - math.pi) * 0.5 * op
            petal(bc, top, ang, ln * (0.6 + 0.4 * op), wd, lift + (1 - lift) * (1 - op))
            bc.set_source_rgba(*col, 0.95 * fade); bc.fill_preserve()
            bc.set_source_rgba(*PALE, 0.7 * fade); bc.set_line_width(1); bc.stroke()
    gc.set_source_rgba(*GOLD, 0.7 * fade); gc.arc(*top, 4 + 2 * op, 0, 2 * math.pi); gc.fill()
    gc.set_source_rgba(*DREAM, 0.22 * fade); gc.arc(*top, 18, 0, 2 * math.pi); gc.fill()


def flower(seed=2):
    W, H, GX, GY = 2 * R + 60, 330, R + 30, 168
    spot = np.array([GX, GY], float); rng = np.random.default_rng(seed)
    # the circle at the start, as Wither and Bloom's was (2026-12-22): the
    # area's rim lit, then motes of light from it drawn spiralling into the bud
    wisps = []
    for i in range(90):
        a0 = rng.uniform(0, 2 * math.pi)
        wisps.append((a0, R * rng.uniform(0.92, 1.04), rng.uniform(0, 8), rng.uniform(0.75, 1.25),
                      rng.choice([-1, 1]) * rng.uniform(0.6, 1.3), rng.uniform(1.2, 2.2)))
    drift = [(rng.normal(0, 16), rng.normal(0, 8), rng.normal(0.6, 0.5), rng.uniform(-0.9, -0.3),
              BLOOM + 20 + 2 * (i // 3), rng.uniform(2, 3.2)) for i in range(21)]
    frames = []
    for f in range(NF):
        bs, bc = _surf(W, H); gs, gc = _surf(W, H)
        for c in (bc, gc): c.translate(*spot); c.scale(K, K); c.translate(*(-spot))
        _flower(bc, gc, f, spot)
        ms, mc = _surf(W, H)
        rim_a = max(0.0, 1 - abs(f - 5) / 9)
        if rim_a > 0:
            for wd, al in ((7, 0.18), (2.5, 0.75)):
                mc.save(); mc.translate(GX, GY); mc.scale(1, 0.75); mc.arc(0, 0, R, 0, 2 * math.pi); mc.restore()
                mc.set_source_rgba(*PALE, al * rim_a); mc.set_line_width(wd); mc.stroke()
        bud = spot - np.array([0, 44 * K])
        for a0, r0, d0, sp, turn, rad in wisps:
            u = (f - 2 - d0) / 20 * sp
            if u <= 0 or u >= 1: continue
            for k in range(6):
                uk = max(0.0, u - k * 0.035)
                r = r0 * (1 - uk) ** 1.3; a = a0 + turn * uk * 1.6
                x = GX + math.cos(a) * r * (1 - uk) ** 0 ; y = GY + math.sin(a) * r * 0.75
                x, y = x + (bud[0] - GX) * uk ** 2, y + (bud[1] - GY) * uk ** 2
                al = (0.25 + 0.6 * uk) * (1 - k / 6) * min(1, (1 - u) * 6)
                mc.set_source_rgba(*PALE, al); mc.arc(x, y, rad * (1 - k / 8), 0, 2 * math.pi); mc.fill()
        for x, y, vx, vy, t0, r in drift:                        # petals drifting away
            age = f - t0
            if 0 <= age < 20:
                a = (1 - age / 20) ** 1.2 * 0.85
                px = GX + x + vx * age; py = GY - 34 * K + y + vy * age + 0.015 * age * age
                mc.set_source_rgba(*PALE, a); mc.arc(px, py, r, 0, 2 * math.pi); mc.fill()
        body, glow, motes = _rgba(bs, W, H), _rgba(gs, W, H), _rgba(ms, W, H)
        halo = cv2.GaussianBlur(glow + body * 0.25, (0, 0), 8) * np.array([0.8, 1, 0.85, 0.7], np.float32)
        frames.append(_pil(_over(motes, _over(glow, _over(body, halo)))))
    return W, H, GX, GY, frames


def seed(nf=8):
    W, H, GX, GY = 40, 40, 20, 20
    frames = []
    for f in range(nf):
        s, c = _surf(W, H)
        g = cairo.RadialGradient(GX, GY, 0, GX, GY, 14)
        g.add_color_stop_rgba(0, *GOLD, 1); g.add_color_stop_rgba(0.3, *GOLD, 0.8); g.add_color_stop_rgba(1, *DREAM, 0)
        c.set_source(g); c.arc(GX, GY, 14, 0, 2 * math.pi); c.fill()
        for k in range(4):                                         # sparks turning round it
            a = f / nf * 2 * math.pi + k * math.pi / 2
            c.set_source_rgba(*PALE, 0.8); c.arc(GX + math.cos(a) * 9, GY + math.sin(a) * 6, 1.4, 0, 2 * math.pi); c.fill()
        frames.append(_pil(_rgba(s, W, H)))
    return W, H, GX, GY, frames


def wave(nf=16, seed=4):
    W, H, GX, GY = 2 * R + 60, int(1.5 * R) + 150, R + 30, int(0.75 * R) + 110
    rng = np.random.default_rng(seed)
    burst = [(rng.uniform(0, 2 * math.pi), rng.uniform(1.5, 5), rng.uniform(1.5, 3), rng.integers(10, 16)) for _ in range(50)]
    frames = []
    for f in range(nf):
        s, c = _surf(W, H); t = f / (nf - 1)
        c.save(); c.translate(GX, GY); c.scale(1, 0.75); c.arc(0, 0, R * (0.2 + 0.85 * t), 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*PALE, 0.85 * (1 - t)); c.set_line_width(5 * (1 - t) + 1); c.stroke()
        for ang, sp, r, life in burst:
            if f < life:
                a = (1 - f / life) ** 1.2 * 0.85
                px = GX + math.cos(ang) * sp * f; py = GY - 34 * K + (math.sin(ang) * sp * 0.6 - 1) * f + 0.03 * f * f
                c.set_source_rgba(*PALE, a); c.arc(px, py, r, 0, 2 * math.pi); c.fill()
        img = _rgba(s, W, H)
        frames.append(_pil(_over(img, cv2.GaussianBlur(img, (0, 0), 4) * np.array([0.7, 1, 0.8, 0.6], np.float32))))
    return W, H, GX, GY, frames


def seed_glow(nf=8):
    """The seed for a blended projectile: light on black (2026-12-22)."""
    W, H, GX, GY = 40, 40, 20, 20
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    frames = []
    for f in range(nf):
        d = np.hypot(xx - GX, yy - GY)
        img = np.exp(-(d / 5.5) ** 2)[..., None] * np.array(GOLD, np.float32) + \
              np.exp(-(d / 12) ** 2)[..., None] * np.array(DREAM, np.float32) * 0.35
        for k in range(4):
            a = f / nf * 2 * math.pi + k * math.pi / 2
            img += np.exp(-np.hypot(xx - GX - math.cos(a) * 10, yy - GY - math.sin(a) * 7) ** 2 / 2.2)[..., None] * np.array(PALE, np.float32) * 0.8
        frames.append(np.clip(img, 0, 1))
    return W, H, GX, GY, frames


# --- the lasting flower (2026-12-22): a zone of regeneration, 1 turn ---------------
# The bloom no longer heals at once: the flower grows and opens (grow(), the
# rim and the motes as before), then stays open 10 rounds, breathing, a wave
# of light every round (idle(): one round, its wave at the start), then
# fades (fade()).

def _open_frame(t, wave_t=None, seed=2):
    """The open flower, breathing (t: 0..1 over a round), and the round's wave."""
    W, H, GX, GY = 2 * R + 60, 330, R + 30, 168
    spot = np.array([GX, GY], float)
    bs, bc = _surf(W, H); gs, gc = _surf(W, H)
    br = math.sin(2 * math.pi * t)
    for c in (bc, gc):
        c.translate(*spot); c.scale(K * (1 + 0.015 * br), K * (1 + 0.035 * br)); c.translate(*(-spot))
    _flower(bc, gc, BLOOM + 14, spot)
    top = spot - np.array([0, 34])
    gc.set_source_rgba(*DREAM, 0.18 + 0.12 * (0.5 + 0.5 * br)); gc.arc(*top, 24, 0, 2 * math.pi); gc.fill()
    body, glow = _rgba(bs, W, H), _rgba(gs, W, H)
    halo = cv2.GaussianBlur(glow + body * 0.25, (0, 0), 8) * np.array([0.8, 1, 0.85, 0.7], np.float32)
    img = _over(glow, _over(body, halo))
    if wave_t is not None and wave_t < 1:                         # the round's wave over the 20 ft.
        ws, wc = _surf(W, H)
        wc.save(); wc.translate(GX, GY); wc.scale(1, 0.75); wc.arc(0, 0, R * (0.15 + 0.9 * wave_t), 0, 2 * math.pi); wc.restore()
        wc.set_source_rgba(*PALE, 0.7 * (1 - wave_t)); wc.set_line_width(4 * (1 - wave_t) + 1); wc.stroke()
        wv = _rgba(ws, W, H)
        img = _over(_over(wv, cv2.GaussianBlur(wv, (0, 0), 4) * np.array([0.7, 1, 0.8, 0.6], np.float32)), img)
    return W, H, GX, GY, img


def grow():
    """The seed landed: the rim, the motes, the flower growing and opening (2 s)."""
    W, H, GX, GY, fr = flower()
    return W, H, GX, GY, fr[:BLOOM + 6]


def idle(nf=90):
    """One round (6 s at 15 fps): the open flower breathing, a wave at the start."""
    out = []
    for f in range(nf):
        W, H, GX, GY, img = _open_frame(f / nf, f / 16 if f < 16 else None)
        out.append(_pil(img))
    return W, H, GX, GY, out


def fade():
    """The end of the turn: its petals drift away and it fades (as the bloom did)."""
    W, H, GX, GY, fr = flower()
    return W, H, GX, GY, fr[BLOOM + 14:]
