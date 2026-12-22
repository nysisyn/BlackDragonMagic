"""Dream Flight, a preview (2026-12-22; not in the game): Nysi dissolves into
dream-green mist, a dragon of the Dream flies in a straight line to the point
aimed at, healing the allies it passes over (an enemy under the path is not),
then Nysi takes form again there; the allies healed keep regenerating, small
motes rising. Usage: preview.py out.gif"""
import math, sys
import numpy as np, cv2, cairocffi as cairo
from PIL import Image

W, H, FPS = 760, 440, 15
NF = 96
START, END = np.array([120.0, 340.0]), np.array([620.0, 130.0])
DREAM = (0.45, 1.0, 0.62); PALE = (0.70, 1.0, 0.78)
FLY0, FLY1 = 16, 44                  # the dragon's flight, frames
LIFT = 58                            # its height over the ground, px
rng = np.random.default_rng(7)

def path(u):                         # u 0..1 along the flight; a slight arc
    p = START + (END - START) * u
    return p

def ground():
    g = np.zeros((H, W, 3), np.float32)
    n = rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_CUBIC)
    base = np.array([0.16, 0.15, 0.11], np.float32)
    g[:] = base + 0.035 * n[..., None] * np.array([1, 1, 0.8])
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.55 * (((xx - W / 2) / (W * 0.6)) ** 2 + ((yy - H / 2) / (H * 0.6)) ** 2)
    g *= np.clip(v, 0.35, 1)[..., None]
    for _ in range(40):              # a few stones and tufts
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.ellipse(g, (int(x), int(y)), (int(rng.uniform(3, 9)), int(rng.uniform(2, 5))), 0, 0, 360,
                    tuple(float(c) for c in base * rng.uniform(0.6, 1.4)), -1, cv2.LINE_AA)
    return g

# the creatures: (x, y, colour of the circle, kind); allies near the path
def near(t, off):
    p = START + (END - START) * t; d = (END - START) / np.linalg.norm(END - START)
    n = np.array([-d[1], d[0]]); return p + n * off
ALLIES = [near(0.30, 22), near(0.52, -26), near(0.74, 18)]
ENEMY = near(0.62, 70)               # off the path: not touched
OTHER = near(0.42, -120)             # an ally away from the path: not healed
HIT = []                             # frame each ally is passed over
for a in ALLIES:
    t = np.dot(a - START, END - START) / np.dot(END - START, END - START)
    HIT.append(int(FLY0 + t * (FLY1 - FLY0)))

def person(c, x, y, ring, cloak, alpha=1.0):
    c.save(); c.translate(x, y)
    c.save(); c.scale(1, 0.72); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(*ring, 0.9 * alpha); c.set_line_width(2.2); c.stroke()
    c.set_source_rgba(0, 0, 0, 0.35 * alpha)
    c.save(); c.scale(1, 0.5); c.arc(3, 4, 10, 0, 2 * math.pi); c.restore(); c.fill()
    c.move_to(-8, 0); c.curve_to(-9, -20, -6, -30, 0, -32); c.curve_to(6, -30, 9, -20, 8, 0); c.close_path()
    c.set_source_rgba(*cloak, alpha); c.fill()
    c.arc(0, -36, 6, 0, 2 * math.pi); c.set_source_rgba(*[min(1, k * 1.4) for k in cloak], alpha); c.fill()
    c.restore()

def dragon_shape(c, p, d, flap, s=1.5, ribs=None):
    """The dragon seen from above-front, heading d, at p (its centre)."""
    n = np.array([-d[1], d[0]]); n2 = n * np.array([1, 0.72])    # the wings flattened by the view
    def P(a, b): q = p + d * a * s + n * b * s; return q
    def W_(a, b): q = p + d * a * s + n2 * b * s; return q
    # wings: a bat's, three fingers, the membrane scalloped between them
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
    # body, neck, head, tail: a tapered chain
    pts = []
    for i in range(30):
        a = 32 - i * 3.0
        wv = math.sin(i * 0.32 - flap * 2.0) * (i / 29) ** 1.5 * 9
        pts.append((a, wv, 2.6 + 3.2 * math.exp(-((i - 2) / 2.2) ** 2) if i < 6 else (6.5 * math.sin(math.pi * min(1, (i - 4) / 10)) + 1.5 if i < 12 else 7.0 * (1 - (i - 11) / 19) + 0.8)))
    left = [P(a, b + w) for a, b, w in pts]; right = [P(a, b - w) for a, b, w in pts][::-1]
    c.move_to(*P(42, 0))                                         # snout
    c.line_to(*left[0])
    for q in left[1:]: c.line_to(*q)
    for q in right: c.line_to(*q)
    c.close_path()
    for side in (1, -1):                                         # horns
        c.move_to(*P(33, side * 3)); c.line_to(*P(25, side * 9)); c.line_to(*P(30, side * 2)); c.close_path()

