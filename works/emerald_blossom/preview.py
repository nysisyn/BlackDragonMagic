"""Emerald Blossom, a preview (2026-12-22; not in the game): Nysi casts a
seed of dream light onto a point; a flower grows there, its bud glowing, and
after 2 seconds it blooms: a burst of light over 10 ft. (85 px, the game's
own scale), every ally in it healed once (an enemy in it is not, nor an ally
outside it); its petals then drift away and it fades. The game's scale:
the creatures about as tall as in the game. Usage: preview.py out.gif"""
import math, sys
import numpy as np, cv2, cairocffi as cairo
from PIL import Image

W, H, FPS = 760, 440, 15
NF = 92
CASTER = np.array([140.0, 330.0]); SPOT = np.array([470.0, 230.0])
R = 85                                                   # 10 ft., horizontal px
SEED0, SEED1 = 6, 16                                     # the seed's flight
GROW1 = SEED1 + 30                                       # bloom at 2 s after it lands
DREAM = (0.40, 1.0, 0.58); PALE = (0.75, 1.0, 0.82); GOLD = (1.0, 0.92, 0.55)
rng = np.random.default_rng(3)


def ground():
    g = np.zeros((H, W, 3), np.float32)
    n = rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_CUBIC)
    base = np.array([0.16, 0.15, 0.11], np.float32)
    g[:] = base + 0.035 * n[..., None] * np.array([1, 1, 0.8])
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
    g *= np.clip(v, 0.35, 1)[..., None]
    for _ in range(40):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.ellipse(g, (int(x), int(y)), (int(rng.uniform(3, 9)), int(rng.uniform(2, 5))), 0, 0, 360,
                    tuple(float(c) for c in base * rng.uniform(0.6, 1.4)), -1, cv2.LINE_AA)
    return g


def at(ang, r): return SPOT + np.array([math.cos(ang) * r, math.sin(ang) * r * 0.75])
ALLIES = [at(2.9, 72), at(-0.35, 74), at(4.1, 66)]       # inside the 10 ft.
ENEMY = at(0.75, 76)                                      # inside: not healed
FAR = at(5.6, 150)                                        # outside: not healed


