"""Nysi's dragon parts, drawn over the game's elf mage frames: membrane wings
(black spiky bones, glowing green membrane), a long spiked tail, curved horns.
A tiny 3D model per frame: anchored on the body's shoulders, hips and head
(found from the frame's silhouette), turned to the frame's direction, split
into what is behind the body and what is in front of it."""
import math
import numpy as np, cv2, cairocffi as cairo

PXF = 9.6                      # px per foot (the elf is about 5.4 ft, 52 px)
SS = 4                         # supersampling
BONE = (0.05, 0.05, 0.045); BONE_HI = (0.30, 0.30, 0.26)
MEM_DARK = np.array([0.012, 0.03, 0.012]); MEM_LIT = np.array([0.20, 0.50, 0.11])   # 2026-12-24: darker, less green
WING_SCALE = 0.8                                     # 2026-12-24: a little smaller
SCALE = (0.07, 0.09, 0.07); SPIKE = (0.62, 0.58, 0.46)
HORN = (0.62, 0.56, 0.44); HORN_D = (0.20, 0.17, 0.12)


def basis(d):
    """facing d (0 south ... 4 west ... 8 north): forward, right, in the
    ground plane (x east, y north)"""
    a = math.radians(d * 22.5)
    fwd = np.array([-math.sin(a), -math.cos(a)])
    right = np.array([fwd[1], -fwd[0]])
    return fwd, right


def wing_d(d):
    """the wings are turned a little towards the camera (a sprite artist's
    cheat): seen edge-on they are a thin sliver in 3/4 and side views"""
    a = d * 22.5
    a = a * 0.55 if a <= 90 else 180 - (180 - a) * 0.55
    return a / 22.5


def to_screen(p, d):
    """p = (right, up, forward) in feet from the anchor -> screen offset (px),
    and depth (positive: towards the camera)"""
    fwd, right = basis(d)
    gx = right[0] * p[0] + fwd[0] * p[2]; gy = right[1] * p[0] + fwd[1] * p[2]
    sx = gx * PXF
    sy = -(p[1] * 0.92 + gy * 0.70) * PXF
    depth = -gy + 0.25 * p[1] * 0
    return sx, sy, depth


def anchors(mask, gx, gy):
    """head top, shoulders, hips (frame pixels) from the body's silhouette"""
    ys, xs = np.where(mask)
    top = ys.min(); feet = gy; Hh = max(10, feet - top)
    band = (ys >= top + 0.14 * Hh) & (ys <= top + 0.30 * Hh)
    sx = xs[band].mean() if band.any() else xs.mean()
    hb = ys <= top + 0.10 * Hh
    hx = xs[hb].mean() if hb.any() else sx
    return dict(head=(hx, top), shoulder=(sx, top + 0.22 * Hh), H=Hh)


def wing_points(side, o, flap):
    """one wing in body coordinates (feet): side +1 right, -1 left; o openness
    0..1; flap: radians of up/down sweep. Returns bones and membrane panels."""
    def R(v):                                  # flap: rotate about the forward axis at the root
        r, u, f = v; c, s_ = math.cos(flap * side), math.sin(flap * side)
        return np.array([r * c - u * s_ * side * side, r * s_ * side + u * c, f]) if False else np.array([r * c - u * s_, r * s_ + u * c, f])
    root = np.array([0.32 * side, 0.0, -0.40])
    spread = 0.55 + 0.45 * o
    elbow = root + np.array([1.05 * side * spread, 0.75 + 0.25 * o, -0.25])
    wrist = elbow + np.array([1.0 * side * spread, 1.05 * (0.7 + 0.3 * o), 0.05 + 0.3 * (1 - o)])
    tips = []
    for k, (ang, ln) in enumerate(((60, 2.5), (25, 3.0), (-10, 2.7), (-42, 2.1))):
        a = math.radians(ang * (0.6 + 0.4 * o))
        dirv = np.array([math.cos(a) * side * spread * 1.2, math.sin(a) - 0.3, -0.12 - 0.04 * k])
        dirv /= np.linalg.norm(dirv)
        tips.append(wrist + dirv * ln * (0.75 + 0.25 * o))
    hip = root + (np.array([0.30 * side, -2.0, -0.35]) - root) * WING_SCALE
    P = lambda v: R(v - root) * WING_SCALE + root
    elbow, wrist = P(elbow), P(wrist); tips = [P(t) for t in tips]
    bones = [(root, elbow, 0.20), (elbow, wrist, 0.16)] + [(wrist, t, 0.08) for t in tips]
    edge = [elbow] + tips + [hip]              # membrane: between the fingers, down to the hip
    panels = []
    seq = [elbow] + tips + [hip]
    for i in range(len(seq) - 1):
        a, b = seq[i], seq[i + 1]
        mid = (a + b) / 2; inward = wrist + (mid - wrist) * 0.78            # the scallop of the trailing edge
        panels.append((wrist, a, inward, b))
    panels.append((root, elbow, wrist))
    panels.append((root, wrist, hip))
    claw = (wrist, wrist + np.array([0.15 * side, 0.45, 0.25]))
    return bones, panels, claw, tips


