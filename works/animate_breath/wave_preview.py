"""Meta-Breath: Animation (level 9), preview (2026-12-23): the disciple
breathes a line of black acid that rises at its end into a living wave, a
giant ooze in the line breath's look (glossy black liquid, glowing acid-yellow
rim, yellow drops); it rolls toward an enemy and crashes on it.
Usage: wave_preview.py game|close out.gif"""
import math, os, sys
import numpy as np, cv2, cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G

YEL = (0.93, 0.80, 0.16); DEEP = (0.015, 0.02, 0.008); TOP = (0.07, 0.085, 0.03)
rng = np.random.default_rng(3)


def surface(W, H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def to_f(s, W, H):
    s.flush()
    a = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255
    rgb = np.where(a[..., 3:] > 0, a[..., :3] / np.maximum(a[..., 3:], 1e-4), 0)
    return np.dstack([rgb, a[..., 3:]])


def outline(c, x0, y0, L, H, t, lead=0.0, curl=1.0, face=1):
    """the wave's side outline, its foot at (x0, y0): a long back rising to a
    crest that curls forward; lead pushes the crest forward (the crash),
    curl 0..1 how much it is rolled over"""
    pts = []
    xb, xp = -L / 2, L * 0.18 + lead
    for i in range(25):                                       # the back
        s = i / 24; x = xb + (xp - xb) * s
        y = H * (0.07 + 0.85 * (1 - (1 - s) ** 1.4) ** 1.6) + 0.035 * H * math.sin(0.06 * x - 5 * t) * s
        pts.append((x, y))
    r0 = 0.27 * H * (0.7 + 0.3 * curl); cx, cy = xp + 1.25 * r0, pts[-1][1]
    for i in range(1, 22):                                    # the lip, rolled forward
        u = i / 21; ph = math.pi * (1 - (1.75 * curl + 0.25) * u)
        r = r0 * (1 - 0.55 * u)
        pts.append((cx + r * math.cos(ph) * 1.25, cy + r * math.sin(ph)))
    fx = xp + 0.32 * H + lead * 0.6; lx, ly = pts[-1]
    for i in range(1, 13):                                    # the face, under the lip, to the ground
        u = i / 12
        pts.append((lx + (fx - lx) * u ** 1.6 - 0.08 * H * math.sin(math.pi * u), ly * (1 - u) ** 1.2))
    c.new_path()
    for k, (x, y) in enumerate(pts):
        (c.move_to if k == 0 else c.line_to)(x0 + face * x, y0 - y)
    c.line_to(x0 + face * xb, y0); c.close_path()
    return pts, (cx, cy, r0), fx


def open_path(c, pts, x0, y0, face, k0=0, k1=None, dy=0.0):
    c.new_path()
    for k, (x, y) in enumerate(pts[k0:k1]):
        (c.move_to if k == 0 else c.line_to)(x0 + face * x, y0 - y + dy)


class Wave:
    def __init__(self, L, H):
        self.L, self.H = L, H
        self.bub = [[rng.uniform(-0.45, 0.25), rng.uniform(0, 1), rng.uniform(0.02, 0.05)] for _ in range(14)]
        self.drops = []

    def draw(self, c, glow, x0, y0, t, grow=1.0, lead=0.0, curl=1.0, eyes=1.0, face=1):
        if grow <= 0: return
        L, H = self.L * (0.45 + 0.55 * grow), self.H * grow
        c.save(); c.translate(x0, y0); c.scale(1, 0.45)               # the puddle at its foot
        c.arc(0, 0, L * 0.5, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*DEEP, 0.9); c.fill_preserve(); c.set_source_rgba(*YEL, 0.55); c.set_line_width(1.6); c.stroke()
        pts, (cx, cy, r0), fx = outline(c, x0, y0, L, H, t, lead, curl, face)
        g = cairo.LinearGradient(0, y0 - H * 1.1, 0, y0)
        g.add_color_stop_rgba(0, *TOP, 0.98); g.add_color_stop_rgba(1, *DEEP, 0.98)
        c.set_source(g); c.fill_preserve()
        c.save(); c.clip()                                            # lit from inside, at its edges
        for w, a in ((0.2, 0.08), (0.12, 0.12), (0.06, 0.2), (0.025, 0.35)):
            open_path(c, pts, x0, y0, face); c.set_source_rgba(*YEL, a); c.set_line_width(H * w); c.stroke()
        for b in self.bub:                                            # yellow bubbles rising inside
            b[1] = (b[1] + 0.012) % 1
            bx = x0 + face * b[0] * L; by = y0 - (0.05 + 0.75 * b[1]) * H
            c.arc(bx, by, b[2] * H * (0.6 + 0.4 * math.sin(6 * b[1])), 0, 2 * math.pi)
            c.set_source_rgba(*YEL, 0.75 * math.sin(math.pi * b[1])); c.fill()
        c.restore()
        open_path(c, pts, x0, y0, face)
        c.set_source_rgba(*YEL, 0.9); c.set_line_width(max(0.9, H * 0.012)); c.stroke()
        open_path(c, pts, x0, y0, face, 22, 36, dy=0.03 * H)                # the shine on the lip
        c.set_source_rgba(1, 0.98, 0.8, 0.55); c.set_line_width(max(1, H * 0.022)); c.stroke()
        for k in range(0, len(pts) - 1, 2): glow.append((x0 + face * pts[k][0], y0 - pts[k][1], H * 0.06, 0.5))
        c.new_path()                                                  # the shine along its back
        for k in range(4, 22):
            x, y = pts[k]; (c.move_to if k == 4 else c.line_to)(x0 + face * (x - 0.02 * L), y0 - y + 0.07 * H)
        c.set_source_rgba(1, 0.97, 0.7, 0.3); c.set_line_width(max(1, H * 0.02)); c.stroke()
        if eyes > 0:                                                  # two glowing slits under the crest
            for dx in (-0.02, 0.1):
                ex = x0 + face * (cx - 0.2 * H + dx * H); ey = y0 - cy + 0.42 * r0
                c.save(); c.translate(ex, ey); c.rotate(face * 0.25); c.scale(1, 0.4)
                c.arc(0, 0, 0.045 * H, 0, 2 * math.pi); c.restore()
                c.set_source_rgba(1, 0.92, 0.35, eyes); c.fill(); glow.append((ex, ey, 0.08 * H, 0.9 * eyes))
        lx, ly = pts[25]                                              # drops flung from the lip
        if rng.random() < 0.6 * grow:
            self.drops.append([x0 + face * lx, y0 - ly, face * rng.uniform(0.5, 2.0), rng.uniform(-2.2, -0.5), rng.uniform(1.2, 2.6), 0])
        for d in self.drops:
            if d[5] > 22: continue
            d[0] += d[2]; d[1] += d[3]; d[3] += 0.3; d[5] += 1
            if d[1] > y0 + 4: d[5] = 99; continue
            c.arc(d[0], d[1], d[4], 0, 2 * math.pi); c.set_source_rgba(*YEL, 0.9); c.fill()


def stream(c, glow, a, b, f, n0, n1, fade):
    """the line of black acid from the disciple's mouth to where it rises"""
    for k in range(18):
        u0 = (f - n0) / (n1 - n0) - k * 0.06
        if not 0 <= u0 <= 1: continue
        p = a + (b - a) * u0 + np.array([0, -14 * math.sin(math.pi * u0)])
        r = 5 + 4 * math.sin(k * 1.7) ** 2
        c.save(); c.translate(*p); c.scale(1.6, 1); c.arc(0, 0, r, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*DEEP, 0.95 * fade); c.fill_preserve(); c.set_source_rgba(*YEL, 0.85 * fade); c.set_line_width(1.3); c.stroke()
        glow.append((p[0], p[1], 7, 0.5 * fade))


def add_glow(img, glow, W, H):
    if not glow: return img
    m = np.zeros((H // 2, W // 2), np.float32)
    for x, y, r, a in glow: cv2.circle(m, (int(x / 2), int(y / 2)), max(1, int(r / 2)), a, -1, cv2.LINE_AA)
    m = cv2.resize(cv2.GaussianBlur(m, (0, 0), 3), (W, H))
    return img + m[..., None] * np.array([0.35, 0.28, 0.04], np.float32)


def comp(img, s, glow, W, H):
    lay = to_f(s, W, H); img = add_glow(img, glow, W, H)
    return img * (1 - lay[..., 3:]) + lay[..., :3] * lay[..., 3:]


def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)


def game(out):
    W, H = G.W, G.H
    NY = np.array([110.0, 400.0]); SP = np.array([330.0, 350.0]); EN = np.array([640.0, 260.0]); AL = np.array([200.0, 300.0])
    wave = Wave(120, 74); BG = G.ground(); frames = []
    STOP = EN + np.array([-95, 18])
    for f in range(140):
        t = f / 15
        img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1), (EN[0], EN[1], G.RED, 1)])
        s, c = surface(W, H); glow = []
        stream(c, glow, NY + np.array([12, -40]), SP + np.array([0, -10]), f, 2, 20, 1 - ease((f - 22) / 8))
        grow = ease((f - 12) / 22)
        u = ease((f - 52) / 36); pos = SP + (STOP - SP) * u                    # it rolls to the enemy
        bob = 0.08 * math.sin(f * 0.5) * (0 < u < 1)
        crash = ease((f - 92) / 8) - ease((f - 104) / 10)                      # it rises and crashes on him
        lead = 40 * ease((f - 92) / 8) * (1 - 0.3 * ease((f - 104) / 10))
        curl = 1 - 0.3 * crash + 0.5 * ease((f - 98) / 4) * (1 - ease((f - 106) / 10))
        Hs = 1 + bob + 0.25 * ease((f - 88) / 6) * (1 - ease((f - 98) / 4))
        wave.H = 74 * Hs
        wave.draw(c, glow, pos[0], pos[1], t, grow, lead, curl, eyes=ease((f - 30) / 8))
        if 99 <= f < 120:                                                       # the splash on him
            k = (f - 99) / 21
            for a in np.linspace(0, 2 * math.pi, 14, endpoint=False):
                r = 10 + 40 * k; q = EN + np.array([math.cos(a) * r, -40 + math.sin(a) * r * 0.6 + 60 * k * k])
                c.arc(q[0], q[1], 2.4 * (1 - k) + 0.8, 0, 2 * math.pi); c.set_source_rgba(*YEL, 0.9 * (1 - k)); c.fill()
            glow.append((EN[0], EN[1] - 40, 30 * (1 - k), 0.8 * (1 - k)))
        img = comp(img, s, glow, W, H)
        if 100 <= f < 126: img = G.text(img, EN[0] + 10, EN[1] - 90 - (f - 100), '-11', min(1, (126 - f) / 7))
        img = G.caption(img, 'Méta-souffle : animation (niveau 9)')
        frames.append(img)
    G.save(frames, out)


def close(out):
    W, H = 560, 320
    BG = np.zeros((H, W, 3), np.float32); BG[:] = (0.16, 0.15, 0.11)
    wave = Wave(300, 180); frames = []
    for f in range(60):
        s, c = surface(W, H); glow = []
        wave.H = 180 * (1 + 0.05 * math.sin(f / 60 * 4 * math.pi))
        wave.draw(c, glow, 260, 290, f / 15, 1.0, 0, 1.0, 1.0)
        frames.append(comp(BG.copy(), s, glow, W, H))
    G.W, G.H = W, H
    G.save(frames, out)


if __name__ == '__main__':
    {'game': game, 'close': close}[sys.argv[1]](sys.argv[2]); print('ok')
