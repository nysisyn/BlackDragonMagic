"""Nysi's dragon parts in world space (feet, x east, y north, z up), drawn
over the elf mage's frames. A body frame (shoulder point on screen, and the
body's right / up / forward axes in the world) places the wings, the tail and
the horns; standing, the axes come from the frame's direction; lying (dying,
dead, asleep), from the silhouette's long axis."""
import math
import numpy as np, cv2, cairocffi as cairo

PXF = 9.6                      # px per foot (the elf is about 5.4 ft, 52 px)
SS = 4
BONE = (0.045, 0.045, 0.04); BONE_HI = (0.36, 0.36, 0.30)
MEM_DARK = np.array([0.012, 0.03, 0.012]); MEM_LIT = np.array([0.20, 0.50, 0.11])
GLOW = np.array([0.45, 1.0, 0.25])
WING_SCALE = 0.8
SCALE = (0.07, 0.09, 0.07); SHEEN = (0.20, 0.36, 0.16); SPIKE = (0.62, 0.58, 0.46)
CLAW = (0.70, 0.68, 0.62); CLAW_T = (0.20, 0.20, 0.18)   # pale bone talons, dark points
HORN = (0.80, 0.80, 0.76); HORN_R = (0.58, 0.58, 0.56); HORN_D = (0.22, 0.22, 0.22); HORN_T = (0.12, 0.12, 0.12)   # pale grey bone, ridged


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


def wing_d(d, k=0.55):
    """the wings are turned towards the camera (a sprite artist's cheat), the
    far one more (k smaller), else it is a thin sliver from the side"""
    a = d * 22.5
    a = a * k if a <= 90 else 180 - (180 - a) * k
    return a / 22.5


def wing_local(side, o, flap, flap_tip=None):
    """one wing in body coordinates (right, up, forward), feet. flap_tip: the
    fingers' own sweep (they follow the arm a little late)"""
    if flap_tip is None: flap_tip = flap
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
    def rot(v, c0, ang):
        c, s_ = math.cos(ang * side), math.sin(ang * side)
        r, u, f = v - c0
        return np.array([r * c - u * s_, r * s_ + u * c, f]) + c0
    tips = [rot(t, wrist, flap_tip - flap) for t in tips]          # the fingers' lag, about the wrist
    P = lambda v: (rot(v, root, flap) - root) * WING_SCALE + root
    elbow, wrist = P(elbow), P(wrist); tips = [P(t) for t in tips]
    hip = root + (np.array([0.30 * side, -2.0, -0.35]) - root) * WING_SCALE
    bones = [(root, elbow, 0.24, 0.18), (elbow, wrist, 0.18, 0.13)] + [(wrist, t, 0.09, 0.025) for t in tips]
    seq = [elbow] + tips + [hip]; panels = []
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        mid = (a + b) / 2; inward = wrist + (mid - wrist) * (0.70 if 0 < i < len(seq) - 2 else 0.80)
        panels.append(('scallop', wrist, a, inward, b))
    panels += [('tri', root, elbow, wrist), ('tri', root, wrist, hip)]
    claws = [(wrist, wrist + (wrist - elbow) * 0.05 + np.array([0.10 * side, 0.42, 0.20]))]  # the thumb
    for t in tips:
        dv = t - wrist; claws.append((t, t + dv / np.linalg.norm(dv) * 0.22))
    joints = [(elbow, 0.13), (wrist, 0.11)]
    return bones, panels, claws, joints


def tail_local(phase, sway, ground, k=1.0):
    pts = []
    for i in range(22):
        u = i / 21
        r = ((2.4 * u ** 1.5) * (0.75 + 0.25 * math.sin(phase)) + sway * u ** 2) * k
        up = -2.0 + (ground + 0.15 + 2.0) * min(1.0, u / 0.45) ** 0.8
        f = -0.45 - 1.9 * u + 1.2 * u ** 2.4
        pts.append((np.array([r, up, f]), 0.36 * (1 - u) ** 0.85 + 0.035))
    return pts