def tail_points(phase, sway, ground=-4.1):
    """the tail (2026-12-24: longer, and sweeping out to the side so that it
    shows past the robe from the front): from the lower back, down behind,
    then curling round to the side on the ground"""
    pts = []
    for i in range(22):
        u = i / 21
        r = (2.4 * u ** 1.5) * (0.75 + 0.25 * math.sin(phase)) + sway * u ** 2
        up = -2.0 + (ground + 0.15 + 2.0) * min(1.0, u / 0.45) ** 0.8          # down to the ground, then along it
        f = -0.45 - 1.9 * u + 1.2 * u ** 2.4                 # back, then round towards the side
        pts.append((np.array([r, up, f]), 0.36 * (1 - u) ** 0.85 + 0.035))
    return pts


def horn_points(side):
    """from the temples, back over the head, then curling down and out, as in
    the user's picture"""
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
        self.W, self.H = W, H
        self.items = []                           # (depth, kind, data)

    def render(self, which):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W * SS, self.H * SS)
        cx = cairo.Context(surf); cx.scale(SS, SS)
        for dep, kind, data in sorted(self.items, key=lambda e: e[0]):
            if (which == 'back') != (dep < 0):
                continue
            if kind == 'poly':
                pts, col, a = data[:3]
                cx.move_to(*pts[0])
                for p in pts[1:]: cx.line_to(*p)
                cx.close_path()
                if len(data) > 3:                          # a gradient: bright at the bones, dark at the edge
                    (g0, c0), (g1, c1) = data[3]
                    pat = cairo.LinearGradient(*g0, *g1)
                    pat.add_color_stop_rgba(0, *c0, a); pat.add_color_stop_rgba(1, *c1, a)
                    cx.set_source(pat)
                else:
                    cx.set_source_rgba(*col, a)
                cx.fill()
            elif kind == 'line':
                p, q, w, col = data
                cx.move_to(*p); cx.line_to(*q); cx.set_line_width(w); cx.set_line_cap(cairo.LINE_CAP_ROUND)
                cx.set_source_rgba(*col, 1); cx.stroke()
        a = np.frombuffer(surf.get_data(), np.uint8).reshape(self.H * SS, self.W * SS, 4).astype(np.float32) / 255
        a = cv2.resize(a, (self.W, self.H), interpolation=cv2.INTER_AREA)
        rgb = a[..., [2, 1, 0]]; al = a[..., 3:]                # premultiplied
        ring = np.clip(cv2.dilate(al[..., 0], np.ones((3, 3), np.uint8)) - al[..., 0], 0, 1)[..., None] * 0.85   # a dark outline, as the game's sprites
        rgb = rgb + np.array([0.01, 0.02, 0.01]) * ring * (1 - al); al = al + ring * (1 - al)
        return np.concatenate([np.where(al > 1e-4, rgb / np.maximum(al, 1e-4), 0), al], -1)   # straight alpha


