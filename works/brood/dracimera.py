"""The dracimera NYDM (2026-12-28): the Swamp Beast (works/swamp_beast), its dragon's
head a bare skull with great horns curled forward, its eyes burning green, and a
green sheen on the wings. What follows is the Swamp Beast's own text.
The Swamp Beast's animation NYSB (2026-12-27): Icewind Dale II's chimera (the
mod's MCHI) in the black dragon spirits' colours: black scales, olive mane and
wings, the dragon's head and tail green black; the goat made a crocodile: its
hide scaled green, its horns removed, a crocodile's head drawn over its own
(croc(), follow(): its bright muzzle is found on every frame); the dragon's
head given the spirits' ivory horns (horns(), brow(): followed by correlation). What a pixel
is (wing, body, goat, dragon) is read from its surroundings, not from its own
colour: the shades of the wings and of the body overlap.
Usage: build.py <folder of mchi*.bam> <out folder>"""
import glob, math, os, struct, sys, zlib
import numpy as np, cv2
from PIL import Image
SRC, OUT = sys.argv[1], sys.argv[2]
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def read(p):
    d = open(p, 'rb').read(); d = zlib.decompress(d[12:]) if d[:4] == b'BAMC' else d
    nf, nc, tr = struct.unpack_from('<HBB', d, 8); fo, po, lo = struct.unpack_from('<III', d, 12)
    pal = np.frombuffer(d, np.uint8, 1024, po).reshape(256, 4)[:, [2, 1, 0]].astype(np.float32) / 255; fr = []
    for i in range(nf):
        w, h, x, y, o = struct.unpack_from('<HHhhI', d, fo + i * 12); raw = o >> 31; o &= 0x7fffffff; a = bytearray()
        while len(a) < w * h:
            if not raw and d[o] == tr: a += bytes([tr]) * (d[o + 1] + 1); o += 2
            else: a.append(d[o]); o += 1
        fr.append((np.frombuffer(bytes(a[:w * h]), np.uint8).reshape(h, w), x, y))
    cy = [struct.unpack_from('<HH', d, fo + nf * 12 + c * 4) for c in range(nc)]
    nl = max((n + s for n, s in cy if n), default=0)
    return fr, pal, cy, struct.unpack_from(f'<{nl}H', d, lo)


def recolour(a, pal):
    m = a > 1; c = pal[a] * m[..., None]; l = c @ np.array([.3, .59, .11], np.float32)
    k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.2) + 1e-4                       # the surroundings' colour
    b = np.dstack([cv2.GaussianBlur(c[..., i], (0, 0), 2.2) / k for i in range(3)]).astype(np.float32)
    hsv = cv2.cvtColor(np.clip(b, 0, 1), cv2.COLOR_RGB2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; h = np.where(h > 200, h - 360, h)
    t = np.clip(l / .80, 0, 1)
    black = np.array([.026, .029, .023]) + (t ** 1.8)[..., None] * np.array([.50, .54, .42])
    olive = np.array([.82, 1.0, .24]) * (l * 1.12)[..., None]
    ash = np.array([.74, .88, .50]) * (.02 + l * .52)[..., None]                          # the goat's hide, a crocodile's
    drag = c * np.array([.46, .54, .38])
    body = np.maximum(step(h, 24.5, 28.5) * step(v, .20, .31), step(l, .25, .34))[..., None]; goat = (1 - step(s, .22, .36))[..., None]; dr = step(h, 40, 46)[..., None]
    # the sheen: the wings' lit folds turn a clear green
    w_ = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3.5) + 1e-3; fine = (l - cv2.GaussianBlur(l, (0, 0), 3.5) / w_) * step(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2), .62, .92); sh = step(l + fine * 1.6, .13, .30)[..., None]; olive = olive * .92 + np.array([.10, .40, .10]) * sh * (.35 + l[..., None] * 1.5) + np.array([.30, .62, .16]) * step(fine, .035, .10)[..., None] * .34
    wide = cv2.GaussianBlur((cv2.morphologyEx(cv2.copyMakeBorder((m & (l < .34)).astype(np.uint8), 12, 12, 12, 12, cv2.BORDER_CONSTANT), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))[12:-12, 12:-12]).astype(np.float32), (0, 0), 2)[..., None]; olive0 = np.array([.82, 1.0, .24]) * (l * 1.12)[..., None]; olive = olive * wide + olive0 * (1 - wide)
    black = black * 1.18
    o = olive * (1 - body) + black * body; o = o * (1 - dr) + drag * dr; o = o * (1 - goat) + ash * goat
    return (np.clip(o, 0, 1) * 255).round().astype(np.uint8)


PAD = 26; SKZ = float(os.environ.get('SKZ', 1.18))
# by direction (S SW W NW N NE E SE): the head's place from the frame's centre, standing; its muzzle's way; its length
HEAD = {0: (24, -16), 1: (-21, -14), 2: (-53, -37), 3: (-53, -70), 4: (-25, -91), 5: (15, -94), 6: (51, -74), 7: (55, -40)}
WAY = {0: (0, 1), 1: (-.50, .86), 2: (-.88, .48), 3: (-.93, .36), 4: (-.55, -.55), 5: (.90, .30), 6: (.86, .50), 7: (.55, .84)}
LEN = {0: 24, 1: 25, 2: 27, 3: 23, 4: 12, 5: 19, 6: 25, 7: 25}


