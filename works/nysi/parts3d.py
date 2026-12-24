"""Nysi's dragon parts in world space (feet, x east, y north, z up), drawn
over the elf mage's frames. A body frame (shoulder point on screen, and the
body's right / up / forward axes in the world) places the wings, the tail and
the horns; standing, the axes come from the frame's direction; lying (dying,
dead, asleep), from the silhouette's long axis."""
import math
import numpy as np, cv2, cairocffi as cairo

PXF = 9.6                      # px per foot (the elf is about 5.4 ft, 52 px)
SS = 4
BONE = (0.05, 0.05, 0.045); BONE_HI = (0.30, 0.30, 0.26)
MEM_DARK = np.array([0.012, 0.03, 0.012]); MEM_LIT = np.array([0.20, 0.50, 0.11])
GLOW = np.array([0.45, 1.0, 0.25])
WING_SCALE = 0.8
SCALE = (0.07, 0.09, 0.07); SHEEN = (0.20, 0.36, 0.16); SPIKE = (0.62, 0.58, 0.46)
HORN = (0.62, 0.56, 0.44)


def proj(w):
    """world (x east, y north, z up) offset -> screen offset, depth (towards the camera)"""
    return w[0] * PXF, -(w[2] * 0.92 + w[1] * 0.70) * PXF, -w[1]


def ground_from_screen(dx, dy):
    """a screen vector on the ground -> world vector"""
    return np.array([dx / PXF, -dy / (0.70 * PXF), 0.0])


def facing_axes(d):
    a = math.radians(d * 22.5)
    f = np.array([-math.sin(a), -math.cos(a), 0.0]); r = np.array([f[1], -f[0], 0.0])
    return r, np.array([0, 0, 1.0]), f


def wing_d(d):
    a = d * 22.5
    a = a * 0.55 if a <= 90 else 180 - (180 - a) * 0.55
    return a / 22.5


def wing_local(side, o, flap):
    """one wing in body coordinates (right, up, forward), feet"""
    root = np.array([0.32 * side, 0.0, -0.40])
    spread = 0.55 + 0.45 * o
    elbow = root + np.array([1.05 * side * spread, 0.75 + 0.25 * o - 0.9 * (1 - o), -0.25 - 0.35 * (1 - o)])
    wrist = elbow + np.array([1.0 * side * spread, 1.05 * (0.7 + 0.3 * o) - 1.0 * (1 - o), 0.05 - 0.2 * (1 - o)])
    tips = []
    for k, (ang, ln) in enumerate(((60, 2.5), (25, 3.0), (-10, 2.7), (-42, 2.1))):
        a = math.radians(ang * (0.6 + 0.4 * o) - 70 * (1 - o))
        dirv = np.array([math.cos(a) * side * spread * 1.2, math.sin(a) - 0.3, -0.12 - 0.04 * k - 0.4 * (1 - o)])
        dirv /= np.linalg.norm(dirv)
        tips.append(wrist + dirv * ln * (0.55 + 0.45 * o))
    c, s_ = math.cos(flap * side), math.sin(flap * side)
    def P(v):
        r, u, f = v - root
        return np.array([r * c - u * s_, r * s_ + u * c, f]) * WING_SCALE + root
    elbow, wrist = P(elbow), P(wrist); tips = [P(t) for t in tips]
    hip = root + (np.array([0.30 * side, -2.0, -0.35]) - root) * WING_SCALE
    bones = [(root, elbow, 0.20), (elbow, wrist, 0.16)] + [(wrist, t, 0.08) for t in tips]
    seq = [elbow] + tips + [hip]; panels = []
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        mid = (a + b) / 2; inward = wrist + (mid - wrist) * 0.78
        panels.append((wrist, a, inward, b))
    panels += [(root, elbow, wrist), (root, wrist, hip)]
    claw = (wrist, wrist + np.array([0.15 * side, 0.45, 0.25]))
    return bones, panels, claw


def tail_local(phase, sway, ground):
    pts = []
    for i in range(22):
        u = i / 21
        r = (2.4 * u ** 1.5) * (0.75 + 0.25 * math.sin(phase)) + sway * u ** 2
        up = -2.0 + (ground + 0.15 + 2.0) * min(1.0, u / 0.45) ** 0.8
        f = -0.45 - 1.9 * u + 1.2 * u ** 2.4
        pts.append((np.array([r, up, f]), 0.36 * (1 - u) ** 0.85 + 0.035))
    return pts


def horn_local(side):
    pts = []
    for i in range(9):
        u = i / 8; a = 3.4 * u
        r = 0.14 * side + side * (0.10 * u + 0.10 * math.sin(a))
        up = 0.06 + 0.22 * math.sin(min(a, 2.2))
        f = -0.04 - 0.36 * (1 - math.cos(min(a, 2.6))) * 0.6
        pts.append((np.array([r, up, f]), 0.11 * (1 - u) + 0.025))
    return pts