def person(c, x, y, ring, cloak, k=1.5):
    c.save(); c.translate(x, y); c.scale(k, k)
    c.save(); c.scale(1, 0.72); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*ring, 0.9); c.set_line_width(2.0); c.stroke()
    c.set_source_rgba(0, 0, 0, 0.35)
    c.save(); c.scale(1, 0.5); c.arc(3, 4, 10, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(-8, 0); c.curve_to(-9, -20, -6, -30, 0, -32); c.curve_to(6, -30, 9, -20, 8, 0); c.close_path()
    c.set_source_rgb(*cloak); c.fill()
    c.arc(0, -36, 6, 0, 2 * math.pi); c.set_source_rgb(*[min(1, q * 1.4) for q in cloak]); c.fill()
    c.restore()


def petal(c, base, ang, length, width, lift):
    """A petal from base, pointing at ang (screen radians, 0 = up), its tip
    lifted (lift 0..1: 1 = upright, 0 = flat on the flower)."""
    dx, dy = math.sin(ang), -math.cos(ang)
    dy = dy * (0.45 + 0.55 * lift) if dy < 0 else dy * 0.55   # the view from above-front
    tip = base + np.array([dx, dy]) * length
    n = np.array([-dy, dx]); n /= (np.linalg.norm(n) + 1e-9)
    m1 = base + (tip - base) * 0.45 + n * width; m2 = base + (tip - base) * 0.45 - n * width
    c.move_to(*base); c.curve_to(*m1, *(tip + n * width * 0.25), *tip)
    c.curve_to(*(tip - n * width * 0.25), *m2, *base); c.close_path()


K = 1.9                                                  # the flower's size


def flower(bc, gc, f):
    if f < 0: return
    for c in (bc, gc): c.save(); c.translate(*SPOT); c.scale(K, K); c.translate(*(-SPOT))
    _flower(bc, gc, f)
    for c in (bc, gc): c.restore()


def _flower(bc, gc, f):
    """The flower at SPOT; f: frames since the seed landed."""
    grow = min(1, f / 18)                                 # the stem and leaves
    top = SPOT - np.array([0, 34 * grow])
    bc.move_to(*SPOT); bc.curve_to(*(SPOT + np.array([6, -12 * grow])), *(top + np.array([-5, 10])), *top)
    bc.set_source_rgba(0.20, 0.55, 0.30, 0.95); bc.set_line_width(3); bc.stroke()
    for side in (1, -1):
        if grow > 0.4:
            g2 = min(1, (grow - 0.4) / 0.6); b = SPOT - np.array([0, 12])
            petal(bc, b, side * (1.1 + 0.2 * g2), 22 * g2, 7 * g2, 0.3)
            bc.set_source_rgba(0.18, 0.50, 0.28, 0.95); bc.fill()
    bloom = f - (GROW1 - SEED1)
    if bloom < 0:                                         # the bud, closed, glowing
        bud = min(1, max(0, (f - 10) / 16)); pul = 0.5 + 0.5 * math.sin(f * 0.6)
        for k in range(5):
            a = (k - 2) * 0.22 * bud
            petal(bc, top + np.array([0, 4]), a, 24 * bud, 7 * bud, 1.0)
            bc.set_source_rgba(0.30, 0.75, 0.45, 0.95); bc.fill()
        gc.set_source_rgba(*DREAM, (0.25 + 0.35 * pul) * bud); gc.arc(*(top - np.array([0, 10])), 16 * bud, 0, 2 * math.pi); gc.fill()
        return
    op = min(1, bloom / 6)                                # opening
    fade = 1 - max(0, (bloom - 22) / 14)
    if fade <= 0: return
    for ring, n, ln, wd, lift, col in ((0, 8, 32, 11, 0.15, (0.30, 0.80, 0.48)),
                                       (1, 6, 26, 9, 0.55, (0.45, 0.92, 0.60)),
                                       (2, 5, 18, 7, 0.85, (0.70, 1.0, 0.78))):
        for k in range(n):
            a = (k + 0.5 * ring) / n * 2 * math.pi
            spread = a if ring < 2 else (a - math.pi) * 0.5 * op
            a2 = spread if ring < 2 else spread
            petal(bc, top, a2 * op if ring < 2 else a2, ln * (0.6 + 0.4 * op), wd, lift + (1 - lift) * (1 - op))
            bc.set_source_rgba(*col, 0.95 * fade); bc.fill_preserve()
            bc.set_source_rgba(*PALE, 0.7 * fade); bc.set_line_width(1); bc.stroke()
    gc.set_source_rgba(*GOLD, 0.7 * fade); gc.arc(*top, 4 + 2 * op, 0, 2 * math.pi); gc.fill()
    gc.set_source_rgba(*DREAM, 0.22 * fade); gc.arc(*top, 18, 0, 2 * math.pi); gc.fill()


def glow(img, k):
    small = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), k), (W, H), interpolation=cv2.INTER_LINEAR)


def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def arr(s):
    s.flush()
    return np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255