def follow(fr, pal, ids, d, start):
    """on each frame of a cycle: (the head's place, its way, how much of it shows) or None"""
    out = []; P = np.array(start, float); ref = np.array(WAY[d], float); ref /= np.hypot(*ref); ang = 0.; lost = 0
    for i in ids:
        a, x, y = fr[i]; c = pal[a] * (a > 1)[..., None]; l = c @ np.array([.3, .59, .11], np.float32); sat = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), 1e-3)
        n, lab, st, ce = cv2.connectedComponentsWithStats(((l > .50) & (sat < .16) & (a > 1)).astype(np.uint8), connectivity=8); got = []
        for j in range(1, n):
            ys, xs = np.nonzero(lab == j)
            if len(xs) < 3: continue
            q = np.stack([xs - x, ys - y], 1).astype(float); m = q.mean(0)
            got.append((len(xs), m, q))
        near = [g for g in got if np.hypot(*(g[1] - P)) < 17]
        if not near:                                                                       # a leap: the nearest that can be a muzzle
            far = sorted((np.hypot(*(g[1] - P)), k) for k, g in enumerate(got) if g[0] >= 7 and np.hypot(*(g[1] - P)) < 30 + 5 * lost)
            if far: near = [g for g in got if np.hypot(*(g[1] - got[far[0][1]][1])) < 14]
        got = near
        if not got: lost += 1; out.append(None); continue
        lost = 0
        q = np.concatenate([g[2] for g in got]); P = q.mean(0); big = max(got, key=lambda g: g[0])
        if d in (0, 1, 2, 6, 7) and big[0] >= 12:
            w, v = np.linalg.eigh(np.cov((big[2] - big[1]).T) + np.eye(2) * .05); e = v[:, 1]; e = e if e @ ref > 0 else -e
            t = np.arctan2(ref[0] * e[1] - ref[1] * e[0], ref @ e)
            if w[1] > 2.2 * w[0]: ang = .5 * ang + .5 * float(np.clip(t, -(.3 if d == 6 else .6), .3 if d == 6 else .6))
        R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); e = R @ ref
        out.append(((big[1] if d in (0, 1, 2, 6, 7) and big[0] >= 12 else P + e * 2), e, len(q)))
    return out


