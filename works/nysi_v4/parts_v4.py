"""Nysi V4 (2026-12-25, the user's pictures and wishes): the dragon parts and
the effects drawn over the game's male elf (monk) frames, as a tiny 3D
model per frame (world: feet, x east, y north, z up; body frame: right, up,
forward).

  - great wings, higher than the head: black spiked bones, four fingers,
    hooked claws, ragged olive membranes shaded with black, an emerald energy ('em' 0..1)
    spreading through them from the body while he casts, first along the
    fingers, then into the membranes, never to the ragged edge;
  - ivory ram's horns from the sides of the face, curling forward, and a
    bone crown;
  - a thick black spiked tail;
  - effects: claw streaks, a bite's fangs, the throat charging with acid.
Black, green and ivory only: no bronze, no gold."""
import math
import numpy as np, cv2, cairocffi as cairo

PXF = 9.6                      # px per foot (the elf is about 5.4 ft, 52 px)
SS = 4
BONE = (0.045, 0.055, 0.04); BONE_HI = (0.36, 0.41, 0.31); CLAW = (0.10, 0.10, 0.09)
OLIVE = (np.array([0.050, 0.065, 0.018]), np.array([0.42, 0.50, 0.15]))
ENERGY = (0.05, 0.72, 0.30); ENERGY_HI = (0.20, 0.98, 0.48)      # the emerald energy
IVORY = (0.88, 0.84, 0.70); IVORY_D = (0.40, 0.36, 0.27); BLACK = np.array([0.018, 0.022, 0.010])
WING_SCALE = 0.95
NEAR_SWEEP = 0.35                                            # the near wing beats less: it never turns edge-on
SCALE = (0.07, 0.09, 0.07); SHEEN = (0.20, 0.36, 0.16); SPIKE = (0.42, 0.56, 0.26)
HORN_D = (0.30, 0.26, 0.18); HORN = (0.90, 0.86, 0.72); HORN_HI = (1.0, 0.98, 0.88)
ACID = (0.45, 1.0, 0.25); ACID_HI = (0.85, 1.0, 0.70)


def proj(w):
    """world (x east, y north, z up) offset -> screen offset, depth (towards the camera)"""
    return w[0] * PXF, -(w[2] * 0.92 + w[1] * 0.70) * PXF, -w[1]


def ground_from_screen(dx, dy):
    return np.array([dx / PXF, -dy / (0.70 * PXF), 0.0])


def facing_axes(d):
    a = math.radians(d * 22.5)
    f = np.array([-math.sin(a), -math.cos(a), 0.0]); r = np.array([f[1], -f[0], 0.0])
    return r, np.array([0, 0, 1.0]), f


def wing_d(d, k=0.55):
    """the wings turned towards the camera (a sprite artist's cheat)"""
    a = d * 22.5
    a = a * k if a <= 90 else 180 - (180 - a) * k
    return a / 22.5


def _smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def _rot_u(v, c0, ang):
    """turn v about the vertical (up) axis through c0, towards forward for ang > 0 on the right"""
    c, s = math.cos(ang), math.sin(ang)
    r, u, f = v - c0
    return np.array([r * c - f * s, u, r * s + f * c]) + c0


# the wing's key poses: elbow and wrist from the root, the three fingers' angles
# in the wing's plane (degrees from the outward horizontal) and their sweep back
FINGERS = (4.3, 4.5, 4.0, 3.2)                               # their lengths, feet
POSES = {0.0: dict(elbow=(0.26, 0.60, -0.32), wrist=(0.16, 1.05, -0.08), ang=(-80, -87, -93, -99), back=(-0.10, -0.13, -0.16, -0.19)),
         0.3: dict(elbow=(0.55, 0.52, -0.30), wrist=(0.42, 1.10, -0.04), ang=(-60, -74, -87, -99), back=(-0.08, -0.11, -0.14, -0.17)),
         1.0: dict(elbow=(0.85, 0.60, -0.20), wrist=(1.00, 0.95, 0.10), ang=(32, -2, -34, -66), back=(-0.06, -0.09, -0.12, -0.15))}