class Layers:
    def __init__(self, W, H):
        self.W, self.H = W, H; self.items = []

    def render(self, which):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W * SS, self.H * SS)
        cx = cairo.Context(surf); cx.scale(SS, SS)
        for dep, kind, data in sorted(self.items, key=lambda e: e[0]):
            if (which == 'back') != (dep < 0):
                continue
            if kind == 'poly':
                pts, a, grad = data
                cx.move_to(*pts[0])
                for p in pts[1:]: cx.line_to(*p)
                cx.close_path()
                (g0, c0), (g1, c1) = grad
                pat = cairo.LinearGradient(*g0, *g1)
                pat.add_color_stop_rgba(0, *c0, a); pat.add_color_stop_rgba(1, *c1, a)
                cx.set_source(pat); cx.fill()
            else:
                p, q, w, col = data
                cx.move_to(*p); cx.line_to(*q); cx.set_line_width(w); cx.set_line_cap(cairo.LINE_CAP_ROUND)
                cx.set_source_rgba(*col, 1); cx.stroke()
        a = np.frombuffer(surf.get_data(), np.uint8).reshape(self.H * SS, self.W * SS, 4).astype(np.float32) / 255
        a = cv2.resize(a, (self.W, self.H), interpolation=cv2.INTER_AREA)
        rgb = a[..., [2, 1, 0]]; al = a[..., 3:]
        ring = np.clip(cv2.dilate(al[..., 0], np.ones((3, 3), np.uint8)) - al[..., 0], 0, 1)[..., None] * 0.85
        rgb = rgb + np.array([0.01, 0.02, 0.01]) * ring * (1 - al); al = al + ring * (1 - al)
        return np.concatenate([np.where(al > 1e-4, rgb / np.maximum(al, 1e-4), 0), al], -1)


def draw(L, frame):
    """frame: dict with
      shoulder, head: screen points; axes: (R, U, F) world vectors (body frame);
      waxes: the wings' axes (standing: turned towards the camera);
      wings_side: -1 behind the body, +1 in front, 0 by depth;
      o, flap, glow: wing pose; tail: (phase, sway, ground); horns: bool"""
    R, U, F = frame['axes']; WR, WU, WF = frame.get('waxes', frame['axes'])
    shx, shy = frame['shoulder']
    light = np.array([-0.4, -0.45, 0.8]); light /= np.linalg.norm(light)
    def W(loc, axes):
        r, u, f = loc; a, b, c = axes
        return a * r + b * u + c * f
    def S(loc, base, axes=(R, U, F)):
        w = W(loc, axes); sx, sy, dep = proj(w)
        if frame.get('flat'):                                   # lying: nothing below the ground
            w2 = w.copy(); w2[2] = max(w2[2], -frame['ground_z']); sx, sy, dep = proj(w2)
        return (base[0] + sx, base[1] + sy), dep
    ws = frame.get('wings_side', -1); glow = frame.get('glow', 0.0)
    lit_c = MEM_LIT + (GLOW - MEM_LIT) * glow
    for side in (-1, 1):
        bones, panels, claw = wing_local(side, frame['o'], frame['flap'])
        for pan in panels:
            pts = [S(v, (shx, shy), (WR, WU, WF)) for v in pan]
            dep = 10 * ws + np.mean([S(v, (shx, shy))[1] for v in pan]) * 0.1
            n = np.cross(W(pan[1] - pan[0], (WR, WU, WF)), W(pan[2] - pan[0], (WR, WU, WF))); n /= (np.linalg.norm(n) + 1e-9)
            lit = abs(float(n @ light))
            c0 = MEM_DARK + (lit_c - MEM_DARK) * (0.45 + 0.40 * lit)
            c1 = MEM_DARK + (lit_c - MEM_DARK) * (0.02 + 0.12 * lit + 0.3 * glow)
            g0 = pts[0][0]; g1 = tuple(np.mean([p[0] for p in pts[1:]], axis=0))
            L.items.append((dep, 'poly', ([p[0] for p in pts], 0.9, ((g0, tuple(c0)), (g1, tuple(c1))))))
            if len(pan) == 4:
                L.items.append((dep + 0.001, 'line', (pts[0][0], pts[2][0], 0.5, tuple(np.minimum(1, lit_c * 1.15)))))
        for a, b, w in bones:
            (pa, da), (pb, db) = S(a, (shx, shy), (WR, WU, WF)), S(b, (shx, shy), (WR, WU, WF))
            dep = 10 * ws - 0.02
            L.items.append((dep, 'line', (pa, pb, max(0.9, w * PXF * 0.55), BONE)))
            L.items.append((dep + 0.001, 'line', (pa, pb, max(0.4, w * PXF * 0.18), BONE_HI)))
        (pa, da), (pb, db) = S(claw[0], (shx, shy), (WR, WU, WF)), S(claw[1], (shx, shy), (WR, WU, WF))
        L.items.append((10 * ws - 0.02, 'line', (pa, pb, 1.1, SPIKE)))
    if frame.get('tail') is not None:
        ph, sw, gr = frame['tail']
        tp = tail_local(ph, sw, gr)
        tside = frame.get('tail_side', 0)
        for (p, w), (q, w2) in zip(tp[:-1], tp[1:]):
            (pa, da), (pb, db) = S(p, (shx, shy)), S(q, (shx, shy))
            dep = (da + db) / 2 - 0.3 if tside == 0 else 10 * tside
            L.items.append((dep, 'line', (pa, pb, max(0.9, w * PXF), SCALE)))
            L.items.append((dep + 0.001, 'line', ((pa[0], pa[1] - w * PXF * 0.25), (pb[0], pb[1] - w2 * PXF * 0.25), max(0.5, w * PXF * 0.35), SHEEN)))
        for i in range(2, 19, 2):
            p, w = tp[i]; q = p + np.array([0, 0.24 * (1 - i / 21), 0])
            (pa, da), (pb, db) = S(p, (shx, shy)), S(q, (shx, shy))
            dep = da - 0.29 if tside == 0 else 10 * tside + 0.002
            L.items.append((dep, 'line', (pa, pb, 0.9, SPIKE)))
    if frame.get('horns'):
        hx, hy = frame['head']
        for side in (-1, 1):
            hp = horn_local(side)
            for (p, w), (q, w2) in zip(hp[:-1], hp[1:]):
                (pa, da), (pb, db) = S(p, (hx, hy + 2.5)), S(q, (hx, hy + 2.5))
                L.items.append((50 + (da + db) / 2, 'line', (pa, pb, max(0.7, w * PXF), HORN)))
