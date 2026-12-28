"""Fyzz'Tikrana's animation NYFT (2026-12-27): the game's great wyvern (MWYV, its
four quarters put together, wyv.py) in the black dragon spirits' colours: black
scales with an olive sheen, olive wings with paler bones, an ivory sting, the
spirits' ivory horns on its brow (followed by head.py, by hand below where it
dives, turns or falls), a shadow (the game's has none). Its tail strike (A3)
is the game's own. Some of its fall's frames lack a quarter: they are left out.
LOOK=drake (2026-12-28, the user's): the wyvern drakes' NYWD instead, more of a black dragon: its
head the dracimera's bare skull, great horns curled forward, eyes burning green (works/brood/skull.py),
and a green sheen on the wings.
Usage: [LOOK=drake] build.py <folder of mwyv*.bam> <out folder>"""
import heapq, os, struct, sys, zlib
import numpy as np, cv2, cairocffi as cairo
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from wyv import load, CELL, AX, AY
from head import heads
SRC, OUT = sys.argv[1], sys.argv[2]
DRAKE = os.environ.get('LOOK') == 'drake'; PRE = 'nywd' if DRAKE else 'nyft'; SKZ = float(os.environ.get('SKZ', 1.05))
if DRAKE: sys.path.insert(0, os.path.join(HERE, '..', 'brood')); from skull import skull
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
el = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
W16 = (0, 2, 4, 6, 8)                                                     # the drawn facings, in sixteenths from the south by the west
# (action, facing): first frame, then (x, y[, facing]) of the brow
HAND = {('A1', 0): (5, (165, 158), (165, 162), (165, 158), (166, 155), (168, 161), (167, 160)),
        ('A1', 1): (5, (115, 147), (115, 150), (113, 144), (113, 142), (119, 152), (118, 149)),
        ('A1', 2): (5, (99, 115), (98, 118), (97, 111), (97, 109), (98, 120), (98, 117)),
        ('A1', 3): (5, (123, 88), (125, 88), (124, 88), (122, 83), (122, 83), (122, 81), (120, 91), (121, 89)),
        ('A1', 4): (5, (165, 77), (165, 78), (165, 74), (165, 72), (164, 81), (165, 80)),
        ('A2', 0): (4, (166, 119), (166, 122)), ('A2', 1): (4, (115, 109), (108, 111)), ('A2', 2): (4, (96, 78), (87, 80)),
        ('A3', 0): (5, (192, 142, 0), (203, 140, 1), (203, 138, 2), (200, 137, 2), (192, 138, 2), (180, 138, 1)),
        ('A3', 1): (5, (138, 142, 2), (157, 146, 3), (158, 145, 3), (154, 141, 3), (143, 137, 3), (128, 129, 3)),
        ('A3', 2): (5, (100, 118, 4), (117, 126, 4), (117, 125, 4), (113, 120, 4), (107, 111, 5), (103, 101, 5)),
        ('A3', 3): (5, (108, 87, 5), (108, 100, 10), (109, 99, 10), (111, 94, 9), (113, 84, 9), (115, 77, 8)),
        ('A3', 4): (5, (144, 69, 7), (136, 81, 12), (137, 80, 12), (141, 76, 12), (147, 68, 12), (153, 63, 10))}
FALL = {0: {0: (122, 119, 2), 1: (123, 100, 4), 2: (127, 96, 4), 5: (147, 100, 12), 11: (119, 186, 3), 12: (121, 185, 3), 13: (121, 186, 3), 14: (120, 187, 3), 15: (120, 187, 3)},
        2: {0: (123, 69, 6), 2: (143, 60, 12), 3: (146, 63, 12), 11: (124, 126, 7), 12: (124, 127, 7), 13: (124, 128, 7), 14: (123, 129, 7), 15: (123, 129, 7)}}