def croc(rgb, mask, at, e, d, open_):
    """the crocodile's head: at, the muzzle's middle of the goat; e, its way"""
    import cairocffi as cairo
    S = 4; h, w = mask.shape; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S); c = cairo.Context(sf); L = LEN[d]
    o = at - e * L * .42; n = np.array([-e[1], e[0]]); top = d in (0, 1, 7, 4)
    if not top and n[1] > 0: n = -n                                                       # v upwards
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.scale(S, S); WD = 1.18
    T = lambda u, v, t=0.: (lambda uu, vv: (o[0] + e[0] * uu + n[0] * vv * WD, o[1] + e[1] * uu + n[1] * vv * WD))(3 + (u - 3) * np.cos(t) + v * np.sin(t), -(u - 3) * np.sin(t) + v * np.cos(t))
    def poly(pts, col, t=0., line=.9):
        for k, p in enumerate(pts): (c.move_to if k == 0 else c.line_to)(*T(*p, t))
        c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(.025, .03, .018); c.set_line_width(line); c.stroke()
    def dot(u, v, r, col, t=0.): c.arc(*T(u, v, t), r, 0, 7); c.set_source_rgb(*col); c.fill()
    def seg(a, b, wd, col, t=0.): c.move_to(*T(*a, t)); c.line_to(*T(*b, t)); c.set_line_width(wd); c.set_source_rgb(*col); c.stroke()
    DK, MD, LT, IV, EY = (.085, .108, .048), (.150, .190, .075), (.300, .350, .165), (.86, .84, .70), (.70, 1., .15)
    if top:
        W = 1. if d in (0, 4) else .92
        poly([(-5, -4.6 * W), (0, -6.2 * W), (4, -5.4 * W), (7, -3.6 * W), (L * .72, -2.6 * W), (L * .86, -3.3 * W), (L, -2.2 * W), (L + .8, 0), (L, 2.2 * W), (L * .86, 3.3 * W), (L * .72, 2.6 * W), (7, 3.6 * W), (4, 5.4 * W), (0, 6.2 * W), (-5, 4.6 * W)], MD)
        if d != 4:
            for k in range(4):
                u = 7.5 + k * (L - 9) / 3.6
                for v in (-1, 1): seg((u, v * 3.0 * W), (u + .4, v * 4.5 * W), 1.0, IV)
        seg((-4, 0), (L * .7, 0), 1.5, LT); seg((-4, -2.6), (3, -2.6), .9, DK); seg((-4, 2.6), (3, 2.6), .9, DK)
        for v in (-1, 1): dot(2.6, v * 3.9 * W, 1.75, DK); (dot(2.9, v * 4.0 * W, 1.05, EY) if d != 4 else None); dot(L - 1.2, v * 1.3, .6, DK)
    else:
        t = -.15 - .45 * open_
        poly([(-5, -1), (2, -.6), (L * .5, -.6), (L - 2, -.8), (L - 1.4, -2.2), (L * .6, -3.2), (4, -4.8), (-4, -5)], LT, t)              # the lower jaw
        if open_ > .25: poly([(3, 0), (L - 4, -.2), (L - 4, -1.0 - 5 * open_), (3, -1)], (.23, .045, .04), 0, .3)
        for k in range(4): u = 7 + k * (L - 10) / 3.2; seg((u, -.8), (u + .2, .9), .9, IV, t)
        poly([(-5.5, 4.4), (-1, 5.6), (1.5, 7.4), (4.4, 7.0), (6, 4.6), (L * .6, 2.9), (L - 3.2, 3.0), (L - 1.6, 4.0), (L + .4, 2.6), (L + .4, .4), (L * .7, .1), (5, -.6), (-5, -2)], MD)
        for k in range(5): u = 6 + k * (L - 7.5) / 4.2; seg((u, .2), (u - .2, -1.7), 1.0, IV)
        seg((-4.5, 3.4), (1, 4.6), 1.5, LT); seg((6.4, 3.4), (L - 4, 2.2), 1.1, LT); dot(3.1, 5.3, 1.7, DK); dot(3.4, 5.4, 1.1, EY); dot(L - 1.4, 2.7, .6, DK)
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(h * S, w * S, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255
    a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); m = a[..., 3] > .5; col = a[..., :3] / np.maximum(a[..., 3:], 1e-3)
    rgb[m] = (np.clip(col[m], 0, 1) * 255).astype(np.uint8); mask[m] = 2; return m


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'semptriolix'))
import parts as PT                                                                         # the manti-drake's horns
from parts import P3
# the dragon head's brow from the frame's centre, standing, by direction; at the end of the leap (A4, CA)
BROW = {0: (-29, -21), 1: (-57, -47), 2: (-53, -80), 3: (-20, -103), 4: (25, -103), 5: (60, -79), 6: (61, -41), 7: (13, -20)}
BROW4 = {0: (-22, -20), 1: (-56, -49), 2: (-63, -66), 3: (-36, -97), 4: (25, -103), 5: (59, -77), 6: (62, -40), 7: (8, -8)}


# the fall: the dragon head's brow read by eye, frames 12 14 16 18 (it lies still from there)
FALL = {0: ((-19, 3), (-22, -13), (-5, 29), (-7, 19)), 1: ((-55, -21), (-49, -28), (-52, 19), (-54, 24)), 2: ((-50, -49), (-45, -58), (-70, -17), (-67, -12)), 3: ((-23, -78), (-27, -82), (-56, -57), (-46, -49)), 4: ((21, -75), (20, -81), (4, -70), (9, -58)), 5: ((56, -52), (50, -57), (57, -47), (57, -35)), 6: ((55, -22), (52, -30), (70, -10), (70, 4)), 7: ((22, 2), (20, -8), (47, 25), (44, 30))}
KNOWN = {}


def brow(fr, pal, ids, start, back):
    """the brow on each frame of a cycle, by correlation on the dragon's own colours (backwards if back); None where it does not show"""
    W, H, PX, PY, r, z = 420, 380, 210, 225, 10, 15; P = np.array(start, float) + (PX, PY); out = {}; T = T0 = None
    for k in (range(len(ids) - 1, -1, -1) if back else range(len(ids))):
        a, x, y = fr[ids[k]]; C = np.zeros((H, W, 3), np.float32); M = np.zeros((H, W), np.uint8); ys, xs = np.nonzero(a > 1)
        yy, xx = ys + PY - y, xs + PX - x; ok = (yy >= 0) & (yy < H) & (xx >= 0) & (xx < W); C[yy[ok], xx[ok]] = pal[a[ys[ok], xs[ok]]]; M[yy[ok], xx[ok]] = 1
        n = cv2.GaussianBlur(M.astype(np.float32), (0, 0), 1.6) + 1e-4; b = np.dstack([cv2.GaussianBlur(C[..., i], (0, 0), 1.6) / n for i in range(3)]).astype(np.float32)
        h = cv2.cvtColor(np.clip(b, 0, 1), cv2.COLOR_RGB2HSV); D = ((h[..., 0] > 39) & (h[..., 0] < 75) & (h[..., 1] > .25) & (M > 0)).astype(np.float32)
        G = np.dstack([np.clip(C.mean(-1) * 2.4, 0, 1) * D, D * .6]).astype(np.float32); px, py = (int(round(v)) for v in P)
        if T is not None:
            A = G[py - r - z:py + r + z + 1, px - r - z:px + r + z + 1]
            m = sum(cv2.matchTemplate(A[..., c], T[..., c], cv2.TM_CCORR_NORMED) + .6 * cv2.matchTemplate(A[..., c], T0[..., c], cv2.TM_CCORR_NORMED) for c in (0, 1))
            q, p_ = np.mgrid[-z:z + 1, -z:z + 1]; j = np.unravel_index((np.nan_to_num(m) - .0012 * (p_ ** 2 + q ** 2)).argmax(), m.shape)
            P = np.clip(np.array([px + j[1] - z, py + j[0] - z], float), 30, (W - 31, H - 31)); px, py = int(P[0]), int(P[1])
        elif back:                                                                         # the start of a leap: the nearest dragon there
            q, p_ = np.mgrid[-26:27, -26:27]; F = cv2.boxFilter(D, -1, (15, 13))[py - 26:py + 27, px - 26:px + 27] - .012 * np.hypot(q, p_); j = np.unravel_index(F.argmax(), F.shape)
            if D[py - 5:py + 9, px - 7:px + 8].mean() < .45: P = np.array([px + j[1] - 26, py + j[0] - 28], float); px, py = int(P[0]), int(P[1])
        seen = D[py - 5:py + 9, px - 7:px + 8].mean()
        if seen > .2: T = G[py - r:py + r + 1, px - r:px + r + 1]; T0 = T if T0 is None else T0
        out[k] = P - (PX, PY) if seen > .2 else None
    return [out[k] for k in range(len(ids))]


