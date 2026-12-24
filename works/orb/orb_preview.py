"""Meta-Breath: Orb, preview (2026-12-23): a small ball of black dragon acid,
liquid (it wobbles, a drop trail behind it), thrown at the target like Melf's
Minute Meteors (3 a round); it bursts on the creature hit (1d4 + 2 acid).
Usage: orb_preview.py game|close out.gif"""
import math, os, sys
import numpy as np, cv2, cairocffi as cairo
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G

rng = np.random.default_rng(7)
CORE, BODY, RIM, EDGE = (0.02, 0.02, 0.01), (0.10, 0.085, 0.02), (0.75, 0.63, 0.19), (0.95, 0.85, 0.45)   # the line breath's acid yellow (2026-12-24; green before)


def surface(W, H):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); return s, cairo.Context(s)


def to_f(s, W, H):
    s.flush()
    a = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255
    rgb = np.where(a[..., 3:] > 0, a[..., :3] / np.maximum(a[..., 3:], 1e-4), 0)  # straight colours
    return np.dstack([rgb, a[..., 3:]])


def blob(c, x, y, R, ang, t):
    """the orb's outline: round, a little stretched behind (it flies), wobbling"""
    c.save(); c.translate(x, y); c.rotate(ang)
    n = 48
    for i in range(n + 1):
        th = 2 * math.pi * i / n
        r = R * (1 + 0.09 * math.sin(3 * th + 6.0 * t) + 0.06 * math.sin(2 * th - 8.0 * t))
        px = r * math.cos(th) * (1 + 0.4 * max(0.0, -math.cos(th)) ** 2)
        py = r * math.sin(th) * 0.9
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.close_path(); c.restore()


def orb(c, x, y, R, ang, t):
    blob(c, x, y, R, ang, t)
    g = cairo.RadialGradient(x + 0.25 * R * math.cos(ang), y + 0.25 * R * math.sin(ang) - 0.1 * R, 0,
                             x, y, R * 1.15)
    g.add_color_stop_rgba(0.0, *CORE, 0.97); g.add_color_stop_rgba(0.55, *BODY, 0.95)
    g.add_color_stop_rgba(0.85, *RIM, 0.92); g.add_color_stop_rgba(1.0, *EDGE, 0.9)
    c.set_source(g); c.fill_preserve()
    c.set_source_rgba(*EDGE, 0.8); c.set_line_width(max(0.6, R * 0.08)); c.stroke()
    for k in range(2):                                   # bubbles inside
        a = 2.1 * k + 3.0 * t; rr = R * (0.35 + 0.15 * k)
        c.arc(x + rr * math.cos(a) * 0.8, y + rr * math.sin(a) * 0.6, R * (0.12 - 0.03 * k), 0, 2 * math.pi)
        c.set_source_rgba(*RIM, 0.65); c.fill()
    c.save(); c.translate(x - 0.35 * R, y - 0.4 * R); c.rotate(-0.6); c.scale(1, 0.5)   # the light, from above
    c.arc(0, 0, R * 0.3, 0, 2 * math.pi); c.restore()
    c.set_source_rgba(0.95, 1, 0.85, 0.75); c.fill()