BG = ground(); parts = []; frames = []
for f in range(NF):
    bs, bc = surf(); gs, gc = surf()
    bloom = f - GROW1
    # the zone, faint, while the bud waits
    if SEED1 <= f < GROW1 + 4:
        a = 0.18 * min(1, (f - SEED1) / 8)
        gc.save(); gc.translate(*SPOT); gc.scale(1, 0.75); gc.arc(0, 0, R, 0, 2 * math.pi); gc.restore()
        gc.set_source_rgba(*DREAM, a); gc.set_line_width(2); gc.stroke()
    # creatures and the flower, in depth order
    folks = [(FAR, (0.4, 0.6, 1.0), (0.22, 0.28, 0.45)), (ENEMY, (1.0, 0.3, 0.25), (0.45, 0.16, 0.12)),
             (CASTER, (0.3, 1.0, 0.45), (0.20, 0.24, 0.18))] + [(a, (0.4, 0.6, 1.0), (0.22, 0.28, 0.45)) for a in ALLIES]
    drawn = False
    for fk in sorted(folks, key=lambda q: q[0][1]):
        if not drawn and fk[0][1] > SPOT[1]:
            flower(bc, gc, f - SEED1); drawn = True
        person(bc, fk[0][0], fk[0][1], fk[1], fk[2])
    if not drawn: flower(bc, gc, f - SEED1)
    # the cast and the seed
    if f < SEED0 + 2:
        gc.set_source_rgba(*DREAM, 0.4 * min(1, f / 4)); gc.arc(*(CASTER - np.array([0, 70])), 10 + f, 0, 2 * math.pi); gc.fill()
    if SEED0 <= f < SEED1:
        u = (f - SEED0) / (SEED1 - SEED0)
        p = CASTER + (SPOT - CASTER) * u - np.array([0, 70 * (1 - u) + 90 * math.sin(math.pi * u)])
        gc.set_source_rgba(*GOLD, 0.95); gc.arc(*p, 5, 0, 2 * math.pi); gc.fill()
        for _ in range(3):
            parts.append([p[0] + rng.normal(0, 3), p[1] + rng.normal(0, 3), rng.normal(0, 0.3), rng.uniform(0, 0.6), f, 12, rng.uniform(1.2, 2.2)])
    # the bloom: a wave of light over the 10 ft., the allies in it healed
    if 0 <= bloom < 14:
        t = bloom / 14
        gc.save(); gc.translate(*SPOT); gc.scale(1, 0.75); gc.arc(0, 0, R * (0.2 + 0.85 * t), 0, 2 * math.pi); gc.restore()
        gc.set_source_rgba(*PALE, 0.85 * (1 - t)); gc.set_line_width(5 * (1 - t) + 1); gc.stroke()
        if bloom == 0:
            for _ in range(60):
                ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(1.5, 5)
                parts.append([SPOT[0], SPOT[1] - 34 * K, math.cos(ang) * sp, math.sin(ang) * sp * 0.6 - 1, f, rng.integers(14, 26), rng.uniform(1.5, 3)])
    for ai, a in enumerate(ALLIES):
        t = bloom - 2
        if 0 <= t < 14:
            gc.save(); gc.translate(*a); gc.scale(1, 0.72); gc.arc(0, 0, 18 + t * 2.4, 0, 2 * math.pi); gc.restore()
            gc.set_source_rgba(*PALE, 0.8 * (1 - t / 14)); gc.set_line_width(3); gc.stroke()
            gc.set_source_rgba(*DREAM, 0.45 * (1 - t / 14)); gc.arc(a[0], a[1] - 30, 26 * (1 - t / 22), 0, 2 * math.pi); gc.fill()
        if 0 <= t < 26:
            bc.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); bc.set_font_size(22)
            bc.move_to(a[0] - 16, a[1] - 66 - t); bc.text_path('+%d' % (6 + 3 * ai))
            al = min(1, (26 - t) / 8)
            bc.set_source_rgba(0.1, 0.25, 0.12, al); bc.set_line_width(3); bc.stroke_preserve()
            bc.set_source_rgba(0.75, 1.0, 0.8, al); bc.fill()
    # petals drifting away after the bloom
    if 20 <= bloom < 34 and bloom % 2 == 0:
        for _ in range(3):
            parts.append([SPOT[0] + rng.normal(0, 16), SPOT[1] - 34 * K + rng.normal(0, 8), rng.normal(0.6, 0.5), rng.uniform(-0.9, -0.3), f, 20, rng.uniform(2, 3.2)])
    keep = []
    for m in parts:
        age = f - m[4]
        if age > m[5]: continue
        m[0] += m[2]; m[1] += m[3]; m[3] += 0.03; al = (1 - age / m[5]) ** 1.2
        gc.set_source_rgba(*PALE, 0.85 * al); gc.arc(m[0], m[1], m[6], 0, 2 * math.pi); gc.fill(); keep.append(m)
    parts = keep
    B, G = arr(bs), arr(gs)
    img = BG * (1 - B[..., 3:]) + B[..., :3]
    img = img + G[..., :3] * 0.9 + glow(G[..., :3], 6) * 1.3
    img = 1 - np.exp(-img * 1.15)
    frames.append(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))

frames += [frames[-1]] * 6
pal = frames[GROW1 + 2].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
out = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
out[0].save(sys.argv[1] if len(sys.argv) > 1 else 'emerald_blossom.gif', save_all=True,
            append_images=out[1:], duration=int(1000 / FPS), loop=0, optimize=False)
for i in (12, 34, GROW1 + 3, GROW1 + 18): frames[i].save('/tmp/eb_%02d.png' % i)
print('ok', len(out), [12, 34, GROW1 + 3, GROW1 + 18])