def _pose(o):
    ks = sorted(POSES)
    o = min(max(o, 0.0), 1.0)
    for a, b in zip(ks[:-1], ks[1:]):
        if o <= b:
            t = _smooth((o - a) / (b - a)); A, B = POSES[a], POSES[b]
            return {k: tuple(x + (y - x) * t for x, y in zip(A[k], B[k])) for k in A}
    return POSES[ks[-1]]


def wing_local(side, o, flap=0.0, sweep=0.0):
    """one wing in body coordinates (right, up, forward), feet.
    o: 0 folded .. 0.3 half folded .. 1 open; flap: a beat about the shoulder;
    sweep: turned forward about the shoulder (radians, the wing strike)"""
    P = _pose(o)
    root = np.array([0.30 * side, 0.05, -0.38])
    elbow = root + np.array(P['elbow']) * np.array([side, 1, 1])
    wrist = elbow + np.array(P['wrist']) * np.array([side, 1, 1])
    tips = []
    for ang, ln, bk in zip(P['ang'], FINGERS, P['back']):
        a = math.radians(ang)
        dv = np.array([math.cos(a) * side, math.sin(a), bk]); dv /= np.linalg.norm(dv)
        tips.append(wrist + dv * ln)
    hip = root + np.array([0.16 * side, -2.05, 0.02])          # the membrane down to the hips
    def beat(v):
        if flap:                                                # about the shoulder, in the body's plane
            c, s = math.cos(flap * side), math.sin(flap * side)
            r, u, f = v - root
            v = np.array([r * c - u * s, r * s + u * c, f]) + root
        if sweep:
            v = _rot_u(v, root, sweep * side)
        return (v - root) * WING_SCALE + root
    elbow, wrist = beat(elbow), beat(wrist); tips = [beat(t) for t in tips]
    hip = (_rot_u(hip, root, sweep * side) - root) * WING_SCALE + root if sweep else (hip - root) * WING_SCALE + root
    bones = [(root, elbow, 0.22, 0.17), (elbow, wrist, 0.17, 0.12)] + [(wrist, t, 0.075, 0.022) for t in tips]
    seq = tips + [hip]
    panels = []
    for i in range(len(seq) - 1):                               # membranes between fingers: a concave trailing edge
        a, b = seq[i], seq[i + 1]
        k = 0.52 if i < len(seq) - 2 else 0.45                  # the last one, to the hips, deeper
        mid = (a + b) / 2; inward = wrist + (mid - wrist) * k
        panels.append(('scallop', wrist, a, inward, b))
    panels.append(('quad', root, elbow, wrist, hip))            # the arm's membrane to the body
    panels.append(('tri', elbow, wrist, tips[0]))               # the leading edge, before the first finger
    claws = [(wrist, wrist + (wrist - elbow) / (np.linalg.norm(wrist - elbow) + 1e-9) * 0.26)]
    for t in tips:
        dv = t - wrist; claws.append((t, t + dv / np.linalg.norm(dv) * 0.18))
    up = np.array([0.0, 1.0, 0.0]); out = np.array([side, 0.0, 0.0])
    hook = wrist + (up * 0.34 + out * -0.10) * 1.1             # the hooked claws at the top
    claws = [(wrist, hook), (hook, hook + out * -0.30 + up * -0.02), (wrist, wrist + out * 0.30 + up * 0.22)] + claws[1:]
    for a_, b_, t_ in ((root, elbow, 0.6), (elbow, wrist, 0.35), (elbow, wrist, 0.7), (wrist, tips[0], 0.25), (wrist, tips[0], 0.5)):
        c_ = a_ + (b_ - a_) * t_; claws.append((c_, c_ + out * 0.17 + up * 0.10))   # spikes along the bones
    joints = [(elbow, 0.12), (wrist, 0.13)]
    return bones, panels, claws, joints


