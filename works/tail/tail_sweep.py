"""Draconic Tail: a black dragon's tail sweeping across the target (2026-12-04).
Drawn in a top-down isometric view (ground y x 0.55): the tail comes from the
left, its root on a pivot outside the frame, sweeps through the target and
leaves on the right, with a motion smear and a puff of dust at the impact.
frames() -> RGBA frames W x H, the target's feet at (GX, GY)."""
import math
from PIL import Image, ImageDraw, ImageFilter

W, H, GX, GY = 220, 150, 110, 100
SS = 4                                    # supersampling
N = 16                                    # frames (15 fps: ~1 s)
ISO = 0.55
PIVOT = (-95, 18)                         # ground plane, relative to the target
LEN = 175
A0, A1 = math.radians(-78), math.radians(52)


def ease(t):
    return t * t * (3 - 2 * t)


def tail_points(ang, bend):
    """centre line on the ground: from the root (pivot) to the tip; the tail
    trails behind the motion (bend), more towards the tip"""
    pts = []
    for i in range(40):
        u = i / 39
        a = ang - bend * u * u
        d = LEN * u
        x = PIVOT[0] + d * math.cos(a)
        y = PIVOT[1] + d * math.sin(a)
        pts.append((x, y, u))
    return pts


def to_px(x, y, z=0.0):
    return ((GX + x) * SS, (GY + y * ISO - z) * SS)


