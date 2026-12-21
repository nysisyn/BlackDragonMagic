"""Preview (2026-12-21): Wither and Bloom. A necrotic implosion: from the rim
of a 10-ft. circle round the ally, dark green wisps of withered life are torn
from the enemies and spiral inwards onto the ally; they gather into a glow at
his feet, and a flower blooms there, opens, glows and lets its petals drift
away. Preview only."""
import math, sys
import numpy as np, cv2, cairocffi as cairo
from PIL import Image

W, H = 700, 520
CX, CY = 350, 300                       # the ally's feet
R = 160                                 # 10 ft. at 16 px a foot
NF = 66
rng = np.random.default_rng(4)
ENEMIES = [(CX - 110, CY - 50), (CX + 95, CY + 60), (CX + 60, CY - 95)]

def fbm(h, w, seed):
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); amp = 1; tot = 0
    for o in range(4):
        k = r.random((6 * 2 ** o + 3, 6 * 2 ** o + 3)).astype(np.float32)
        out += amp * cv2.resize(k, (w, h), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    return out / tot
g = fbm(H, W, 1)
GROUND = np.stack([58 + 30 * g, 51 + 26 * g, 37 + 18 * g], -1).astype(np.float32)

WISPS = []
for i in range(140):                    # wisps: start on the rim or on an enemy, spiral in
    if i < 60:
        ex, ey = ENEMIES[i % 3]; a0 = math.atan2((ey - CY) / 0.75, ex - CX); r0 = math.hypot(ex - CX, (ey - CY) / 0.75) + rng.normal(0, 8)
    else:
        a0 = rng.uniform(0, 2 * math.pi); r0 = R * rng.uniform(0.9, 1.05)
    WISPS.append((a0, r0, rng.uniform(0, 10), rng.uniform(0.7, 1.3), rng.choice([-1, 1]) * rng.uniform(0.8, 1.6)))

NECRO = np.array([0.25, 0.85, 0.40]); DARK = np.array([0.05, 0.18, 0.08])

def to_np(surf):
    surf.flush()
    return np.ndarray((H, W, 4), np.uint8, surf.get_data())[..., [2, 1, 0]].astype(np.float32) / 255

frames = []
for t in range(NF):
    img = GROUND.copy() / 255
    base = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(base)
    # figures (the ally at the centre, enemies round him)
    for (x, y), col in [((CX, CY), (0.55, 0.47, 0.35))] + [(e, (0.45, 0.30, 0.55)) for e in ENEMIES]:
        c.set_source_rgb(*col); c.rectangle(x - 7, y - 60, 14, 60); c.fill()
    fig = to_np(base); fa = (fig.sum(2) > 0)[..., None]
    img = np.where(fa, fig, img)
    light = np.zeros((H, W, 3), np.float32)                # additive
    dark = np.zeros((H, W), np.float32)                    # shadowy darkening
    # the rim glows dark green at first
    rim_a = max(0.0, 1 - abs(t - 6) / 10)
    if rim_a > 0:
        m = np.zeros((H, W), np.float32)
        cv2.ellipse(m, (CX, CY), (R, int(R * 0.75)), 0, 0, 360, 1.0, 3, cv2.LINE_AA)
        light += cv2.GaussianBlur(m, (0, 0), 3)[..., None] * NECRO * rim_a * 1.4
        dark += cv2.GaussianBlur(m, (0, 0), 9) * rim_a * 0.6
    # the wisps spiral in (frames 2 to 28)
    wl = np.zeros((H, W, 3), np.float32)
    for a0, r0, d0, sp, turn in WISPS:
        u = (t - 2 - d0 * 0.6) / 22 * sp
        if u <= 0 or u >= 1.05: continue
        for k in range(8):                                 # a short trail
            uk = min(1.0, max(0.0, u - k * 0.03))
            r = r0 * (1 - uk) ** 1.4
            a = a0 + turn * uk * 1.8
            x = CX + math.cos(a) * r; y = CY + math.sin(a) * r * 0.75 - 30 * uk ** 2
            xi, yi = int(x), int(y)
            if 0 <= xi < W and 0 <= yi < H:
                wl[yi, xi] += (NECRO * (0.4 + 0.6 * uk) + 0.3 * uk) * (1 - k / 8) * 0.9
                dark[yi, xi] += 0.5 * (1 - k / 8)
    light += cv2.GaussianBlur(wl, (0, 0), 1.6) * 5 + cv2.GaussianBlur(wl, (0, 0), 6) * 12
    # the enemies wither: a dark green aura that fades
    for ex, ey in ENEMIES:
        a = max(0.0, 1 - abs(t - 8) / 12)
        if a > 0:
            m = np.zeros((H, W), np.float32); cv2.ellipse(m, (ex, ey - 30), (14, 36), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
            dark += cv2.GaussianBlur(m, (0, 0), 6) * a * 0.9
            light += cv2.GaussianBlur(m, (0, 0), 8)[..., None] * DARK * a * 2
    # gathering glow at the ally's feet (frames 22-34)
    ga = max(0.0, 1 - abs(t - 30) / 8)
    if ga > 0:
        m = np.zeros((H, W), np.float32); cv2.circle(m, (CX, CY - 4), 6, 1.0, -1)
        light += cv2.GaussianBlur(m, (0, 0), 10)[..., None] * (NECRO * 0.9 + 0.15) * ga * 16
    # the flower (frames 28 -> 66): opens, glows, petals drift
    fl = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); fc = cairo.Context(fl)
    if t >= 28:
        o = min(1.0, (t - 28) / 14)                         # opening
        fade = 1.0 if t < 54 else max(0.0, 1 - (t - 54) / 12)
        fx, fy = CX, CY - 40                                # on the ally's chest
        # stem and leaves of dark green
        fc.set_source_rgba(0.10, 0.35, 0.15, fade); fc.set_line_width(2.5)
        fc.move_to(CX, CY); fc.curve_to(CX - 6, CY - 12, CX + 5, fy + 14, fx, fy + 4); fc.stroke()
        for sgn in (-1, 1):
            fc.save(); fc.translate(CX + 2 * sgn, CY - 16); fc.rotate(sgn * 0.9); fc.scale(1, 0.45)
            fc.arc(0, 0, 7 * o, 0, 2 * math.pi); fc.restore(); fc.fill()
        # petals: two rings, pale green to white at the tips
        for ring, (n, ln, wd, rot, col) in enumerate(((7, 26, 11, 0.0, (0.55, 0.95, 0.65)), (7, 17, 8, 0.45, (0.85, 1.0, 0.85)))):
            for k in range(n):
                a = rot + k * 2 * math.pi / n
                l = ln * (0.25 + 0.75 * o) * (1 + 0.04 * math.sin(t * 0.3 + k))
                fc.save(); fc.translate(fx, fy); fc.scale(1, 0.7); fc.rotate(a)
                gr = cairo.LinearGradient(0, 0, l, 0)
                gr.add_color_stop_rgba(0, 0.10, 0.40, 0.18, fade); gr.add_color_stop_rgba(1, *col, fade)
                fc.set_source(gr)
                fc.move_to(0, 0); fc.curve_to(l * 0.4, -wd * o, l * 0.9, -wd * 0.6 * o, l, 0)
                fc.curve_to(l * 0.9, wd * 0.6 * o, l * 0.4, wd * o, 0, 0); fc.fill()
                fc.restore()
        fc.set_source_rgba(0.95, 1.0, 0.75, fade); fc.arc(fx, fy, 4 * o, 0, 2 * math.pi); fc.fill()
        # drifting petals
        if t > 46:
            for k in range(6):
                u = (t - 46 - k * 1.5) / 20
                if 0 < u < 1:
                    px = fx + (k - 2.5) * 9 + 18 * u * math.sin(k * 1.7); py = fy - 40 * u + 6 * math.sin(u * 6 + k)
                    fc.set_source_rgba(0.7, 1.0, 0.75, 1 - u); fc.save(); fc.translate(px, py); fc.rotate(u * 4 + k)
                    fc.scale(1, 0.5); fc.arc(0, 0, 3, 0, 2 * math.pi); fc.restore(); fc.fill()
        # the flower's glow
        m = np.zeros((H, W), np.float32); cv2.circle(m, (fx, fy), 10, 1.0, -1)
        light += cv2.GaussianBlur(m, (0, 0), 18)[..., None] * (NECRO * 0.7 + 0.1) * o * fade * 7
    fl.flush()
    fa_ = np.ndarray((H, W, 4), np.uint8, fl.get_data()).astype(np.float32) / 255
    frgb, falpha = fa_[..., [2, 1, 0]], fa_[..., 3:4]
    img = img * (1 - np.clip(dark, 0, 0.75)[..., None])
    img = 1 - (1 - img) * np.exp(-light * 0.9)
    img = img * (1 - falpha) + frgb            # cairo's colours are premultiplied
    frames.append(Image.fromarray(np.clip(img * 255, 0, 255).astype(np.uint8)))

out = sys.argv[1]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (W * 2, H * 2))
for k, i in enumerate((6, 18, 30, 44)):
    sheet.paste(frames[i], ((k % 2) * W, (k // 2) * H))
sheet.resize((W, H)).save(out.replace('.gif', '_sheet.png'))
print('ok')