def horn_local(side):
    """black dragon horns (2026-12-24, the user's wish): from the temples,
    up and back, then sweeping out and down round the head, the tips curving
    forwards beside the jaw; thick at the root, ridged"""
    P0 = np.array([0.13 * side, 0.10, -0.02]); P1 = np.array([0.40 * side, 0.40, -0.30])
    P2 = np.array([0.80 * side, 0.22, -0.05]); P3 = np.array([0.66 * side, -0.12, 0.45])
    pts = []
    for i in range(13):
        u = i / 12
        p = (1 - u) ** 3 * P0 + 3 * (1 - u) ** 2 * u * P1 + 3 * (1 - u) * u ** 2 * P2 + u ** 3 * P3
        pts.append((p, 0.20 * (1 - u) ** 0.9 + 0.03))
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
            if kind == 'circle':
                (x, y), r, col = data
                cx.arc(x, y, r, 0, 2 * math.pi); cx.set_source_rgba(*col, 1); cx.fill(); continue
            if kind == 'fillpoly':
                pts, col = data
                cx.move_to(*pts[0])
                for p in pts[1:]: cx.line_to(*p)
                cx.close_path(); cx.set_source_rgba(*col, 1); cx.fill(); continue
            if kind == 'poly':
                pts, a, grad = data
                if pts[0] == 'scallop':                         # wrist, a, control, b: a curved trailing edge
                    _, w0, p0, c0, p1 = pts
                    cx.move_to(*w0); cx.line_to(*p0)
                    q1 = (p0[0] + 2 / 3 * (c0[0] - p0[0]), p0[1] + 2 / 3 * (c0[1] - p0[1]))
                    q2 = (p1[0] + 2 / 3 * (c0[0] - p1[0]), p1[1] + 2 / 3 * (c0[1] - p1[1]))
                    cx.curve_to(*q1, *q2, *p1)
                else:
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
    light = np.array([-0.55, 0.15, 0.82]); light /= np.linalg.norm(light)   # from the top left, as the game's sprites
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
    view = np.array([0, -0.7, 0.7]); view /= np.linalg.norm(view)
    wax = frame.get('waxes_side', {})
    for side in (-1, 1):
        WA = wax.get(side, (WR, WU, WF))
        bones, panels, claws, joints = wing_local(side, frame['o'], frame['flap'], frame.get('flap_tip'))
        Sw = lambda v: S(v, (shx, shy), WA)
        base_dep = 10 * ws + (0.5 if wax and side == frame.get('near_side') else 0)
        for pan in panels:
            kind, verts = pan[0], pan[1:]
            pts = [Sw(v)[0] for v in verts]
            dep = base_dep + np.mean([S(v, (shx, shy))[1] for v in verts]) * 0.05
            q = [W(v, WA) for v in verts]
            n = np.cross(q[1] - q[0], q[2] - q[0]); n /= (np.linalg.norm(n) + 1e-9)
            if n @ view < 0: n = -n                               # the side we see
            dif = max(0.0, float(n @ light))
            through = max(0.0, -float(n @ light))                 # lit from behind: light passing through
            c0 = MEM_DARK + (lit_c - MEM_DARK) * (0.40 + 0.45 * dif + 0.55 * through)
            c1 = MEM_DARK + (lit_c - MEM_DARK) * (0.04 + 0.14 * dif + 0.20 * through + 0.3 * glow)
            g0 = pts[0]; g1 = tuple(np.mean(pts[1:], axis=0))
            L.items.append((dep, 'poly', (([kind] + pts) if kind == 'scallop' else pts, 0.95, ((g0, tuple(np.minimum(1, c0))), (g1, tuple(np.minimum(1, c1)))))))
            if kind == 'scallop':                                 # a vein to the middle of the scallop
                L.items.append((dep + 0.001, 'line', (pts[0], pts[2], 0.45, tuple(np.minimum(1, c0 * 1.25)))))
        for a, b, w0, w1 in bones:                                # tapered bones, lit along one edge
            (pa, da), (pb, db) = Sw(a), Sw(b)
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]; ln = math.hypot(dx, dy) + 1e-9; nx, ny = -dy / ln, dx / ln
            r0, r1 = max(0.5, w0 * PXF * 0.5), max(0.35, w1 * PXF * 0.5)
            poly = [(pa[0] + nx * r0, pa[1] + ny * r0), (pb[0] + nx * r1, pb[1] + ny * r1), (pb[0] - nx * r1, pb[1] - ny * r1), (pa[0] - nx * r0, pa[1] - ny * r0)]
            L.items.append((base_dep + 0.02, 'fillpoly', (poly, BONE)))
            hi = [(pa[0] - nx * r0 * 0.3 * (1 if ny > 0 else -1), pa[1] - abs(ny) * r0 * 0.3 - 0.2), (pb[0] - nx * r1 * 0.3 * (1 if ny > 0 else -1), pb[1] - abs(ny) * r1 * 0.3 - 0.2)]
            L.items.append((base_dep + 0.021, 'line', (hi[0], hi[1], max(0.35, r1 * 0.6), BONE_HI)))
        for (pc, r) in joints:
            (pj, dj) = Sw(pc)
            L.items.append((base_dep + 0.022, 'circle', (pj, max(0.7, r * PXF * 0.5), BONE)))
        for a, b in claws:
            (pa, da), (pb, db) = Sw(a), Sw(b)
            L.items.append((base_dep + 0.023, 'line', (pa, pb, 0.8, SPIKE)))
    if frame.get('tail') is not None:
        ph, sw, gr = frame['tail']
        tp = tail_local(ph, sw, gr, frame.get('tail_k', 1.0))
        tside = frame.get('tail_side', 0)
        for (p, w), (q, w2) in zip(tp[:-1], tp[1:]):
            (pa, da), (pb, db) = S(p, (shx, shy)), S(q, (shx, shy))
            dep = (da + db) / 2 - 0.3 if tside == 0 else 10 * tside
            L.items.append((dep, 'line', (pa, pb, max(0.9, w * PXF), SCALE)))
            L.items.append((dep + 0.001, 'line', ((pa[0], pa[1] - w * PXF * 0.25), (pb[0], pb[1] - w2 * PXF * 0.25), max(0.5, w * PXF * 0.35), SHEEN)))
        (pa, da), (pb, db) = S(tp[-3][0], (shx, shy)), S(tp[-1][0], (shx, shy))   # a spade at the tip
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]; ln = math.hypot(dx, dy) + 1e-9; ux_, uy_ = dx / ln, dy / ln
        sp = 2.2; tip = (pb[0] + ux_ * sp * 1.4, pb[1] + uy_ * sp * 1.4)
        spade = [(pb[0] - uy_ * sp, pb[1] + ux_ * sp), tip, (pb[0] + uy_ * sp, pb[1] - ux_ * sp), (pb[0] - ux_ * sp * 0.4, pb[1] - uy_ * sp * 0.4)]
        dep = db - 0.3 if tside == 0 else 10 * tside + 0.003
        L.items.append((dep, 'fillpoly', (spade, SCALE)))
        for i in range(2, 19, 2):
            p, w = tp[i]; q = p + np.array([0, 0.24 * (1 - i / 21), 0])
            (pa, da), (pb, db) = S(p, (shx, shy)), S(q, (shx, shy))
            dep = da - 0.29 if tside == 0 else 10 * tside + 0.002
            L.items.append((dep, 'line', (pa, pb, 0.9, SPIKE)))
    if frame.get('horns'):
        hx, hy = frame['head']
        for side in (-1, 1):
            hp = horn_local(side)
            for j, ((p, w), (q, w2)) in enumerate(zip(hp[:-1], hp[1:])):
                (pa, da), (pb, db) = S(p, (hx, hy + 2.5)), S(q, (hx, hy + 2.5))
                dep = 50 + (da + db) / 2
                L.items.append((dep, 'line', (pa, pb, max(1.0, w * PXF), HORN_D)))
                band = HORN if j % 2 == 0 else HORN_R                  # the ridges, in bands
                L.items.append((dep + 0.001, 'line', ((pa[0], pa[1] - 0.25), (pb[0], pb[1] - 0.25), max(0.55, w * PXF * 0.6), band)))
            (pt, dt) = S(hp[-1][0], (hx, hy + 2.5))                   # a dark tip
            L.items.append((50.01 + dt, 'circle', (pt, 0.6, HORN_T)))
