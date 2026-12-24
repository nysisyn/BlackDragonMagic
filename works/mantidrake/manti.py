"""Black manti-drake (2026-12-24, test): the game's wolf (MWLF, a BG1-style
monster: 8 directions, 0 S .. 4 N in G1, 5-7 in G1E) made larger, in black
scales with an olive sheen, with a mane, black dragon horns, bat wings and a
spiked tail curling over its back (parts3d.py for the wings and horns)."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath')
import bamread, parts3d as P3

SC = 1.6                                   # the wolf made larger
CW, CH, FX, FY = 320, 300, 160, 210
HERE = os.path.dirname(os.path.abspath(__file__))
P3.WING_SCALE = 1.2
P3.MEM_DARK = np.array([0.03, 0.035, 0.01]); P3.MEM_LIT = np.array([0.34, 0.42, 0.10])   # olive membranes
P3.GLOW = np.array([0.5, 0.7, 0.2])
SCALE_C = (0.06, 0.06, 0.05); SHEEN = (0.30, 0.32, 0.18); SPIKE = (0.66, 0.62, 0.50)
_c = {}


def load(n):
    if n not in _c: _c[n] = bamread.read(os.path.join(HERE, 'src', n + '.bam'))
    return _c[n]


def body_rgb(pal):
    """black scales with an olive sheen, by the wolf's brightness"""
    out = np.zeros((256, 3), np.float32)
    for i in range(256):
        v = pal[i, :3].astype(np.float32).mean() / 255
        t = min(1.0, v / 0.85) ** 1.5
        out[i] = np.array([0.025, 0.025, 0.02]) + t * np.array([0.40, 0.42, 0.26])
    return out


def frames(file, cycle):
    fr, pal, cyc, tr = load(file); lut = body_rgb(pal)
    out = []
    for k in cyc[cycle]:
        f, gx, gy = fr[k]
        h, w = f.shape
        rgba = np.zeros((h, w, 4), np.float32)
        body = f > 1
        rgba[..., :3] = lut[f] * body[..., None]; rgba[..., 3] = body
        sh = (f == 1).astype(np.float32)
        big = cv2.resize(rgba, (int(w * SC + 0.5), int(h * SC + 0.5)), interpolation=cv2.INTER_LINEAR)
        shb = cv2.resize(sh, (big.shape[1], big.shape[0]), interpolation=cv2.INTER_LINEAR)
        a = big[..., 3:]
        big[..., :3] = np.where(a > 1e-3, big[..., :3] / np.maximum(a, 1e-3), 0)
        out.append((big, shb > 0.5, gx * SC, gy * SC))
    return out


def anchors(body, ox, oy, d8):
    """head, neck, shoulder, tail root on the canvas, from the silhouette and
    the facing (8 directions)"""
    ys, xs = np.nonzero(body)
    a = math.radians(d8 * 45)
    fx, fy = -math.sin(a), -math.cos(a)
    sv = np.array([fx, -fy * 0.70]); n = np.linalg.norm(sv)          # (south is down the screen)
    sv = sv / n if n > 0.2 else np.array([0.0, 1.0 if fy < 0 else -1.0])
    t = xs * sv[0] + ys * sv[1]; t0, t1 = t.min(), t.max(); L = max(1.0, t1 - t0)
    def top(lo, hi):
        m = (t >= t0 + lo * L) & (t <= t0 + hi * L)
        if not m.any(): m = np.ones_like(t, bool)
        return np.array([xs[m].mean() + ox, ys[m].min() + oy], np.float32)
    return dict(head=top(0.86, 1.0), neck=top(0.70, 0.84), shoulder=top(0.52, 0.66), tail=top(0.0, 0.10), sv=sv, L=L)


def tail_local(phase, strike=0.0, limp=0.0):
    """from the rump, back and up, then curling forwards over the back (a
    scorpion's arch, as the manticore's): (point, half-width, outward normal)
    in body coords (right, up, forward), feet"""
    C = [np.array(c, float) for c in ((-0.2, 0.0), (-1.7, 1.2), (-1.8, 4.0), (0.1, 5.0), (1.3, 3.9))]   # (forward, up): a scorpion's arch, high over the back
    K = [np.array(c, float) for c in ((-0.2, 0.0), (-1.6, 2.2), (-0.6, 4.6), (1.6, 4.2), (2.6, 2.4))]   # striking: over and down in front
    G = [np.array(c, float) for c in ((-0.2, -0.3), (-1.5, -1.6), (-2.8, -2.0), (-4.0, -2.0), (-5.0, -1.8))]   # limp, on the ground
    C = [c * (1 - strike) + k * strike for c, k in zip(C, K)]
    C = [c * (1 - limp) + g * limp for c, g in zip(C, G)]
    pts = []
    n = 34
    for i in range(n):
        s_ = i / (n - 1)
        m = len(C) - 1                                       # a Bezier through the arch
        p = sum(math.comb(m, k) * (1 - s_) ** (m - k) * s_ ** k * C[k] for k in range(m + 1))
        e = 1e-3; s2 = min(1.0, s_ + e)
        q = sum(math.comb(m, k) * (1 - s2) ** (m - k) * s2 ** k * C[k] for k in range(m + 1))
        tg = (q - p); tg /= (np.linalg.norm(tg) + 1e-9)
        nrm = np.array([-tg[1], tg[0]])                      # outward, away from the back
        if nrm[1] < -0.2 and s_ < 0.5: nrm = -nrm
        r = 0.18 * math.sin(phase + s_ * 2.5) * s_
        pts.append((np.array([r, p[1], p[0]]), 0.46 * (1 - s_) ** 0.6 + 0.10, np.array([0.0, nrm[1], nrm[0]])))
    return pts