def draw_tail(img, ang, bend, alpha=1.0):
    d = ImageDraw.Draw(img, 'RGBA')
    pts = tail_points(ang, bend)
    A = lambda v: int(v * alpha)
    # projected centre line, half-widths, normals (screen space)
    C, R = [], []
    for x, y, u in pts:
        z = 8 * (1 - u) + 3
        C.append(to_px(x, y, z)); R.append((9 * (1 - u) ** 0.8 + 1.5) * SS)
    Nn = []
    for i in range(len(C)):
        a_, b_ = C[max(0, i - 1)], C[min(len(C) - 1, i + 1)]
        tx, ty = b_[0] - a_[0], b_[1] - a_[1]; n = math.hypot(tx, ty) or 1
        Nn.append((-ty / n, tx / n))
    # shadow on the ground
    for (x, y, u), r in zip(pts, R):
        cx, cy = to_px(x, y)
        d.ellipse((cx - r * 1.1, cy - r * 0.55, cx + r * 1.1, cy + r * 0.55), fill=(0, 0, 0, A(75)))
    # body: polygon from both edges
    left = [(c[0] + n[0] * r, c[1] + n[1] * r) for c, n, r in zip(C, Nn, R)]
    right = [(c[0] - n[0] * r, c[1] - n[1] * r) for c, n, r in zip(C, Nn, R)]
    up = 1 if sum(n[1] for n in Nn) < 0 else -1            # the edge facing up the screen gets the light
    d.polygon(left + right[::-1], fill=(18, 20, 19, A(255)))
    # belly: a slightly lighter, smooth band on the lower edge
    belly = [(c[0] - up * n[0] * r * 0.85, c[1] - up * n[1] * r * 0.85) for c, n, r in zip(C, Nn, R)]
    mid = [(c[0] - up * n[0] * r * 0.25, c[1] - up * n[1] * r * 0.25) for c, n, r in zip(C, Nn, R)]
    d.polygon(belly + mid[::-1], fill=(40, 42, 36, A(200)))
    # scales: transverse plates, a glossy sheen near the spine
    for i in range(1, len(C) - 2, 2):
        c, n, r = C[i], Nn[i], R[i]
        e1 = (c[0] + up * n[0] * r, c[1] + up * n[1] * r)
        e2 = (c[0] - up * n[0] * r * 0.3, c[1] - up * n[1] * r * 0.3)
        nx = C[i + 1]
        d.line([e1, (nx[0], nx[1]), e2], fill=(8, 9, 9, A(220)), width=max(1, SS // 2))
    gloss = [(c[0] + up * n[0] * r * 0.55, c[1] + up * n[1] * r * 0.55) for c, n, r in zip(C, Nn, R)]
    for i in range(len(gloss) - 6):
        d.line([gloss[i], gloss[i + 1]], fill=(70, 86, 72, A(170 * (1 - i / len(gloss)))), width=SS)
    # dorsal spikes along the upper edge, pointing back
    for k in range(2, 34, 3):
        c, n, r = C[k], Nn[k], R[k]
        u = pts[k][2]; h = (8 * (1 - u) + 3) * SS
        base1 = (c[0] + up * n[0] * r * 0.6, c[1] + up * n[1] * r * 0.6)
        nb = C[k - 2]; tx, ty = nb[0] - c[0], nb[1] - c[1]; m = math.hypot(tx, ty) or 1
        tip = (base1[0] + up * n[0] * h * 0.7 + tx / m * h * 0.8, base1[1] + up * n[1] * h * 0.7 + ty / m * h * 0.8 - h * 0.35)
        c2 = C[k + 1]; base2 = (c2[0] + up * n[0] * R[k + 1] * 0.6, c2[1] + up * n[1] * R[k + 1] * 0.6)
        d.polygon([base1, tip, base2], fill=(10, 11, 10, A(255)))
        d.line([base1, tip], fill=(90, 104, 86, A(150)), width=max(1, SS // 2))
    # the tip: a bony blade
    c, n = C[-1], Nn[-1]; cb = C[-5]
    tx, ty = c[0] - cb[0], c[1] - cb[1]; m = math.hypot(tx, ty) or 1
    w = 5 * SS
    d.polygon([(cb[0] + n[0] * w, cb[1] + n[1] * w), (c[0] + tx / m * 12 * SS, c[1] + ty / m * 12 * SS),
               (cb[0] - n[0] * w, cb[1] - n[1] * w)], fill=(14, 15, 14, A(255)))
    d.line([(cb[0] + up * n[0] * w, cb[1] + up * n[1] * w), (c[0] + tx / m * 12 * SS, c[1] + ty / m * 12 * SS)],
           fill=(110, 120, 104, A(160)), width=max(1, SS // 2))


def dust(img, t, alpha):
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(9):
        a = k / 9 * 2 * math.pi
        rr = 10 + 34 * t
        cx, cy = to_px(math.cos(a) * rr, math.sin(a) * rr, 6 + 10 * t)
        r = (7 + 9 * t) * SS
        d.ellipse((cx - r, cy - r * 0.7, cx + r, cy + r * 0.7), fill=(120, 104, 80, int(alpha * (1 - t))))


def root_mask():
    """the tail's root fades out near the pivot (the disciple's side)"""
    m = Image.new('L', (W * SS, H * SS))
    px, py = to_px(*PIVOT)
    md = m.load()
    for yy in range(0, H * SS, SS):
        for xx in range(0, W * SS, SS):
            dd = math.hypot((xx - px) / SS, (yy - py) / SS / ISO)
            v = int(255 * min(1, max(0, (dd - 30) / 45)))
            for a in range(SS):
                for b in range(SS):
                    md[xx + b, yy + a] = v
    return m


def frames():
    out = []
    mask = root_mask()
    hist = []
    for f in range(N):
        t = f / (N - 1)
        s = ease(min(1, t * 1.15))
        ang = A0 + (A1 - A0) * s
        speed = (A1 - A0) * 6 * s * (1 - s)                # derivative of ease, roughly
        bend = 0.55 * speed / (A1 - A0) + 0.12
        fade = 1.0 if t < 0.8 else max(0.0, 1 - (t - 0.8) / 0.2)
        img = Image.new('RGBA', (W * SS, H * SS))
        # dust when the tail crosses the target (angle ~ 0 relative to the target's direction)
        cross = math.atan2(0 - PIVOT[1], 0 - PIVOT[0])
        if ang > cross - 0.1:
            dust(img, min(1, (ang - cross + 0.1) / 0.9), 150 * fade)
        for k, (ha, hb) in enumerate(reversed(hist[-3:])):       # motion smear
            sm = Image.new('RGBA', img.size); draw_tail(sm, ha, hb, (0.28, 0.16, 0.08)[k] * fade)
            sm = sm.filter(ImageFilter.GaussianBlur(3 * SS))
            r, g, b, a = sm.split(); sm = Image.merge('RGBA', (r, g, b, Image.composite(a, Image.new('L', a.size), mask)))
            img.alpha_composite(sm)
        if fade > 0:
            tl = Image.new('RGBA', img.size); draw_tail(tl, ang, bend, fade)
            r, g, b, a = tl.split(); a = Image.composite(a, Image.new('L', a.size), mask)
            img.alpha_composite(Image.merge('RGBA', (r, g, b, a)))
        hist.append((ang, bend))
        out.append(img.resize((W, H), Image.LANCZOS))
    return out


if __name__ == '__main__':
    import sys
    fr = frames()
    prev = []
    for im in fr:
        g = Image.new('RGBA', (W, H), (58, 48, 36, 255))
        dg = ImageDraw.Draw(g)
        dg.ellipse((GX - 16, GY - 7, GX + 16, GY + 7), outline=(60, 200, 60, 255), width=2)   # the target's circle
        dg.rectangle((GX - 6, GY - 40, GX + 6, GY), fill=(150, 60, 50, 255))                   # a stand-in target
        g.alpha_composite(im)
        prev.append(g.convert('RGB').resize((W * 3, H * 3), Image.NEAREST))
    prev[0].save(sys.argv[1], save_all=True, append_images=prev[1:], duration=67, loop=0)
    print('ok')