class Flight:
    """one orb from a to b (screen points), its drops, then its burst"""
    def __init__(self, a, b, t0, frames, R, ground_y):
        self.a, self.b, self.t0, self.n, self.R, self.gy = np.array(a), np.array(b), t0, frames, R, ground_y
        self.drops = []; self.splash = None
        d = self.b - self.a; self.ang = math.atan2(d[1], d[0])

    def step(self, f, c, glow):
        u = (f - self.t0) / self.n
        R = self.R
        if 0 <= u < 1:
            arc = -math.sin(math.pi * u) * 18 * R / 6               # a light arc, thrown
            p = self.a + (self.b - self.a) * u + np.array([0, arc])
            back = -np.array([math.cos(self.ang), math.sin(self.ang)])
            for _ in range(2):
                self.drops.append([p[0] + back[0] * R * 1.2, p[1] + back[1] * R * 1.2,
                                   rng.normal(0, 0.25) * R / 6, rng.normal(-0.2, 0.25) * R / 6,
                                   rng.uniform(0.25, 0.45) * R, 7])
            glow.append((p[0], p[1], R * 2.2, 0.55))
            self.p = p
        elif u >= 1 and self.splash is None:
            self.splash = self.make_splash(self.b)
        for d in self.drops:                                         # the trail
            if d[5] <= 0: continue
            d[0] += d[2]; d[1] += d[3]; d[3] += 0.18 * R / 6; d[5] -= 1
            c.arc(d[0], d[1], d[4] * d[5] / 7, 0, 2 * math.pi)
            c.set_source_rgba(*RIM, 0.85 * d[5] / 7); c.fill()
        if 0 <= u < 1:
            orb(c, self.p[0], self.p[1], R, self.ang, (f - self.t0) / 15)
        if self.splash is not None: self.draw_splash(f, c, glow)

    def make_splash(self, p):
        k = 22
        return dict(t=0, p=p.copy(), d=[[p[0], p[1], math.cos(a) * s, math.sin(a) * s * 0.6 - rng.uniform(1, 3) * self.R / 6,
                                       rng.uniform(0.12, 0.26) * self.R, 0]
                                      for a, s in zip(rng.uniform(0, 2 * math.pi, k), rng.uniform(1.0, 3.2, k) * self.R / 6)],
                    smoke=[[p[0] + rng.normal(0, 0.6) * self.R, p[1] + rng.normal(0, 0.4) * self.R, rng.uniform(0.6, 1.2)]
                           for _ in range(6)])

    def draw_splash(self, f, c, glow):
        s = self.splash; t = s['t']; s['t'] += 1; R = self.R; p = s['p']
        if t > 26: return
        if t < 5:                                            # the ball bursts
            k = t / 5
            c.arc(p[0], p[1], R * (1 + 1.8 * k), 0, 2 * math.pi)
            c.set_source_rgba(*RIM, 0.7 * (1 - k)); c.set_line_width(R * 0.5 * (1 - k)); c.stroke()
            glow.append((p[0], p[1], R * (2.5 + 3 * k), 0.9 * (1 - k)))
        for d in s['d']:                                     # drops, to the ground
            if d[5] or t > 20: continue
            d[0] += d[2]; d[1] += d[3]; d[3] += 0.32 * R / 6
            if d[1] > self.gy + rng.uniform(-4, 4): d[5] = 1
            c.arc(d[0], d[1], d[4], 0, 2 * math.pi); c.set_source_rgba(*RIM, 0.9); c.fill()
        a = max(0, min(1, (t - 2) / 4)) * max(0, min(1, (26 - t) / 10))
        for k_, (dx, dy, r) in enumerate(((0, 0, 1.0), (-1.3, 0.3, 0.55), (1.4, -0.2, 0.45))):   # the splat, on him
            c.save(); c.translate(p[0] + dx * R, p[1] + dy * R + 0.4 * R * min(1, t / 8)); c.scale(1, 0.75)
            c.arc(0, 0, R * r * (0.9 + 0.3 * min(1, t / 6)), 0, 2 * math.pi); c.restore()
            c.set_source_rgba(*BODY, 0.85 * a); c.fill()
            c.save(); c.translate(p[0] + (dx - 0.2 * r) * R, p[1] + (dy - 0.15 * r) * R + 0.4 * R * min(1, t / 8)); c.scale(1, 0.5)
            c.arc(0, 0, R * r * 0.35, 0, 2 * math.pi); c.restore(); c.set_source_rgba(*RIM, 0.55 * a); c.fill()
        for sm in s['smoke']:                                # it eats: smoke
            if t < 6: continue
            k = (t - 6) / 20
            c.arc(sm[0], sm[1] - k * 3 * R, R * sm[2] * (0.4 + k), 0, 2 * math.pi)
            c.set_source_rgba(0.55, 0.62, 0.45, 0.35 * (1 - k)); c.fill()


def add_glow(img, glow, W, H):
    if not glow: return img
    m = np.zeros((H, W), np.float32)
    for x, y, r, a in glow: cv2.circle(m, (int(x), int(y)), max(1, int(r)), a, -1, cv2.LINE_AA)
    m = cv2.GaussianBlur(m, (0, 0), max(1.5, max(g[2] for g in glow) * 0.5))
    return img + m[..., None] * np.array([0.22, 0.45, 0.05], np.float32)