def recolour(rgb, m):
    c = rgb.astype(np.float32) / 255 * m[..., None]; l = c @ np.array([.3, .59, .11], np.float32); mx = c.max(-1); s = (mx - c.min(-1)) / np.maximum(mx, 1e-3); h = cv2.cvtColor(c, cv2.COLOR_RGB2HSV)[..., 0]
    warm = ((h > 14) & (h < 75) & (s > .34) & (mx > .16) & m).astype(np.uint8)                  # the scales, the legs
    warm = cv2.morphologyEx(warm, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(warm, el(3)), connectivity=8); warm *= (st[lab, 4] > 45) & (lab > 0)
    body = np.clip(cv2.GaussianBlur(cv2.morphologyEx(cv2.dilate(warm, el(3)), cv2.MORPH_CLOSE, el(5)).astype(np.float32), (0, 0), 1.) * 1.25, 0, 1)[..., None]
    pale = (s < .24) & (mx > .52) & m; gy = cv2.morphologyEx(pale.astype(np.uint8), cv2.MORPH_CLOSE, el(3)) & m
    spot = step(h, 36, 46) * step(s, .3, .5) * step(l, .28, .6)
    black = np.array([.030, .034, .026]) + (l ** 1.25)[..., None] * np.array([.40, .44, .33]) + spot[..., None] * np.array([.05, .085, .0])
    wing = np.array([.80, 1., .28]) * (.045 + (l ** 1.05) * .50)[..., None]
    bone = step(h, 0, 1) * step(mx, .42, .62) * (1 - body[..., 0]) * ((h > 330) | (h < 45)) * (s < .42)
    wing = wing * (1 - .75 * bone[..., None]) + np.array([.80, .80, .50]) * l[..., None] * (.75 * bone)[..., None]
    if DRAKE:                                                                                 # the wings' lit folds turn a clear green
        w_ = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 3.5) + 1e-3; fine = l - cv2.GaussianBlur(l * m, (0, 0), 3.5) / w_; edge = step(cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.2), .62, .92)
        wing = wing + np.array([.05, .22, .05]) * (step(fine, .02, .09) * edge * (.10 + l * .9))[..., None]
    o = wing * (1 - body) + black * body
    return np.clip(o, 0, 1), pale, m & ~(warm > 0)


def shadow(m, a):
    ys, xs = np.nonzero(m); o = np.zeros((CELL, CELL), np.uint8); M = np.float32([[1, 0, 0], [0, .30, AY + 6 - .30 * (AY - 25)]])
    s = cv2.warpAffine(m.astype(np.uint8) * 255, M, (CELL, CELL), flags=cv2.INTER_AREA); return cv2.morphologyEx((s > 90).astype(np.uint8), cv2.MORPH_CLOSE, el(5)) > 0