def draw_frame(img_body, shadow, gx, gy, d8, u, pose=None, ref_h=None):
    pose = pose or {}
    L = P3.Layers(CW, CH)
    ox, oy = FX - gx, FY - gy
    hb, wb = img_body.shape[:2]
    canvas = np.zeros((CH, CW, 4), np.float32)
    def paste(dst, src, x, y):                                 # clipped to the canvas
        x, y = int(x), int(y); h, w = src.shape[:2]
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
        if x1 > x0 and y1 > y0: dst[y0:y1, x0:x1] = src[y0 - y:y1 - y, x0 - x:x1 - x]
    paste(canvas, img_body, ox, oy)
    body = canvas[..., 3] > 0.5
    A = anchors(body, 0, 0, d8)
    ys_, xs_ = np.nonzero(body)                                # the wolf's own bushy tail: off (ours replaces it)
    t_ = xs_ * A['sv'][0] + ys_ * A['sv'][1]; t0_ = t_.min(); top_ = ys_.min(); H_ = FY - top_
    m_ = (t_ < t0_ + 0.12 * A['L']) & (ys_ < FY - 0.30 * H_)
    if pose.get('erase_tail', True) and d8 not in (0, 4):
        canvas[ys_[m_], xs_[m_]] = 0
        body = canvas[..., 3] > 0.5
    d16 = d8 * 2
    R, U, F = P3.facing_axes(d16)
    sh = A['shoulder']; Hs = (FY - sh[1]) / P3.PXF / 0.92
    ys_ = np.nonzero(body)[0]; hgt = FY - ys_.min()
    lie = float(np.clip((0.85 - hgt / ref_h) / 0.35, 0, 1)) if (ref_h and pose.get('can_lie')) else 0.0
    o = pose.get('o', 0.85 + 0.05 * math.sin(2 * math.pi * u)) * (1 - 0.9 * lie)
    flap = pose.get('flap', 0.12 * math.sin(2 * math.pi * u)) * (1 - lie) - 0.3 * lie
    fr = dict(shoulder=(sh[0], sh[1] + 2), head=tuple(A['head']), axes=(R, U, F),
              waxes=P3.facing_axes(P3.wing_d(d16)), wings_side=-1 if d16 <= 4 else 1,
              o=o, flap=flap, flap_tip=flap - 0.08 * math.cos(2 * math.pi * u), glow=0.0, horns=False, tail=None)
    if d16 not in (0, 8):
        near = 1 if R[1] < 0 else -1
        fr.update(waxes_side={near: P3.facing_axes(P3.wing_d(d16, 0.6)), -near: P3.facing_axes(P3.wing_d(d16, 0.35))}, near_side=near)
    P3.draw(L, fr)
    # the tail, from the rump
    tr = A['tail']
    def S(loc, base):
        w = R * loc[0] + U * loc[1] + F * loc[2]; sx, sy, dep = P3.proj(w)
        return (base[0] + sx, base[1] + sy), dep
    tp = tail_local(2 * math.pi * u, pose.get('strike', 0.0), max(lie, pose.get('limp', 0.0)))
    # the tail's place among the wings: seen from the front, behind both; from
    # the side, between the far wing and the near one; from the back, in front
    tdep = -12 if d16 < 4 else (-9.8 if d16 == 4 else 12)     # (d16: 0 S, 4 W, 8 N)
    NSEG = 10                                                  # segmented, as a scorpion's
    for i, ((p, w, nm), (q, w2, nm2)) in enumerate(zip(tp[:-1], tp[1:])):
        (pa, da), (pb, db) = S(p, (tr[0], tr[1] + 2)), S(q, (tr[0], tr[1] + 2))
        dep = tdep + i * 0.001
        sg = (i / (len(tp) - 1)) * NSEG; ph = sg - int(sg)
        bulge = 0.80 + 0.30 * math.sin(math.pi * ph)            # each segment swells in its middle
        L.items.append((dep, 'line', (pa, pb, max(1.4, w * P3.PXF * bulge), SCALE_C)))
        L.items.append((dep + 0.0005, 'line', ((pa[0], pa[1] - w * 2.6), (pb[0], pb[1] - w2 * 2.6), max(0.6, w * P3.PXF * 0.30 * bulge), SHEEN)))
        if ph < (1 / (len(tp) - 1)) * NSEG and i > 0:          # a joint: a dark ring
            dx, dy = pb[0] - pa[0], pb[1] - pa[1]; ln = math.hypot(dx, dy) + 1e-9; nx, ny = -dy / ln, dx / ln
            r_ = w * P3.PXF * 0.55
            L.items.append((dep + 0.0006, 'line', ((pa[0] + nx * r_, pa[1] + ny * r_), (pa[0] - nx * r_, pa[1] - ny * r_), 0.8, (0.01, 0.01, 0.01))))
            if 2 <= int(sg) <= 8:                               # a short spike on the back of each segment
                q2 = p + nm * (w + 0.30)
                (pa2, _), (pb2, _) = S(p + nm * w * 0.7, (tr[0], tr[1] + 2)), S(q2, (tr[0], tr[1] + 2))
                L.items.append((dep + 0.0007, 'line', (pa2, pb2, 0.9, SPIKE)))
    # the stinger: a swollen bulb and a curved barb, pointing forwards and down
    pT, wT, nT = tp[-1]; pP = tp[-3][0]
    tg = pT - pP; tg /= (np.linalg.norm(tg) + 1e-9)
    bulb = pT + tg * 0.25
    (pb_, db_) = S(bulb, (tr[0], tr[1] + 2))
    L.items.append((tdep + 0.05, 'circle', (pb_, 0.33 * P3.PXF, SCALE_C)))
    L.items.append((tdep + 0.051, 'circle', ((pb_[0] - 0.8, pb_[1] - 1.0), 0.13 * P3.PXF, SHEEN)))
    barb = [bulb + tg * 0.30, bulb + tg * 0.75 - nT * 0.10, bulb + tg * 1.05 - nT * 0.45, bulb + tg * 1.10 - nT * 0.85]
    for j in range(len(barb) - 1):
        (a1, _), (a2, _) = S(barb[j], (tr[0], tr[1] + 2)), S(barb[j + 1], (tr[0], tr[1] + 2))
        L.items.append((tdep + 0.052 + j * 0.001, 'line', (a1, a2, max(0.7, 2.2 - j * 0.6), SPIKE if j < 2 else (0.15, 0.14, 0.12))))
    # the mane: a thick ruff of spiky strands round the head and neck, dark with olive tips
    rng = np.random.default_rng(7)
    nk = A['neck']; hd = A['head']
    for k in range(150):
        ang = rng.uniform(0, 2 * math.pi)
        ln = rng.uniform(6, 14)
        base = (nk + (hd - nk) * rng.uniform(-0.2, 0.8)) + rng.normal(0, 2.2, 2)
        sway = 0.25 * math.sin(2 * math.pi * u + k * 0.7)
        dx, dy = math.cos(ang + sway * 0.3), math.sin(ang + sway * 0.3) * 0.8 - 0.35
        tip = (base[0] + dx * ln, base[1] + dy * ln)
        mid = (base[0] + dx * ln * 0.6, base[1] + dy * ln * 0.6)
        front = rng.random() < 0.30
        dep = (11 if front else -11) + k * 0.0001
        L.items.append((dep, 'line', (tuple(base), mid, 2.4, (0.035, 0.04, 0.025))))
        L.items.append((dep + 0.00005, 'line', (mid, tip, 1.0, (0.22, 0.27, 0.07) if k % 3 else (0.10, 0.12, 0.05))))
    # horns: black dragon's, on the head
    for side in (-1, 1):
        hp = P3.horn_local(side)
        for j, ((p, w), (q, w2)) in enumerate(zip(hp[:-1], hp[1:])):
            p, q = p * 1.5, q * 1.5
            (pa, da), (pb, db) = S(p, (hd[0], hd[1] + 2)), S(q, (hd[0], hd[1] + 2))
            dep = 12 + (da + db) / 2
            L.items.append((dep, 'line', (pa, pb, max(1.2, w * 1.5 * P3.PXF), P3.HORN_D)))
            L.items.append((dep + 0.001, 'line', ((pa[0], pa[1] - 0.3), (pb[0], pb[1] - 0.3), max(0.7, w * 1.5 * P3.PXF * 0.6), P3.HORN if j % 2 == 0 else P3.HORN_R)))
    back, front = L.render('back'), L.render('front')
    def over(dst, src):
        sa = src[..., 3:]; rgb = src[..., :3] * sa + dst[..., :3] * dst[..., 3:] * (1 - sa); al = sa + dst[..., 3:] * (1 - sa)
        return np.concatenate([np.where(al > 1e-4, rgb / np.maximum(al, 1e-4), 0), al], -1)
    img = np.zeros((CH, CW, 4), np.float32)
    img = over(img, back); img = over(img, canvas); img = over(img, front)
    # green eyes
    ex, ey = hd[0] + A['sv'][0] * 2.5, hd[1] + 4
    if d8 != 4:
        for e in ((-1.5, 0), (1.5, 0)) if d8 in (0,) else ((0, 0),):
            x, y = int(ex + e[0]), int(ey + e[1])
            img[y, x] = (0.55, 1.0, 0.25, 1.0)
    shc = np.zeros((CH, CW), bool); paste(shc, shadow, ox, oy)
    return img, shc & (img[..., 3] < 0.5)