def game(out):
    W, H = G.W, G.H
    NY = np.array([150.0, 390.0]); EN = np.array([610.0, 215.0]); EN2 = np.array([680.0, 330.0]); AL = np.array([260.0, 300.0])
    hand = NY + np.array([10, -40]); chest = lambda q: q + np.array([0, -38])
    throws = [Flight(hand, chest(EN), 6 + 30 * k, 14, 8, EN[1]) for k in range(3)]
    BG = G.ground(); frames = []; hits = [6 + 30 * k + 14 for k in range(3)]; dmg = [5, 3, 6]
    for f in range(6 + 90 + 10):
        img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1), (EN[0], EN[1], G.RED, 1), (EN2[0], EN2[1], G.RED, 1)])
        s, c = surface(W, H); glow = []
        for th in throws: th.step(f, c, glow)
        lay = to_f(s, W, H)
        img = add_glow(img, glow, W, H)
        img = img * (1 - lay[..., 3:]) + lay[..., :3] * lay[..., 3:]
        for h, d in zip(hits, dmg):
            t = f - h
            if 0 <= t < 22:
                img = G.text(img, EN[0] + 8, EN[1] - 80 - t, '-%d' % d, min(1, (22 - t) / 7))
        img = G.caption(img, 'Orbe : %d / 5' % (5 - sum(f >= 6 + 30 * k for k in range(3))))
        frames.append(img)
    G.save(frames, out)


def close(out):
    W, H = 640, 300
    BG = np.zeros((H, W, 3), np.float32); BG[:] = (0.16, 0.15, 0.11)
    fl = Flight((60, 140), (520, 150), 3, 30, 26, 250)
    frames = []
    for f in range(3 + 30 + 30):
        s, c = surface(W, H); glow = []
        fl.step(f, c, glow)
        lay = to_f(s, W, H)
        img = add_glow(BG.copy(), glow, W, H)
        img = img * (1 - lay[..., 3:]) + lay[..., :3] * lay[..., 3:]
        frames.append(img)
    G.W, G.H = W, H
    G.save(frames, out)


def chain(out):
    """Chain version (2026-12-23): the orb bursts on the first enemy, drops
    fly to the other enemies within 10 ft. (85 by the game's scale), one per
    Magic Missile it would have (level 9: 4 jumps); allies and the enemy
    farther away untouched; 1d4 acid each, save vs. Breath for half."""
    W, H = G.W, G.H
    NY = np.array([140.0, 400.0]); EN = np.array([540.0, 230.0])
    at = lambda a, r: EN + np.array([math.cos(a) * r, math.sin(a) * r * 0.75])
    jumps = [at(-0.4, 82), at(0.9, 80), at(2.3, 78), at(3.9, 84)]
    far = at(0.2, 190); ally = at(2.9, 150)
    chest = lambda q: q + np.array([0, -38])
    hand = NY + np.array([10, -40])
    T0, FLY = 6, 14; HIT = T0 + FLY
    main = Flight(hand, chest(EN), T0, FLY, 8, EN[1])
    hops = [Flight(chest(EN), chest(j), HIT + 2, 8, 5, j[1]) for j in jumps]
    dmg = [('-3', None), ('-4', 0), ('-2', 1), ('Résiste -1', 2), ('-3', 3)]
    BG = G.ground(); frames = []
    for f in range(HIT + 2 + 8 + 34):
        img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (EN[0], EN[1], G.RED, 1), (far[0], far[1], G.RED, 1),
                                   (ally[0], ally[1], G.BLUE, 1)] + [(j[0], j[1], G.RED, 1) for j in jumps])
        s, c = surface(W, H); glow = []
        main.step(f, c, glow)
        for h in hops: h.step(f, c, glow)
        if HIT <= f < HIT + 10:                              # the 10-ft. reach, a faint ring
            k = (f - HIT) / 10
            c.save(); c.translate(EN[0], EN[1]); c.scale(1, 0.75); c.arc(0, 0, 85 * (0.3 + 0.7 * k), 0, 2 * math.pi); c.restore()
            c.set_source_rgba(*RIM, 0.35 * (1 - k)); c.set_line_width(2); c.stroke()
        lay = to_f(s, W, H)
        img = add_glow(img, glow, W, H)
        img = img * (1 - lay[..., 3:]) + lay[..., :3] * lay[..., 3:]
        for txt, k in dmg:
            q = EN if k is None else jumps[k]; h = HIT if k is None else HIT + 2 + 8
            t = f - h
            if 0 <= t < 24: img = G.text(img, q[0] + (8 - 70 * (len(txt) > 4)), q[1] - 80 - t, txt, min(1, (24 - t) / 7))
        img = G.caption(img, 'Orbe, niveau 9 : 5 cibles')
        frames.append(img)
    G.save(frames, out)


if __name__ == '__main__':
    {'game': game, 'close': close, 'chain': chain}[sys.argv[1]](sys.argv[2]); print('ok')
