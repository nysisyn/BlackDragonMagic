"""Wither and Bloom's look (2026-12-21, from the preview preview.py, validated):
three animations, each a black layer (premultiplied RGBA: what darkens or is
opaque) and a glowing layer (RGB light, blended), 15 fps:
  implosion(): at the ally's feet, 10-ft. circle (160 px): the rim lights up
      necrotic green, wisps of withered life spiral in from the rim and the
      enemies onto the ally, gather into a glow at his feet (34 frames);
  flower(): on the ally: a stem, two leaves, a double crown of pale green
      petals tipped with white opens on his chest, glows, lets its petals
      drift and fades; 24 blank frames first, so it opens as the wisps
      arrive (66 frames);
  wither(): on each enemy hit: a dark green aura that fades (20 frames).
Each returns (black frames, glow frames, anchor x, anchor y)."""
import math
import numpy as np, cv2, cairocffi as cairo

R = 85                                   # "10 ft.": the game's own scale (256 = "30 ft.", 2026-12-22; was 160)
NECRO = np.array([0.25, 0.85, 0.40]); DARK = np.array([0.05, 0.18, 0.08])


def _surf(W, H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def _rgba(s, W, H):                      # cairo premultiplied BGRA -> premultiplied RGBA float
    s.flush()
    return np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255


def implosion(nf=34, seed=4, rim=False):
    # rim: the big circle round the area at the start, removed 2026-12-22 (Nysi)
    W, H = 2 * R + 60, int(1.5 * R) + 120
    CX, CY = W // 2, int(0.75 * R) + 80
    rng = np.random.default_rng(seed)
    # where the enemies might stand: wisps from the rim and from a few points in the circle
    spots = [(rng.uniform(0, 2 * math.pi), rng.uniform(0.45, 0.9) * R) for _ in range(4)]
    W_ = []
    for i in range(140):
        if i < 50:
            a0, r0 = spots[i % 4]; r0 += rng.normal(0, 8)
        else:
            a0 = rng.uniform(0, 2 * math.pi); r0 = R * rng.uniform(0.9, 1.05)
        W_.append((a0, r0, rng.uniform(0, 10), rng.uniform(0.7, 1.3), rng.choice([-1, 1]) * rng.uniform(0.8, 1.6)))
    black, glow = [], []
    for t in range(nf):
        light = np.zeros((H, W, 3), np.float32); dark = np.zeros((H, W), np.float32)
        rim_a = max(0.0, 1 - abs(t - 6) / 10) if rim else 0.0
        if rim_a > 0:
            m = np.zeros((H, W), np.float32)
            cv2.ellipse(m, (CX, CY), (R, int(R * 0.75)), 0, 0, 360, 1.0, 3, cv2.LINE_AA)
            light += cv2.GaussianBlur(m, (0, 0), 3)[..., None] * NECRO * rim_a * 1.4
            dark += cv2.GaussianBlur(m, (0, 0), 9) * rim_a * 0.6
        wl = np.zeros((H, W, 3), np.float32)
        for a0, r0, d0, sp, turn in W_:
            u = (t - 2 - d0 * 0.6) / 22 * sp
            if u <= 0 or u >= 1.05: continue
            for k in range(8):
                uk = min(1.0, max(0.0, u - k * 0.03))
                r = r0 * (1 - uk) ** 1.4; a = a0 + turn * uk * 1.8
                x = CX + math.cos(a) * r; y = CY + math.sin(a) * r * 0.75 - 30 * uk ** 2
                xi, yi = int(x), int(y)
                if 0 <= xi < W and 0 <= yi < H:
                    wl[yi, xi] += (NECRO * (0.4 + 0.6 * uk) + 0.3 * uk) * (1 - k / 8) * 0.9
                    dark[yi, xi] += 0.5 * (1 - k / 8)
        light += cv2.GaussianBlur(wl, (0, 0), 1.6) * 5 + cv2.GaussianBlur(wl, (0, 0), 6) * 12
        ga = max(0.0, 1 - abs(t - 30) / 8)
        if ga > 0:
            m = np.zeros((H, W), np.float32); cv2.circle(m, (CX, CY - 4), 6, 1.0, -1)
            light += cv2.GaussianBlur(m, (0, 0), 10)[..., None] * (NECRO * 0.9 + 0.15) * ga * 16
        a = np.clip(cv2.GaussianBlur(dark, (0, 0), 1.5), 0, 0.6)
        black.append(np.dstack([np.zeros((H, W, 3), np.float32), a]))
        glow.append(np.clip(1 - np.exp(-light * 0.9), 0, 1).astype(np.float32))
    return black, glow, CX, CY


def flower(nf=66, start=24):
    W, H = 110, 120
    CX, CY = W // 2, 104                 # the ally's feet
    black, glow = [], []
    for t in range(nf):
        s, fc = _surf(W, H)
        light = np.zeros((H, W, 3), np.float32)
        if t >= start + 4:
            o = min(1.0, (t - start - 4) / 14)
            fade = 1.0 if t < start + 30 else max(0.0, 1 - (t - start - 30) / 12)
            fx, fy = CX, CY - 40
            fc.set_source_rgba(0.10, 0.35, 0.15, fade); fc.set_line_width(2.5)
            fc.move_to(CX, CY - 6); fc.curve_to(CX - 6, CY - 16, CX + 5, fy + 14, fx, fy + 4); fc.stroke()
            for sgn in (-1, 1):
                fc.save(); fc.translate(CX + 2 * sgn, CY - 20); fc.rotate(sgn * 0.9); fc.scale(1, 0.45)
                fc.arc(0, 0, 7 * o, 0, 2 * math.pi); fc.restore(); fc.fill()
            for n, ln, wd, rot, col in ((7, 26, 11, 0.0, (0.55, 0.95, 0.65)), (7, 17, 8, 0.45, (0.85, 1.0, 0.85))):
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
            if t > start + 22:
                for k in range(6):
                    u = (t - start - 22 - k * 1.5) / 20
                    if 0 < u < 1:
                        px = fx + (k - 2.5) * 9 + 18 * u * math.sin(k * 1.7); py = fy - 40 * u + 6 * math.sin(u * 6 + k)
                        fc.set_source_rgba(0.7, 1.0, 0.75, 1 - u); fc.save(); fc.translate(px, py); fc.rotate(u * 4 + k)
                        fc.scale(1, 0.5); fc.arc(0, 0, 3, 0, 2 * math.pi); fc.restore(); fc.fill()
            m = np.zeros((H, W), np.float32); cv2.circle(m, (fx, fy), 10, 1.0, -1)
            light += cv2.GaussianBlur(m, (0, 0), 18)[..., None] * (NECRO * 0.7 + 0.1) * o * fade * 7
        black.append(_rgba(s, W, H))
        glow.append(np.clip(1 - np.exp(-light * 0.9), 0, 1).astype(np.float32))
    return black, glow, CX, CY


def wither(nf=20):
    W, H = 60, 100
    CX, CY = W // 2, 88
    black, glow = [], []
    for t in range(nf):
        a = max(0.0, 1 - abs(t - 6) / 14) * min(1.0, t / 3)
        m = np.zeros((H, W), np.float32); cv2.ellipse(m, (CX, CY - 30), (14, 36), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        d = cv2.GaussianBlur(m, (0, 0), 6) * a * 0.8
        col = np.ones((H, W, 3), np.float32) * DARK
        black.append(np.dstack([col * d[..., None], d]))
        g = cv2.GaussianBlur(m, (0, 0), 8)[..., None] * NECRO * a * 0.35
        glow.append(np.clip(g, 0, 1).astype(np.float32))
    return black, glow, CX, CY