def add_parts(L, d, anc, gx_off, gy_off, t_wing, t_tail, walk=0.0):
    """draw the wings, tail and horns of frame anchors anc into L"""
    shx, shy = anc['shoulder']; hx, hy = anc['head']
    light = np.array([-0.4, 0.8, 0.45]); light /= np.linalg.norm(light)
    def S(p, base):
        sx, sy, dep = to_screen(p, d)
        return (base[0] + sx, base[1] + sy), dep
    o = 0.72 + 0.06 * math.sin(t_wing) ; flap = 0.10 * math.sin(t_wing) + 0.05 * walk
    dw = wing_d(d)
    wside = -10 if d <= 4 else 10          # the wings: behind the body, in front of it when seen from the back
    def SW(p, base):
        sx, sy, dep = to_screen(p, dw)
        return (base[0] + sx, base[1] + sy), wside + to_screen(p, d)[2] * 0.1
    for side in (-1, 1):
        bones, panels, claw, tips = wing_points(side, o, flap)
        for pan in panels:
            pts = [SW(v, (shx, shy)) for v in pan]
            dep = np.mean([p[1] for p in pts]) - 0.25
            n = np.cross(pan[1] - pan[0], pan[2] - pan[0]); n = n / (np.linalg.norm(n) + 1e-9)
            lit = abs(float(n @ light))
            c0 = MEM_DARK + (MEM_LIT - MEM_DARK) * (0.45 + 0.40 * lit)
            c1 = MEM_DARK + (MEM_LIT - MEM_DARK) * (0.02 + 0.12 * lit)
            g0 = pts[0][0]; g1 = tuple(np.mean([p[0] for p in pts[1:]], axis=0))
            L.items.append((dep, 'poly', ([p[0] for p in pts], tuple(c0), 0.9, ((g0, tuple(c0)), (g1, tuple(c1))))))
            if len(pan) == 4:                                   # a vein across the panel
                L.items.append((dep + 0.001, 'line', (pts[0][0], pts[2][0], 0.5, tuple(np.minimum(1, MEM_LIT * 1.15)))))
        for a, b, w in bones:
            (pa, da), (pb, db) = SW(a, (shx, shy)), SW(b, (shx, shy))
            L.items.append(((da + db) / 2 - 0.2, 'line', (pa, pb, max(0.9, w * PXF * 0.55), BONE)))
            L.items.append(((da + db) / 2 - 0.199, 'line', (pa, pb, max(0.4, w * PXF * 0.18), BONE_HI)))
        (pa, da), (pb, db) = SW(claw[0], (shx, shy)), SW(claw[1], (shx, shy))
        L.items.append(((da + db) / 2 - 0.2, 'line', (pa, pb, 1.1, SPIKE)))
    tp = tail_points(t_tail, 0.3 * math.sin(t_tail * 0.5), -0.78 * anc['H'] / PXF / 0.92)
    for (p, w), (q, w2) in zip(tp[:-1], tp[1:]):
        (pa, da), (pb, db) = S(p, (shx, shy)), S(q, (shx, shy))
        L.items.append(((da + db) / 2 - 0.3, 'line', (pa, pb, max(0.9, w * PXF), SCALE)))
        L.items.append(((da + db) / 2 - 0.299, 'line', ((pa[0], pa[1] - w * PXF * 0.25), (pb[0], pb[1] - w2 * PXF * 0.25), max(0.5, w * PXF * 0.35), (0.20, 0.36, 0.16))))   # a dark green sheen along the top
    for i in range(2, 19, 2):                                  # spikes along the tail
        p, w = tp[i]; q = p + np.array([0, 0.24 * (1 - i / 21), 0])
        (pa, da), (pb, db) = S(p, (shx, shy)), S(q, (shx, shy))
        L.items.append((da - 0.29, 'line', (pa, pb, 0.9, SPIKE)))
    for side in (-1, 1):                                       # horns on the head
        hp = horn_points(side)
        for (p, w), (q, w2) in zip(hp[:-1], hp[1:]):
            (pa, da), (pb, db) = S(p, (hx, hy + 2.5)), S(q, (hx, hy + 2.5))
            L.items.append((5 + (da + db) / 2, 'line', (pa, pb, max(0.7, w * PXF), HORN)))