def glow(img, k):
    small = cv2.resize(img, (W // 2, H // 2), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), k), (W, H), interpolation=cv2.INTER_LINEAR)

def surf():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)

def arr(s):
    s.flush()
    return np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255

BG = ground()
parts = []                           # trail motes: x, y, vx, vy, born, life, size
motes = []                           # healing motes over allies
frames = []
for f in range(NF):
    base_s, bc = surf(); glow_s, gc = surf()
    flying = FLY0 <= f <= FLY1
    u = min(1, max(0, (f - FLY0) / (FLY1 - FLY0)))
    d = (END - START) / np.linalg.norm(END - START)
    # Nysi: casting glow, dissolving, gone, back at the end
    nysi_a, nysi_at = 1.0, START
    if f < 10:
        gc.set_source_rgba(*DREAM, 0.35 * f / 10); gc.save(); gc.translate(*START); gc.scale(1, 0.72)
        gc.arc(0, 0, 20 + f, 0, 2 * math.pi); gc.restore(); gc.fill()
    elif f < FLY0 + 2:
        nysi_a = max(0, 1 - (f - 10) / 7)
        for _ in range(10):
            parts.append([START[0] + rng.normal(0, 8), START[1] - rng.uniform(0, 40), rng.normal(0, 0.6),
                          -rng.uniform(0.3, 1.2), f, rng.integers(12, 24), rng.uniform(2, 4)])
    elif f <= FLY1 + 2:
        nysi_a = 0
    else:
        nysi_at = END; nysi_a = min(1, (f - FLY1 - 2) / 7)
        if f < FLY1 + 10:
            for _ in range(8):
                ang = rng.uniform(0, 2 * math.pi); r = rng.uniform(20, 40)
                parts.append([END[0] + math.cos(ang) * r, END[1] - 18 + math.sin(ang) * r * 0.6,
                              -math.cos(ang) * 1.2, -math.sin(ang) * 0.8, f, 12, rng.uniform(2, 3.5)])
    # creatures, in depth order
    folks = [(OTHER, (0.4, 0.6, 1.0), (0.22, 0.28, 0.45))] + \
            [(a, (0.4, 0.6, 1.0), (0.22, 0.28, 0.45)) for a in ALLIES] + [(ENEMY, (1.0, 0.3, 0.25), (0.45, 0.16, 0.12))]
    folks.append((nysi_at, (0.3, 1.0, 0.45), (0.20, 0.24, 0.18), nysi_a))
    for fk in sorted(folks, key=lambda q: q[0][1]):
        person(bc, fk[0][0], fk[0][1], fk[1], fk[2], fk[3] if len(fk) > 3 else 1.0)
    # the dragon
    if flying or (FLY0 - 2 <= f <= FLY1 + 3):
        fade = min(1, (f - FLY0 + 3) / 4) * min(1, (FLY1 + 4 - f) / 4)
        p = path(u); flap = 0.5 + 0.5 * math.sin(f * 1.1)
        bc.save(); bc.translate(p[0], p[1]); bc.scale(1, 0.4)        # its shadow on the ground
        bc.arc(0, 0, 42, 0, 2 * math.pi); bc.restore()
        bc.set_source_rgba(0, 0, 0, 0.28 * fade); bc.fill()
        q = p - np.array([0, LIFT])
        ribs = []
        dragon_shape(gc, q, d, flap, ribs=ribs); gc.set_source_rgba(*DREAM, 0.62 * fade); gc.fill_preserve()
        gc.set_source_rgba(*PALE, 0.9 * fade); gc.set_line_width(1.4); gc.stroke()
        for a0, b0 in ribs:
            gc.move_to(*a0); gc.line_to(*b0)
        gc.set_source_rgba(*PALE, 0.8 * fade); gc.set_line_width(1.8); gc.stroke()
        dragon_shape(bc, q, d, flap); bc.set_source_rgba(0.75, 1.0, 0.85, 0.35 * fade); bc.fill()
        for _ in range(9):                                       # the trail
            back = q - d * rng.uniform(0, 30) + np.array([rng.normal(0, 10), rng.normal(0, 6)])
            parts.append([back[0], back[1], -d[0] * 0.5 + rng.normal(0, 0.3), rng.uniform(0.1, 0.8),
                          f, rng.integers(14, 28), rng.uniform(1.5, 3.5)])
    # allies passed over: a burst, a +, then the regeneration motes
    for ai, (a, hf) in enumerate(zip(ALLIES, HIT)):
        t = f - hf
        if 0 <= t < 14:
            r = 10 + t * 3.2; al = 1 - t / 14
            gc.save(); gc.translate(a[0], a[1]); gc.scale(1, 0.72); gc.arc(0, 0, r, 0, 2 * math.pi); gc.restore()
            gc.set_source_rgba(*PALE, 0.8 * al); gc.set_line_width(3); gc.stroke()
            gc.set_source_rgba(*DREAM, 0.5 * al); gc.arc(a[0], a[1] - 20, 22 * (1 - t / 20), 0, 2 * math.pi); gc.fill()
        if 0 <= t < 26:                                          # the heal, written big
            bc.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); bc.set_font_size(20)
            bc.move_to(a[0] - 16, a[1] - 52 - t * 1.0); bc.text_path('+%d' % (9 + 4 * ai))
            bc.set_source_rgba(0.1, 0.25, 0.12, min(1, (26 - t) / 8)); bc.set_line_width(3); bc.stroke_preserve()
            bc.set_source_rgba(0.75, 1.0, 0.8, min(1, (26 - t) / 8)); bc.fill()
        if t >= 6 and f % 3 == 0:
            motes.append([a[0] + rng.normal(0, 7), a[1] - rng.uniform(0, 10), rng.normal(0, 0.15),
                          -rng.uniform(0.6, 1.1), f, 22, rng.uniform(1.5, 2.8)])
        if t >= 6:                                               # the regeneration's faint ring
            pul = 0.5 + 0.5 * math.sin(f * 0.35)
            gc.save(); gc.translate(a[0], a[1]); gc.scale(1, 0.72); gc.arc(0, 0, 17, 0, 2 * math.pi); gc.restore()
            gc.set_source_rgba(*DREAM, 0.25 + 0.2 * pul); gc.set_line_width(2); gc.stroke()
    for lst in (parts, motes):
        keep = []
        for m in lst:
            age = f - m[4]
            if age > m[5]: continue
            m[0] += m[2]; m[1] += m[3]; al = (1 - age / m[5]) ** 1.2
            gc.set_source_rgba(*PALE, 0.85 * al); gc.arc(m[0], m[1], m[6], 0, 2 * math.pi); gc.fill()
            keep.append(m)
        lst[:] = keep
    B, G = arr(base_s), arr(glow_s)
    img = BG * (1 - B[..., 3:]) + B[..., :3]
    img = img + G[..., :3] * 0.9 + glow(G[..., :3], 6) * 1.3
    img = 1 - np.exp(-img * 1.15)                                 # soft highlights
    frames.append(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)))

frames += [frames[-1]] * 8
pal = frames[NF // 2].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
out = [fr.quantize(palette=pal, dither=Image.Dither.NONE) for fr in frames]
out[0].save(sys.argv[1] if len(sys.argv) > 1 else 'dream_flight.gif', save_all=True,
            append_images=out[1:], duration=int(1000 / FPS), loop=0, optimize=False)
for i in (12, 24, 34, 62): frames[i].save('/tmp/df_%02d.png' % i)
print('ok', len(out))