def horns(at, d16):
    """two long ivory horns swept back from the brow, their tips up: [(rgba, whether the far one)]"""
    ph = np.pi * d16 / 8; F = np.array([-np.sin(ph), np.cos(ph)]); R = np.array([F[1], -F[0]]); out = []; S = 4
    for sd in (-1, 1):
        P = [np.array(p, float) for p in ((2.4 * sd, .5, .5), (4.6 * sd, 4.5, -6), (7.6 * sd, 6.5, -12.5), (6.2 * sd, 16.5, -15))]
        T = np.linspace(0, 1, 26); Q = [sum(c * p for c, p in zip(((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t ** 3), P)) for t in T]
        q = [at + (F * v[2] + R * v[0]) * (1, .62) + (0, -(.84 + .62 * max(0, -F[1]) ** 2) * v[1]) for v in Q]; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CELL * S, CELL * S); c = cairo.Context(sf); c.scale(S, S); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for grow, off in ((1.1, 0), (0, 0)):
            for i in range(25):
                w = 3.0 * (1 - T[i]) ** .75 + .75; sh = .74 + .20 * T[i] - (.17 if i % 4 == 0 and i < 18 else 0)
                c.set_source_rgb(*((.045, .05, .035) if grow else (.98 * sh, .94 * sh, .76 * sh))); c.set_line_width(w + grow); c.move_to(*(q[i] + .5)); c.line_to(*(q[i + 1] + .5)); c.stroke()
        a = np.frombuffer(sf.get_data(), np.uint8).reshape(CELL * S, CELL * S, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255; a = cv2.resize(a, (CELL, CELL), interpolation=cv2.INTER_AREA)
        a[..., :3] /= np.maximum(a[..., 3:], 1e-3); out.append((a, (R * sd)[1] < -.2))
    return sorted(out, key=lambda t: not t[1])


SHIFT = float(os.environ.get('SHIFT', 1.))


def draw(f, at, d16, ground=False, eye=True, gape=0., turn=0., sting=None):
    rgb, m, _ = f; o, pale, cold = recolour(rgb, m); m = m.copy(); yy, xx = np.mgrid[:CELL, :CELL]
    # the sting: ivory; the game's own small horns: scales
    tail = pale.copy()
    if at is not None:
        near = np.hypot(xx - at[0], yy - at[1]) < 17; own = pale & near; o[own] = o[own] * 0 + np.array([.13, .145, .10]); tail &= ~near
    l = (rgb.astype(np.float32) / 255) @ np.array([.3, .59, .11], np.float32); n, lab, st, _ = cv2.connectedComponentsWithStats(tail.astype(np.uint8), connectivity=8); big = (st[lab, 4] > 14) & (lab > 0)
    core = cv2.morphologyEx(big.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); big &= (cv2.dilate(core, el(7)) > 0) & (np.hypot(xx - AX, yy - 108) > 38)      # not the wings' bones
    mx = rgb.max(-1) / 255.; sat = (rgb.max(-1) - rgb.min(-1).astype(float)) / np.maximum(rgb.max(-1), 1)
    n, lab, st, _ = cv2.connectedComponentsWithStats((cold & m).astype(np.uint8), connectivity=4)
    for j in np.unique(lab[big]): big |= (lab == j) if st[j, 4] < 200 else False
    # the tail's end: the scales' farthest from the head, along the body; the sting is what ends it
    W = cv2.morphologyEx((m & ~cold).astype(np.uint8), cv2.MORPH_CLOSE, el(5)) & m; W = W > 0; ys, xs = np.nonzero(W); p0 = at if at is not None else (xs.mean(), ys.mean())
    j = np.argmin(np.hypot(xs - p0[0], ys - p0[1])); G = np.full(W.shape, np.inf); q = [(0., int(ys[j]), int(xs[j]))]; G[ys[j], xs[j]] = 0
    while q:                                                                                  # (2.2 a pixel through what is not scales)
        g, y, x = heapq.heappop(q)
        if g > G[y, x]: continue
        for dy, dx, c in ((-1, 0, 1), (1, 0, 1), (0, -1, 1), (0, 1, 1), (-1, -1, 1.41), (-1, 1, 1.41), (1, -1, 1.41), (1, 1, 1.41)):
            v, u = y + dy, x + dx
            if m[v, u]:
                t = g + c * (1. if W[v, u] else 2.2)
                if t < G[v, u]: G[v, u] = t; heapq.heappush(q, (t, v, u))
    h = cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2HSV)[..., 0]
    yel = W & (h > 39) & (h < 70) & (sat > .33) & (mx > .3); yel &= cv2.boxFilter(yel.astype(np.float32), -1, (5, 5)) > .2
    if at is not None and d16 == 0: yel &= yy < at[1] + 14                                    # (seen from the front, not its claws)
    full = G; G = np.where(yel & np.isfinite(G), G, -1); ty, tx = np.unravel_index(G.argmax(), G.shape)
    if G.max() > 34:
        zone = np.hypot(xx - tx, yy - ty); n, lab, st, _ = cv2.connectedComponentsWithStats((cold & ~W & (zone < 32) & np.isfinite(full) & (full > G.max() - 5)).astype(np.uint8), connectivity=8)
        c = [(zone[lab == i].min(), i) for i in range(1, n) if st[i, 4] > 9]; c = min(c) if c else (99, 0)
        if c[0] < 7:
            k = lab == c[1]
            if st[c[1], 4] < 260: big = big | k
    if sting: big = big | (m & (xx >= sting[0]) & (xx < sting[1]) & (yy >= sting[2]) & (yy < sting[3]))
    o[big] = np.array([.92, .89, .70]) * np.clip(.16 + l[big] * .95, 0, .9)[..., None]
    if at is not None and DRAKE:
        ph = np.pi * d16 / 8; F = np.array([-np.sin(ph), np.cos(ph)]) * (1, .8); q = np.stack([xx - at[0], yy - at[1]], -1).astype(float); r_ = np.hypot(q[..., 0], q[..., 1])
        sk = skull(CELL, CELL, np.array(at, float) + F * SHIFT, d16, turn, gape, SKZ); k = sk[..., 3] > .5
        old = m & ~cold & (r_ < 24) & (q @ F > -2) & ~k; o[old] *= .55                       # its own head under it
        o[k] = np.clip(sk[..., :3][k], 0, 1); m |= k
    elif at is not None:
        head = cv2.morphologyEx((m & ~cold).astype(np.uint8), cv2.MORPH_CLOSE, el(3)) > 0
        for i, back in horns(np.array(at, float), d16):
            k = i[..., 3] > .42
            if back: k &= ~(head & (np.hypot(xx - at[0], yy - at[1]) < 30) & (l * 1. > .16))       # behind the head, before the wings
            o[k] = np.clip(i[..., :3][k], 0, 1); m |= k
        E = {0: ((-3, 7), (3, 7)), 1: ((-5, 5), (0, 7)), 2: ((-8, 5), (-2, 7)), 3: ((-9, 4),), 4: ((-7, 4),), 12: ((7, 4),)}.get(d16, ()) if eye else ()
        for ex, ey in E:
            x, y = at[0] + ex, at[1] + ey
            if m[y, x]: o[y, x] = (.70, 1., .15); o[y, x + (1 if ex > 0 else -1)] = (.38, .70, .08)
    sh = shadow(m, None) & ~m if not ground else (cv2.warpAffine(m.astype(np.uint8), np.float32([[1, 0, 5], [0, 1, 5]]), (CELL, CELL)) > 0) & ~m
    return (o * 255).round().astype(np.uint8), m, sh