def skull(w, h, c, dd, turn, gape, z):
    """a dragon's bare skull seen from direction dd (16ths), turned by an angle on the picture: rgba"""
    import cairocffi as cairo
    S = 4; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S); K = cairo.Context(sf); K.scale(S, S); K.translate(.5, .5); K.set_line_join(cairo.LINE_JOIN_ROUND); K.set_line_cap(cairo.LINE_CAP_ROUND)
    R_, U_, F_ = P3.facing_axes(dd); pr = lambda v: np.array(P3.proj(v)[:2]) / 8; dv = np.array([0, -.38, 1.]); dv /= np.linalg.norm(dv); f = pr(U_ * dv[1] + F_ * dv[2]); lat = pr(R_); up = pr(U_ * .93 + F_ * .30); m = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]]); f, lat, up = m @ f, m @ lat, m @ up; up = up / (np.linalg.norm(up) + 1e-6)
    T = lambda u, v=0., s=0.: c + (f * u + up * v + lat * s) * z; toward = f[1] > -.12 or abs(f[0]) > .55; front = abs(f[0]) < .60; near = 1 if lat[1] > 0 else -1
    DK, B0, B1, B2 = (.03, .034, .024), np.array([.45, .45, .34]), np.array([.68, .67, .53]), np.array([.90, .89, .76])
    def stroke(P, col, wd): [(K.move_to if i == 0 else K.line_to)(*p) for i, p in enumerate(P)]; K.set_source_rgb(*np.clip(col, 0, 1)); K.set_line_width(wd * z); K.stroke()
    def poly(P, col, wd=.9): [(K.move_to if i == 0 else K.line_to)(*p) for i, p in enumerate(P)]; K.close_path(); K.set_source_rgb(*np.clip(col, 0, 1)); K.fill_preserve(); K.set_source_rgb(*DK); K.set_line_width(wd * z); (K.stroke() if wd else K.new_path())
    def disc(p, r, col): K.arc(p[0], p[1], r * z, 0, 7); K.set_source_rgb(*np.clip(col, 0, 1)); K.fill()
    def horn(s):                                                                             # out and back from the temple, then down and round to the front
        C = [np.array(q, float) for q in ((-1.5, 3.6, 3.0 * s), (-8.5, 9.5, 8.5 * s), (-13.0, 1.5, 14.5 * s), (-2.5, -8.0, 13.5 * s), (6.5, -6.0, 10.5 * s))]; n = 22
        P = [T(*sum(math.comb(4, j) * (1 - t) ** (4 - j) * t ** j * C[j] for j in range(5))) for t in np.linspace(0, 1, n)]; W = [6.2 * (1 - i / (n - 1)) ** .75 + 1.0 for i in range(n)]
        for i in range(n - 1): stroke([P[i], P[i + 1]], DK, W[i] + 1.9)
        for i in range(n - 1): stroke([P[i], P[i + 1]], (B1 if i % 3 else B0) * (.80 + .2 * i / n), W[i])
        for i in range(n - 1): q = np.array([-.35, -.75]) * W[i] * .22 * z; stroke([P[i] + q, P[i + 1] + q], B2 * .97, W[i] * .30)
    def face():
        g = gape
        # the lower jaw, bare, its teeth
        J = -2.6 - 6.5 * g; stroke([T(1, -2.2), T(9, -3.0 + (J + 2.6) * .6), T(16.5, -2.4 + J + 1.8)], DK, 5.0); 
        if g > .12: poly([T(3, -1.5, -2.0), T(3, -1.5, 2.0), T(17, -1.5, 1.6), T(16, J + 1, 0)], (.16, .42, .05), 0)
        stroke([T(1, -2.2), T(9, -3.0 + (J + 2.6) * .6), T(16.5, -2.4 + J + 1.8)], B0, 3.4)
        # brow, cheekbones, the long snout
        for q, e in ((DK, 1.8), (B1, 0)): stroke([T(0, 1.4), T(5, 1.0)], q, 11.0 + e); stroke([T(5, .8), T(12, -.2)], q, 7.6 + e); stroke([T(12, -.2), T(18.0, -1.0)], q, 5.6 + e)
        for s in (-1, 1) if front else (near,):
            for q, e in ((DK, 1.5), (B1 * .95, 0)): stroke([T(-1.0, -1.2, 4.6 * s), T(5.5, -1.6, 3.2 * s)], q, 3.4 + e)
        stroke([T(-1.5, 3.4), T(6, 2.6), T(12.5, 1.2), T(17.5, .2)], B2, 2.5)                              # the lit ridge
        for i in range(4): u = 7 + i * 2.6; stroke([T(u, 2.2 - i * .4, -1.2), T(u + .4, 2.2 - i * .4, 1.2)], B0, .8)     # sutures
        for s in (-1, 1) if front else (near,):                                              # sockets, nostrils, fangs
            o = 1. if front else .5; stroke([T(1.6, 1.9, 4.0 * s * o), T(5.4, .7, 3.0 * s * o)], (.02, .025, .015), 4.6); disc(T(3.7, 1.2, 3.4 * s * o), 1.75, (.42, .95, .06)); disc(T(3.9, 1.3, 3.4 * s * o), .85, (.85, 1., .45)); stroke([T(14.6, .4, 1.5 * s * o), T(16.4, -.2, 1.2 * s * o)], (.05, .055, .035), 1.5)
            for u, l in ((8.5, 2.0), (11.0, 2.4), (13.4, 2.6), (16.4, 4.2)): stroke([T(u, -1.6 - (u - 8) * .06, 2.4 * s * o), T(u + .3, -1.6 - l, 2.4 * s * o)], DK, 2.0); stroke([T(u, -1.6, 2.4 * s * o), T(u + .3, -1.4 - l, 2.4 * s * o)], B2, 1.15)
        for s in (-1, 0, 1): e = T(-4.5, 6.8 - abs(s) * 1.4, 3.0 * s); stroke([T(-.5, 4.0, 2.4 * s), e], DK, 2.8); stroke([T(-.5, 4.0, 2.4 * s), e], B0, 1.5)      # spikes behind the brow
    def nape():
        for q, e in ((DK, 1.8), (B1 * .92, 0)): stroke([T(-1.2, .6, -2.2), T(-1.2, .6, 2.2)], q, 10.5 + e); stroke([T(2, .4), T(12, -1.0)], q, 6.0 + e) if not front else None
        stroke([T(-1.5, 3.4, -2.0), T(-1.5, 3.4, 2.0)], B2 * .95, 2.6); stroke([T(-1.8, -2.4, -1.2), T(-1.8, -2.4, 1.2)], (.10, .11, .07), 3.0)
        for s in (-1, 0, 1): e = T(-4.0, 7.0 - abs(s) * 1.4, 3.0 * s); stroke([T(-.5, 4.0, 2.4 * s), e], DK, 2.8); stroke([T(-.5, 4.0, 2.4 * s), e], B0, 1.5)
    if front:
        if toward: horn(-1); horn(1); face()
        else: nape(); horn(-1); horn(1)
    else: horn(-near); face(); horn(near)
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(h * S, w * S, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); al = a[..., 3:]; a[..., :3] /= np.maximum(al, 1e-3); return a