def tail_local(phase, sway, ground, k=1.0, swing=0.0, lift=0.0):
    """a long serpentine tail from the small of the back, down to the ground
    and along it in a travelling S wave; swing (radians) brings it round to
    one side and forward, lift raises it off the ground"""
    pts = []; n = 30
    base = np.array([0.0, -2.0, -0.45])
    for i in range(n):
        u = i / (n - 1)
        amp = (0.18 + 0.40 * u) * (0.8 + sway)
        r = amp * math.sin(2 * math.pi * 1.3 * u - phase) * min(1.0, u / 0.25) * k
        up = -2.0 + (ground + 0.18 + 2.0) * _smooth(u / 0.40) * (1 - lift) + 0.45 * _smooth((u - 0.80) / 0.20)
        up += lift * 0.9 * math.sin(math.pi * u * 0.9)
        f = -0.45 - 3.1 * u * (0.6 + 0.4 * k)
        p = np.array([r, up, f])
        if swing:                                               # turned as one, from the hips
            p = _rot_u(p, base, swing * min(1.0, u / 0.15))
        pts.append((p, 0.48 * (1 - u) ** 0.85 + 0.05))
    return pts


def horn_local(side):
    """a ram's horn: from the side of the face at the temple, out, back and
    down round the ear, then forward along the jaw, the tip forward and out"""
    pts = []
    for i in range(15):
        u = i / 14
        a = math.pi * 1.45 * u
        r = side * (0.31 + 0.24 * math.sin(math.pi * min(1.0, u * 0.70)))
        up = -0.17 + 0.25 * math.cos(a)
        f = 0.02 - 0.27 * math.sin(a) + 0.16 * _smooth((u - 0.6) / 0.4)
        pts.append((np.array([r, up, f]), 0.155 * (1 - u) ** 0.7 + 0.03))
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
            if kind == 'glow':
                (x, y), r, col, a = data
                g = cairo.RadialGradient(x, y, 0, x, y, r)
                g.add_color_stop_rgba(0, *ACID_HI, a); g.add_color_stop_rgba(0.35, *col, a * 0.85); g.add_color_stop_rgba(1, *col, 0)
                cx.arc(x, y, r, 0, 2 * math.pi); cx.set_source(g); cx.fill(); continue
            if kind == 'fillpoly':
                pts, col = data
                cx.move_to(*pts[0])
                for p in pts[1:]: cx.line_to(*p)
                cx.close_path(); cx.set_source_rgba(*col, 1); cx.fill(); continue
            if kind == 'energy':
                pts, (gx, gy), rad, a = data
            if kind in ('poly', 'energy'):
                if kind == 'poly': pts, a, grad = data
                if pts[0] == 'scallop':
                    _, w0, p0, c0, p1 = pts
                    cx.move_to(*w0); cx.line_to(*p0)
                    q1 = (p0[0] + 2 / 3 * (c0[0] - p0[0]), p0[1] + 2 / 3 * (c0[1] - p0[1]))
                    q2 = (p1[0] + 2 / 3 * (c0[0] - p1[0]), p1[1] + 2 / 3 * (c0[1] - p1[1]))
                    cx.curve_to(*q1, *q2, *p1)
                else:
                    cx.move_to(*pts[0])
                    for p in pts[1:]: cx.line_to(*p)
                cx.close_path()
                if kind == 'energy':
                    pat = cairo.RadialGradient(gx, gy, 0, gx, gy, max(rad, 0.1))
                    for s_, c_, k_ in ((0, ENERGY_HI, 1.0), (0.35, ENERGY, 0.95), (0.72, ENERGY, 0.62), (1, ENERGY, 0.0)):
                        pat.add_color_stop_rgba(s_, *c_, a * k_)
                    cx.set_source(pat); cx.fill(); continue
                (g0, c0), (g1, c1) = grad
                pat = cairo.LinearGradient(*g0, *g1)
                pat.add_color_stop_rgba(0, *c0, a); pat.add_color_stop_rgba(1, *c1, a)
                cx.set_source(pat); cx.fill(); continue
            if kind == 'aline':
                p, q, w, col, a = data
                cx.move_to(*p); cx.line_to(*q); cx.set_line_width(w); cx.set_line_cap(cairo.LINE_CAP_ROUND)
                cx.set_source_rgba(*col, a); cx.stroke(); continue
            if kind == 'acurve':                                # a curved stroke through 3 points
                (p, m, q), w, col, a = data
                c1 = (p[0] + 2 / 3 * (m[0] - p[0]), p[1] + 2 / 3 * (m[1] - p[1]))
                c2 = (q[0] + 2 / 3 * (m[0] - q[0]), q[1] + 2 / 3 * (m[1] - q[1]))
                cx.move_to(*p); cx.curve_to(*c1, *c2, *q); cx.set_line_width(w); cx.set_line_cap(cairo.LINE_CAP_ROUND)
                cx.set_source_rgba(*col, a); cx.stroke(); continue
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
    """frame: shoulder, head (screen points); axes (R, U, F); waxes (the
    wings' axes); wings_side; o, flap, sweep, glow; tail: (phase, sway,
    ground), tail_swing, tail_lift; horns; fx: dict of effects"""
    R, U, F = frame['axes']; WR, WU, WF = frame.get('waxes', frame['axes'])
    shx, shy = frame['shoulder']
    light = np.array([-0.55, 0.15, 0.82]); light /= np.linalg.norm(light)
    def W(loc, axes):
        r, u, f = loc; a, b, c = axes
        return a * r + b * u + c * f
    def S(loc, base, axes=(R, U, F)):
        w = W(loc, axes); sx, sy, dep = proj(w)
        if frame.get('flat'):
            w2 = w.copy(); w2[2] = max(w2[2], -frame['ground_z']); sx, sy, dep = proj(w2)
        return (base[0] + sx, base[1] + sy), dep
    ws = frame.get('wings_side', -1); glow = frame.get('glow', 0.0)
    view = np.array([0, -0.7, 0.7]); view /= np.linalg.norm(view)
    wax = frame.get('waxes_side', {})
    sweep = frame.get('sweep', 0.0)
    for side in (() if frame.get('no_wings') else (-1, 1)):    # (the variants without wings, 2026-12-26)
        WA = wax.get(side, (WR, WU, WF))
        bones, panels, claws, joints = wing_local(side, frame['o'], frame.get('flap', 0.0), sweep * (NEAR_SWEEP if side == frame.get('near_side') and wax else 1.0))
        Sw = lambda v: S(v, (shx, shy), WA)
        near = wax and side == frame.get('near_side')
        base_dep = 10 * ws + (0.5 if near else 0)
        if sweep > 0.6 and near:                                # the strike: the near wing comes in front
            base_dep = 10 + 0.5
        for pan in panels:
            kind, verts = pan[0], pan[1:]
            pts = [Sw(v)[0] for v in verts]
            dep = base_dep + np.mean([S(v, (shx, shy))[1] for v in verts]) * 0.001
            q = [W(v, WA) for v in verts]
            n = np.cross(q[1] - q[0], q[2] - q[0]); n /= (np.linalg.norm(n) + 1e-9)
            if n @ view < 0: n = -n
            dif = max(0.0, float(n @ light)); through = max(0.0, -float(n @ light))
            em = frame.get('em', 0.0)
            mdark, lit_c = OLIVE
            c0 = mdark + (lit_c - mdark) * (0.45 + 0.40 * dif + 0.35 * through)
            c1 = mdark + (lit_c - mdark) * (0.12 + 0.18 * dif + 0.18 * through)
            c1 = c1 + (BLACK - c1) * 0.45; c0 = c0 * 1.12
            g0 = pts[0]; g1 = tuple(np.mean(pts[1:], axis=0))
            L.items.append((dep, 'poly', (([kind] + pts) if kind == 'scallop' else pts, 0.96, ((g0, tuple(np.minimum(1, c0))), (g1, tuple(np.minimum(1, c1)))))))
            if kind == 'scallop':                    # black streaks beside the fingers
                for t_, e_ in ((0.22, 0.80), (0.80, 0.70)):
                    q0 = np.array(pts[1]) * (1 - t_) + np.array(pts[3]) * t_
                    s0, s1 = np.array(pts[0]) * 0.72 + q0 * 0.28, np.array(pts[0]) * (1 - e_) + q0 * e_
                    L.items.append((dep + 0.0004, 'aline', (tuple(s0), tuple(s1), 1.0, tuple(BLACK), 0.40)))
            if kind == 'scallop':                               # a vein down the middle of the panel
                vm = tuple(np.array(pts[0]) * 0.25 + np.array(pts[2]) * 0.75)
                L.items.append((dep + 0.0005, 'aline', (pts[0], vm, 0.5, tuple(np.minimum(1, c0 * 0.55)), 0.7)))
        em = frame.get('em', 0.0)
        if em > 0.01:                                           # the energy: from the body, growing with 'em'
            c_ = Sw(np.array([0.30 * side, 0.05, -0.38]))[0]
            reach = max(math.hypot(Sw(b)[0][0] - c_[0], Sw(b)[0][1] - c_[1]) for a, b, w0, w1 in bones[2:])
            for pan in panels:
                pts = [Sw(v)[0] for v in pan[1:]]
                L.items.append((base_dep + 0.012, 'energy', (([pan[0]] + pts) if pan[0] == 'scallop' else pts, c_, reach * (0.15 + 0.63 * em), min(1.0, em * 2.5))))
        for a, b, w0, w1 in bones:                              # tapered pale bones, lit along one edge
            (pa, da), (pb, db) = Sw(a), Sw(b)
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]; ln = math.hypot(dx, dy) + 1e-9; nx, ny = -dy / ln, dx / ln
            r0, r1 = max(0.55, w0 * PXF * 0.5), max(0.40, w1 * PXF * 0.5)
            poly = [(pa[0] + nx * r0, pa[1] + ny * r0), (pb[0] + nx * r1, pb[1] + ny * r1), (pb[0] - nx * r1, pb[1] - ny * r1), (pa[0] - nx * r0, pa[1] - ny * r0)]
            L.items.append((base_dep + 0.02, 'fillpoly', (poly, BONE)))
            sgn = 1 if ny > 0 else -1
            hi = [(pa[0] - nx * r0 * 0.35 * sgn, pa[1] - abs(ny) * r0 * 0.35 - 0.15), (pb[0] - nx * r1 * 0.35 * sgn, pb[1] - abs(ny) * r1 * 0.35 - 0.15)]
            L.items.append((base_dep + 0.021, 'line', (hi[0], hi[1], max(0.35, r1 * 0.7), BONE_HI)))
        if em > 0.01:
            chain = [(bones[0][0], bones[0][1]), (bones[1][0], bones[1][1])]
            for k_, (a, b) in enumerate(chain + [(x[0], x[1]) for x in bones[2:]]):
                lo_, hi_ = ((0.0, 0.15), (0.15, 0.30))[k_] if k_ < 2 else (0.30, 1.08)
                f_ = min(1.0, max(0.0, (em - lo_) / (hi_ - lo_)))   # how far the energy has come along this bone
                if f_ <= 0: continue
                n_ = 6
                for q_ in range(n_):
                    s0, s1 = f_ * q_ / n_, f_ * (q_ + 1) / n_
                    al_ = 0.95 if k_ < 2 else 0.95 - 0.45 * (q_ / n_)
                    L.items.append((base_dep + 0.0215, 'aline', (Sw(a + (b - a) * s0)[0], Sw(a + (b - a) * s1)[0], 0.95 if k_ < 2 else 0.75, ENERGY_HI, al_)))
        for (pc, r) in joints:
            (pj, dj) = Sw(pc)
            L.items.append((base_dep + 0.022, 'circle', (pj, max(0.7, r * PXF * 0.5), BONE)))
        for a, b in claws:
            (pa, da), (pb, db) = Sw(a), Sw(b)
            L.items.append((base_dep + 0.023, 'line', (pa, pb, 0.85, (0.20, 0.23, 0.17))))
    if frame.get('tail') is not None:
        ph, sw, gr = frame['tail']
        tp = tail_local(ph, sw, gr, frame.get('tail_k', 1.0), frame.get('tail_swing', 0.0), frame.get('tail_lift', 0.0))
        lash = frame.get('tail_lift', 0.0)
        if lash > 0.02:                                         # striking: stretched out
            b_ = tp[0][0]; tp = [(b_ + (q_ - b_) * (1 + 0.45 * min(1.0, lash / 0.55)), w_) for q_, w_ in tp]
        ln_ = frame.get('lean', 0)
        if ln_ > 0:                                             # on his back: the tail lies out to one side, past the legs
            sd_ = frame.get('tail_out', 1); lying = []
            for k_, (q_, w_) in enumerate(tp):
                v_ = k_ / (len(tp) - 1)
                lying.append((q_ * (1 - ln_) + np.array([sd_ * (0.15 + 1.9 * v_ + 0.45 * math.sin(2 * math.pi * 1.1 * v_ + ph)), -2.0 - 2.4 * v_, -0.1]) * ln_, w_))
            tp = lying
        tside = frame.get('tail_side', 0); tb = frame.get('tail_base', (shx, shy))
        for (p, w), (q, w2) in zip(tp[:-1], tp[1:]):
            (pa, da), (pb, db) = S(p, tb), S(q, tb)
            dep = (da + db) / 2 - 0.3 if tside == 0 else 10 * tside
            if abs(frame.get('tail_swing', 0)) > 0.8 and (da + db) / 2 > 0.2:
                dep = 20 + (da + db) / 2                        # swung round in front of the body
            L.items.append((dep, 'line', (pa, pb, max(0.9, w * PXF), SCALE)))
            L.items.append((dep + 0.001, 'line', ((pa[0], pa[1] - w * PXF * 0.25), (pb[0], pb[1] - w2 * PXF * 0.25), max(0.5, w * PXF * 0.35), SHEEN)))
        for i in range(2, 27, 2):
            p, w = tp[i]; p = p + np.array([0, w * 0.45, 0]); q = p + np.array([0, 0.24 * (1 - i / 34), -0.06])
            (pa, da), (pb, db) = S(p, tb), S(q, tb)
            dep = da - 0.29 if tside == 0 else 10 * tside + 0.002
            if abs(frame.get('tail_swing', 0)) > 0.8 and da > 0.2: dep = 20 + da + 0.002
            L.items.append((dep, 'line', (pa, pb, 0.9, SPIKE)))
    hx, hy = frame['head']
    if frame.get('horns') and float(proj(F)[2]) > -0.45:         # the bone crown on the brow
        cr = [S((0.30 * math.sin(a), 0.09 + 0.05 * math.cos(a * 3), 0.27 * math.cos(a)), (hx, hy + 2.5))[0] for a in np.linspace(-1.5, 1.5, 7)]
        for a_, b_ in zip(cr[:-1], cr[1:]): L.items.append((49, 'line', (a_, b_, 0.55, IVORY)))
        for a, h_ in ((0.0, 0.26),):
            b0 = (0.30 * math.sin(a), 0.02, 0.27 * math.cos(a)); L.items.append((49.1, 'line', (S(b0, (hx, hy + 2.5))[0], S((b0[0] * 1.15, 0.02 + h_, b0[2]), (hx, hy + 2.5))[0], 0.7, IVORY)))
    if frame.get('horns'):
        for side in (-1, 1):
            hp = horn_local(side)
            for j, ((p, w), (q, w2)) in enumerate(zip(hp[:-1], hp[1:])):
                (pa, da), (pb, db) = S(p, (hx, hy + 2.5)), S(q, (hx, hy + 2.5))
                dd = (da + db) / 2
                base = 50 if dd > -0.14 else -5                  # away from the camera: behind the head
                L.items.append((base + dd, 'line', (pa, pb, max(0.8, w * PXF), HORN_D)))
                L.items.append((base + 0.001 + dd, 'line', ((pa[0], pa[1] - 0.25), (pb[0], pb[1] - 0.25), max(0.45, w * PXF * 0.5), HORN)))
                if j % 3 == 1:                                    # the rings
                    L.items.append((base + 0.002 + dd, 'circle', (pa, 0.42, HORN_D)))
    fx = frame.get('fx', {})
    fwd_dep = float(proj(W((0, 0, 1.0), (R, U, F)))[2])        # > 0: forward is towards the camera
    front = 60 if fwd_dep > -0.3 else -6
    if 'throat' in fx:                                           # the throat charging with acid
        c = fx['throat']
        (tp_, td) = S((0, -0.68, 0.14), (hx, hy + 2.5))        # the throat, under the chin
        if fwd_dep > -0.5:
            L.items.append((front, 'glow', (tp_, 1.2 + 1.9 * c, ACID, 0.55 + 0.4 * c)))
            for k in range(int(2 + 4 * c)):                      # sparks rising to the mouth
                a = k * 2.399 + fx.get('t', 0) * 9
                p = (tp_[0] + math.cos(a) * (1 + 2 * c), tp_[1] + math.sin(a) * 1.2 - (k % 3))
                L.items.append((front + 0.01, 'circle', (p, 0.45, ACID_HI)))
    if 'spray' in fx:                                            # the breath spat: a cone of acid forward
        t = fx['spray']; rng = np.random.RandomState(7)
        if 0.02 < t < 0.75:                                      # the jet's core
            a_ = math.sin(math.pi * t / 0.75)
            (p0, _), (p1, _) = S((0, -0.32, 0.2), (hx, hy + 2.5)), S((0, -0.62, 0.2 + 3.4 * min(1.0, t * 2.2)), (hx, hy + 2.5))
            L.items.append((front + 0.015, 'aline', (p0, p1, 2.2, ACID, 0.75 * a_)))
            L.items.append((front + 0.016, 'aline', (p0, p1, 0.9, ACID_HI, 0.85 * a_)))
        for k in range(70):
            s_ = rng.rand(); dist = 0.3 + (0.4 + 3.2 * s_) * min(1.0, t * 1.6)
            if s_ > t * 1.7: continue
            spread = (rng.rand() - 0.5) * 0.9 * (dist / 3.6 + 0.2)
            hgt = (rng.rand() - 0.5) * 0.5 * dist / 3.6
            (pp, dp) = S((spread * 1.2, -0.32 + hgt - 0.10 * dist, 0.15 + dist), (hx, hy + 2.5))   # from the mouth
            a_ = max(0.0, 1 - t * 0.9) * (0.9 - 0.4 * s_)
            L.items.append((front + 0.02 + dp * 0.01, 'glow', (pp, 1.2 + 1.8 * s_, ACID, a_)))
    if 'slash' in fx:                                            # claw streaks: three curved strokes
        t, sd = fx['slash']
        if 0 < t < 1:
            a_ = math.sin(math.pi * t)
            for k in range(3):
                o_ = (k - 1) * 0.22
                p0 = (0.9 * sd + o_, 0.25 + o_, 0.55); m0 = (0.1 * sd + o_, -0.35 + o_, 1.05); q0 = (-0.7 * sd + o_, -1.05 + o_, 0.65)
                pts = [S(p, (shx, shy))[0] for p in (p0, m0, q0)]
                L.items.append((front + 0.03, 'acurve', (pts, 1.1, ACID_HI, 0.9 * a_)))
                L.items.append((front + 0.031, 'acurve', (pts, 0.5, (1, 1, 1), 0.8 * a_)))
    if 'lash' in fx:                                             # the tail's lash: a fading arc behind its tip
        t = fx['lash']
        if 0 < t < 1 and frame.get('tail') is not None:
            a_ = math.sin(math.pi * t); tip = tp[-1][0]; b_ = tp[0][0]; s_ = 1 if frame.get('tail_swing', 0) > 0 else -1
            arc = [S(_rot_u(tip, b_, -s_ * g), tb)[0] for g in np.linspace(0, 1.3 * min(1.0, 1.6 * t) + 0.05, 9)]
            for k, (pa, pb) in enumerate(zip(arc[:-1], arc[1:])):
                L.items.append((front + 0.03, 'aline', (pa, pb, 1.3 - 0.1 * k, ACID_HI if k < 3 else ACID, a_ * (0.85 - 0.09 * k))))
    if 'bite' in fx:                                             # the bite: two rows of fangs snapping shut
        t = fx['bite']
        if 0 < t < 1:
            close = _smooth(t / 0.6); a_ = math.sin(math.pi * t)
            gap = 0.58 * (1 - close) + 0.05
            for upper in (1, -1):
                pts = []
                for k in range(5):
                    x = (k - 2) * 0.14
                    pts.append(((x, upper * gap - 0.30 - 0.05 * abs(k - 2), 0.42 + 0.03 * (2 - abs(k - 2))), (x, upper * (gap - 0.20) - 0.30, 0.46)))
                for p, q in pts:
                    (pa, da), (pb, db) = S(p, (hx, hy + 2.5)), S(q, (hx, hy + 2.5))
                    L.items.append((front + 0.04, 'aline', (pa, pb, 1.05, (0.95, 0.95, 0.88), min(1.0, 1.4 * a_))))
            if close > 0.95:
                (pc, dc) = S((0, -0.30, 0.48), (hx, hy + 2.5))
                L.items.append((front + 0.05, 'glow', (pc, 2.4, ACID, 0.7 * a_)))