def write(path, cyc):
    uq = []; ix = {}
    for c in cyc:
        for k in c:
            if k not in ix: ix[k] = len(uq); uq.append(k)
    fr = []
    for k, mir in uq:
        o, m, s = FR[k]; a = np.where(m, 2, np.where(s, 1, 0)).astype(np.uint8); ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        a, o, x, y = a[y0:y1, x0:x1], o[y0:y1, x0:x1], AX - x0, AY - y0
        if mir: a, o, x = a[:, ::-1], o[:, ::-1], a.shape[1] - 1 - x
        fr.append((a, np.ascontiguousarray(o), x, y))
    px = np.concatenate([o[a > 1] for a, o, _, _ in fr]); q = Image.fromarray(px[None]).quantize(254, method=Image.Quantize.MEDIANCUT); p = (q.getpalette() + [0] * 762)[:762]
    pal = struct.pack('<4B4B', 0, 255, 0, 0, 0, 0, 0, 0) + b''.join(struct.pack('<4B', p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 0) for i in range(254))
    lut = [ix[k] for c in cyc for k in c]; cy = []; n = 0
    for c in cyc: cy.append((len(c), n if c else 0)); n += len(c)
    fo = 0x18; po = fo + 12 * len(fr) + 4 * len(cy); lo = po + 1024; o0 = lo + 2 * len(lut); head = bytearray(); blob = bytearray()
    for a, o, x, y in fr:
        qa = np.array(Image.fromarray(o).quantize(palette=q, dither=Image.Dither.NONE), np.uint8) + 2
        head += struct.pack('<HHhhI', a.shape[1], a.shape[0], x, y, (o0 + len(blob)) | 0x80000000); blob += np.where(a > 1, qa, a).astype(np.uint8).tobytes()
    head += b''.join(struct.pack('<HH', *c) for c in cy)
    d = b'BAM V1  ' + struct.pack('<HBBIII', len(fr), len(cy), 0, fo, po, lo) + head + pal + b''.join(struct.pack('<H', i) for i in lut) + blob
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9))