_F0 = {}


def horns(a, rgb, x, y, at, d, raw, open_=0., LM=None):
    if at is None: return a, rgb, x, y
    a0, x0_, y0_, pal = raw; c0 = pal[a0] * (a0 > 1)[..., None]; hh = cv2.cvtColor(c0.astype(np.float32), cv2.COLOR_RGB2HSV); own = cv2.morphologyEx(((hh[..., 0] > 38) & (hh[..., 0] < 78) & (hh[..., 1] > .22) & (a0 > 1)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    P_ = PAD + 8; a = np.pad(a, P_); rgb = np.pad(rgb, ((P_, P_), (P_, P_), (0, 0))); x += P_; y += P_; h, w = a.shape; dd = d * 2; c = np.array(at, float) + (x, y)
    R_, U_, F_ = P3.facing_axes(dd); f = np.array(P3.proj(U_ * -.38 + F_)[:2]); f = f / (np.linalg.norm(f) + 1e-6)
    # where the muzzle really points: the dragon's own pixels ahead of the brow
    ys, xs = np.nonzero(own); q = np.stack([xs - x0_ - at[0], ys - y0_ - at[1]], 1).astype(float); r = np.hypot(q[:, 0], q[:, 1]); t = 0.
    if d not in (3, 4, 5):
        k = (r > 8) & (r < 26) & (q @ f > .45 * r)
        if k.sum() > 30: g = (q[k] * r[k][:, None]).sum(0); g /= np.hypot(*g); t = float(np.clip(np.arctan2(f[0] * g[1] - f[1] * g[0], f @ g), -.6, .6)) * .8
    sk = skull(w, h, c + f * 1.0, dd, t, open_, SKZ); m = sk[..., 3] > .5
    if LM is not None and d <= 3:                                                                # the far head, or beside: what is nearer hides it
        ys_, xs_ = np.nonzero(LM & ((own == 0) if d >= 3 else True)); H_ = np.zeros((h, w), bool); yy_, xx_ = ys_ + y - y0_, xs_ + x - x0_; ok_ = (yy_ >= 0) & (yy_ < h) & (xx_ >= 0) & (xx_ < w); H_[yy_[ok_], xx_[ok_]] = True
        if CM[0] is not None and d in (1, 2, 3): H_ |= np.pad(CM[0], P_)
        m &= ~H_
    mask = np.where(a > 1, 2, a).astype(np.uint8); rgb = rgb.copy()
    # the scaled head under it: off where it shows round the skull, dark where something lies behind
    O = np.zeros(mask.shape, bool); yy, xx = ys + y - y0_, xs + x - x0_; ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w) & (q @ f > (1 if d not in (3, 4, 5) else 99)) & (r < 34); O[yy[ok], xx[ok]] = True; O &= ~m; O &= (np.hypot(*(np.mgrid[0:h, 0:w][::-1] - c[:, None, None])) > 12) & (np.abs(np.mgrid[0:h, 0:w][1] - c[0]) < 14) if d == 0 else True; rgb[O] = (rgb[O] * .42).astype(np.uint8)
    rgb[m] = (np.clip(sk[..., :3][m], 0, 1) * 255).astype(np.uint8); mask[m] = 2
    ys, xs = np.nonzero(mask); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; return mask[y0:y1, x0:x1], rgb[y0:y1, x0:x1], x - x0, y - y0


# the lion's face from the frame's centre, standing; its mane's middle from there, and its size: who hides whom
LION = {0: (0, -17), 1: (-36, -20), 2: (-52, -50), 5: (44, -76), 6: (58, -54), 7: (43, -24)}; LIONF = {0: (19, 20), 1: (-42, 22), 2: (-55, 3), 5: (52, -44), 6: (62, -22), 7: (68, 9)}
MANE = {0: (0, -9, 23), 1: (12, -6, 25), 2: (14, -3, 25), 5: (-11, -3, 22), 6: (-13, -4, 25), 7: (-10, -8, 25)}; KNOWNL = {}


def lion(fr, pal, ids, d, start, back):
    """the lion's golden face on each frame of a cycle"""
    P = np.array(start, float); out = {}; lost = 0; r = 0; order = range(len(ids) - 1, -1, -1) if back else range(len(ids))
    for k in order:
        a, x, y = fr[ids[k]]; m = (a > 1).astype(np.float32); c = pal[a] * m[..., None]; n = cv2.GaussianBlur(m, (0, 0), 1.3) + 1e-3; h = cv2.cvtColor(np.clip(np.dstack([cv2.GaussianBlur(c[..., i], (0, 0), 1.3) / n for i in range(3)]), 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV)
        g = ((h[..., 0] > 25) & (h[..., 0] < 50) & (h[..., 1] > .28) & (h[..., 2] > .56) & (a > 1)).astype(np.uint8); nn, lab, st, ce = cv2.connectedComponentsWithStats(g, connectivity=4); best = None
        for j in range(1, nn):
            if st[j, 4] < 14: continue
            ys, xs = np.nonzero(lab == j); near = np.hypot(xs - x - P[0], ys - y - P[1]) < 15
            if near.sum() >= 10:
                q = np.array([np.mean(xs[near]) - x, np.mean(ys[near]) - y]); v = np.hypot(*(q - P)) - .05 * near.sum()
                if best is None or v < best[0]: best = (v, q)
        if best is not None: P = P + (best[1] - P) * .9; lost = 0
        out[k] = P.copy()
    return [out[k] for k in range(len(ids))]


def mane(raw, at, d):
    """the lion's pixels on a frame of the game's: round its face, the dragon's own left out"""
    a0, x, y, pal = raw; yy, xx = np.mgrid[:a0.shape[0], :a0.shape[1]]
    if d in (3, 4) or at is None: return a0 > 1
    dx, dy, r = MANE[d]; h = cv2.cvtColor((pal[a0] * (a0 > 1)[..., None]).astype(np.float32), cv2.COLOR_RGB2HSV); L = (a0 > 1) & (np.hypot(xx - x - at[0] - dx, yy - y - at[1] - dy) < r)
    if d in (1, 2): L |= (a0 > 1) & ((yy - y > at[1] + 2) & (xx - x > at[0] - 16) | (np.hypot(xx - x - at[0], yy - y - at[1]) < 16))                      # what is under its chin
    dr = (h[..., 0] > 37) & (h[..., 0] < 80) & (h[..., 1] > .22) & ~((h[..., 2] > .60) & (h[..., 0] < 50)) & (np.hypot(xx - x - at[0], yy - y - at[1]) > 14); dr = cv2.morphologyEx(dr.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8)); n_, l_, t_, _ = cv2.connectedComponentsWithStats(dr, connectivity=8); dr = (dr > 0) & (t_[l_, 4] > 60)
    if d in (1, 2): dr &= (yy - y < at[1] - 4) | (xx - x < at[0] - 12)                                 # under the lion's brow nothing of the dragon is nearer
    return L & ~dr


CM = [None]


def crocodile(a, rgb, pal, x, y, hd, d, open_, LM=None):
    a = np.pad(a, PAD); rgb = np.pad(rgb, ((PAD, PAD), (PAD, PAD), (0, 0))); x += PAD; y += PAD
    CM[0] = None
    if hd is None: return a, rgb, x, y
    at, e, size = hd; at = at + np.array([x, y]) + .5; mask = np.where(a > 1, 2, a).astype(np.uint8)
    # the horns and ears: the thin greys round the head's back
    c = pal[np.where(a > 1, a, 0)] * (a > 1)[..., None]; sat = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), 1e-3); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    b = at - e * (9 if d in (0, 1, 2, 6, 7) else 4) + np.array([0, -3]); near = np.hypot(xx - b[0], yy - b[1]) < 17
    grey = (a > 1) & (sat < .38) & near; body = cv2.morphologyEx((a > 1).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    gone = grey & ~body; mask[gone] = 0
    bright = grey & ~gone & (c @ np.array([.3, .59, .11], np.float32) > .30)
    if bright.any(): rgb = cv2.inpaint(rgb, cv2.dilate(bright.astype(np.uint8), np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA)
    keep = (rgb.copy(), mask.copy()); cm = croc(rgb, mask, at, e, d, open_)
    if LM is not None and d in (5, 6, 7): q = np.pad(LM, PAD) & cm; q &= ~bright; rgb[q] = keep[0][q]; mask[q] = np.maximum(keep[1][q], 2); cm = cm & ~q      # the far head: the lion's mane hides it
    nn, lab, st, _ = cv2.connectedComponentsWithStats((mask > 1).astype(np.uint8), connectivity=8)       # crumbs of horn
    for j in range(1, nn):
        if st[j, 4] < 14: mask[(lab == j) & (np.hypot(xx - at[0], yy - at[1]) < 34)] = 0
    ys, xs = np.nonzero(mask); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    CM[0] = cm[y0:y1, x0:x1]; return mask[y0:y1, x0:x1], rgb[y0:y1, x0:x1], x - x0, y - y0


def write(path, fr, cy, lut):
    px = np.concatenate([o[a > 1] for a, o, _, _ in fr]); g = px[(px[:, 1] > 150) & (px[:, 2] < 110) & (px[:, 1] > px[:, 0].astype(int) + 40)]; b_ = px[px.min(1) > 90]; px = np.concatenate([px] + [g] * (1 + len(px) // (150 * max(1, len(g)))) + [b_] * 2); q = Image.fromarray(px[None]).quantize(254, method=Image.Quantize.MEDIANCUT); p = (q.getpalette() + [0] * 762)[:762]
    pal = struct.pack('<4B4B', 0, 255, 0, 0, 0, 0, 0, 0) + b''.join(struct.pack('<4B', p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 0) for i in range(254))
    fo = 0x18; po = fo + 12 * len(fr) + 4 * len(cy); lo = po + 1024; o0 = lo + 2 * len(lut); head = bytearray(); blob = bytearray()
    for a, o, x, y in fr:
        qa = np.array(Image.fromarray(o).quantize(palette=q, dither=Image.Dither.NONE), np.uint8) + 2
        head += struct.pack('<HHhhI', a.shape[1], a.shape[0], x, y, (o0 + len(blob)) | 0x80000000); blob += np.where(a > 1, qa, a).astype(np.uint8).tobytes()
    head += b''.join(struct.pack('<HH', *c) for c in cy)
    d = b'BAM V1  ' + struct.pack('<HBBIII', len(fr), len(cy), 0, fo, po, lo) + head + pal + b''.join(struct.pack('<H', i) for i in lut) + blob
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9))


DBG_ = []; PALS = {}; os.makedirs(OUT, exist_ok=True); LAST = {}; LASTB = {}
ORDER = os.environ['ACTS'].split() if 'ACTS' in os.environ else ['sd', 'sc', 'wk', 'a1', 'a2', 'a3', 'a4', 'ca', 'sp', 'gh', 'de', 'tw', 'sl', 'gu']
for act in ORDER:
    for east in ('', 'e'):
        f = f'{SRC}/mchi{act}{east}.bam'
        if not os.path.exists(f): continue
        fr, pal, cy, lut = read(f); done = {}; PALS[act + east] = pal
        for d, (n, s0) in enumerate(cy):
            if not n: continue
            ids = lut[s0:s0 + n]; start = LAST.get(d, HEAD[d]) if act in ('tw', 'sl', 'gu') else HEAD[d]
            hs = follow(fr, pal, ids, d, start); ok = [h for h in hs if h]
            if act == 'de' and ok: LAST[d] = tuple(ok[-1][0])
            leap = act in ('a4', 'ca')
            bs = brow(fr, pal, ids, BROW4[d] if leap else LASTB.get(d, BROW[d]) if act in ('tw', 'sl') else BROW[d], leap or act == 'gu')
            if act == 'de' and any(b is not None for b in bs): LASTB[d] = tuple([b for b in bs if b is not None][-1])
            if act == 'de':
                for k, p in zip((12, 14, 16, 18, 22), FALL[d] + FALL[d][-1:]): bs[k] = np.array(p, float)
                for k in (13, 15, 17, 19, 20, 21): bs[k] = None
            if act == 'gu': bs[0] = np.array(FALL[d][3], float); bs = [b if b is None or np.hypot(*(b - (np.array(FALL[d][3]) + (np.array(BROW[d]) - FALL[d][3]) * k / (n - 1)))) < 26 else None for k, b in enumerate(bs)]
            if act in ('tw', 'sl'): bs = [KNOWN.get((d,) + fr[i][0].shape + (fr[i][0].tobytes(),)) for i in ids]
            kn = [k for k, b in enumerate(bs) if b is not None]                             # so pale a head may not blink: the gaps filled
            if kn: bs = [np.array([np.interp(k, kn, [bs[j][q] for j in kn]) for q in (0, 1)]) for k in range(n)]
            else: print('no brow', act, d)
            if act == 'de':
                for i, b_ in zip(ids, bs): KNOWN[(d,) + fr[i][0].shape + (fr[i][0].tobytes(),)] = b_
            ls = [None] * n
            if d in LION:
                ls = lion(fr, pal, ids, d, LIONF[d] if act == 'tw' else LION[d], act in ('gu', 'a4', 'ca'))
                if act in ('a4', 'ca') and d < 2: q_ = (((12, 5), (10, 0), (17, 2), (15, 18), (13, 18), (13, 15), (10, 15), (3, -5)), ((-13, 5), (-13, 5), (-27, -10), (-32, 10), (-30, 10), (-30, 8), (-30, 2), (-40, -12)))[d]; ls = [np.array([np.interp(k, range(0, 16, 2), [p[j] for p in q_]) for j in (0, 1)]) for k in range(n)]
                if act == 'de':
                    for k in range(17, n): ls[k] = np.array(LIONF[d], float)
                    ls[16] = (ls[15] + ls[17]) / 2 if n > 17 else ls[16]
                    for i, b_ in zip(ids, ls): KNOWNL[(d,) + fr[i][0].shape + (fr[i][0].tobytes(),)] = b_
                if act in ('tw', 'sl'): ls = [KNOWNL.get((d,) + fr[i][0].shape + (fr[i][0].tobytes(),), q) for i, q in zip(ids, ls)]
            for k, (i, h) in enumerate(zip(ids, hs)):
                if i in done: continue
                a, x, y = fr[i]; o = np.sin(np.pi * k / max(1, n - 1)) if act in ('a1', 'a2', 'a3', 'a4', 'ca') else 0.
                if 'DBG' in os.environ and k % 2 == 0: DBG_.append((act, d, k, a, x, y, mane((a, x, y, pal), ls[k], d)))
                done[i] = (lambda LM: horns(*crocodile(a, recolour(a, pal), pal, x, y, h, d, o, LM), bs[k], d, (a, x, y, pal), o, LM))(mane((a, x, y, pal), ls[k], d))
        for i, (a, x, y) in enumerate(fr): done.setdefault(i, (a, recolour(a, pal), x, y))
        write(f'{OUT}/nydm{act}{east}.bam', [done[i] for i in range(len(fr))], cy, lut)
        print(act + east, [sum(h is None for h in follow(fr, pal, lut[s0:s0 + n], d, HEAD[d])) for d, (n, s0) in enumerate(cy) if n], flush=True)

if 'DBG' in os.environ:
    R_ = []
    for act in ('wk', 'a1', 'a4', 'de'):
        for d in (0, 1, 2, 5, 6, 7):
            row = []
            for q in [q for q in DBG_ if q[0] == act and q[1] == d][:8]:
                v = np.full((190, 190, 3), 90, np.uint8); a, x, y, L = q[3:]; rgb = (PALS[act + ('e' if d > 4 else '')][a] * 255).astype(np.uint8); rgb[L] = rgb[L] // 2 + np.array([127, 0, 127], np.uint8); ys, xs = np.nonzero(a > 1); yy, xx = ys - y + 130, xs - x + 95; ok = (yy >= 0) & (yy < 190) & (xx >= 0) & (xx < 190); v[yy[ok], xx[ok]] = rgb[ys[ok], xs[ok]]; row.append(v)
            while len(row) < 8: row.append(np.zeros((190, 190, 3), np.uint8))
            R_.append(np.hstack(row))
    for i, n_ in enumerate(('wk', 'a1', 'a4', 'de')): Image.fromarray(np.vstack(R_[i * 6:i * 6 + 6])).save(f'/home/claude/icons/dbg_{n_}.png')