D = load(SRC); H = heads(D); FR = {}
if DRAKE: FALL[0].update({3: (132, 96, 4, .6), 4: (140, 97, 4, 1.35)}); FALL[2].update({1: (141, 60, 12, .3), 4: (139, 55, 12, 1.2), 5: (140, 72, 4, -.4)})      # its head thrown back
STING = {(0, 4): (231, 245, 83, 97), (0, 5): (225, 237, 90, 108), (2, 4): (156, 180, 132, 152), (2, 5): (153, 176, 137, 152)}   # (x, x, y, y), where it is not found
GAPE = {'A1': (.1, .3, .6, .9, 1., .9, .7, .4, .3, .2, .1), 'A2': (.1, .4, .8, 1., .9, .6, .3, .1)}     # the drake's jaws: its bite, its breath (A1)
for a in ('SD', 'WK', 'GH', 'A1', 'A2', 'A3'):
    for d in range(5):
        P = [(x, y, W16[d]) for x, y in H[a][d]]
        if (a, d) in HAND:
            k0, *pts = HAND[a, d]
            for i, p in enumerate(pts): P[k0 + i] = p if len(p) > 2 else p + (W16[d],)
        for k, f in enumerate(D[a][d]): FR[a, d, k] = draw(f, P[k][:2], P[k][2], gape=GAPE.get(a, ())[k] if DRAKE and k < len(GAPE.get(a, ())) else 0.)
drop = lambda f, n: tuple(np.roll(x, n, 0) if i < 2 else x for i, x in enumerate(f))
for d in (0, 2):
    for k in (0, 1, 2, 3, 4, 5, 11, 12, 13, 14, 15):
        p = FALL[d].get(k); FR['DE', d, k] = draw(D['DE'][d][k], p and p[:2], p and p[2], ground=k > 10, eye=k < 11, turn=p[3] if p and len(p) > 3 else 0., sting=STING.get((d, k)) if DRAKE else None)
    for i, n in ((6, 16), (7, 36)): o, m, s = FR['DE', d, 5]; m = np.roll(m, n, 0); FR['DE', d, i] = (np.roll(o, n, 0), m, s & ~m)      # it drops
FD = lambda d: 0 if d < 2 else 2
DOWN = [0, 1, 2, 3, 4, 5, 6, 7, 11, 12, 13, 14, 15]
r = lambda s, n: [k for k in s for _ in range(n)]
BREATH = [0, 1, 2, 3, 4, 3, 2, 3, 4, 3, 2, 1, 0]                                 # its bite's rearing, the mouth open
SEQ = {'sd': ('SD', range(9)), 'sc': ('SD', range(9)), 'wk': ('WK', range(9)), 'gh': ('GH', range(7)), 'a1': ('A1', None), 'a2': ('A2', None), 'a3': ('A3', None), 'a4': ('A3', None),
       'sp': ('A1', BREATH), 'ca': ('A1', BREATH), 'de': ('DE', DOWN), 'tw': ('DE', [15, 15]), 'sl': ('DE', [15]), 'gu': ('DE', DOWN[::-1])}
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s, (a, ks) in SEQ.items():
        c = lambda d, mir: [((a, FD(d) if a == 'DE' else d, k), mir) for k in (range(len(D[a][d])) if ks is None else ks)]
        write(f'{OUT}/{PRE}{s}.bam', [c(d, False) for d in range(5)]); write(f'{OUT}/{PRE}{s}e.bam', [[]] * 5 + [c(d, True) for d in (3, 2, 1)])
    print('frames', len(FR))
