"""The Swamp Beast's animation NYSB (2026-12-27): Icewind Dale II's chimera (the
mod's MCHI) in the black dragon spirits' colours: black scales, olive mane and
wings, the dragon's head and tail green black; the goat made a crocodile: its
hide scaled green, its horns removed, a crocodile's head drawn over its own
(croc(), follow(): its bright muzzle is found on every frame); the dragon's
head given the spirits' ivory horns (horns(), brow(): followed by correlation). What a pixel
is (wing, body, goat, dragon) is read from its surroundings, not from its own
colour: the shades of the wings and of the body overlap.
Usage: build.py <folder of mchi*.bam> <out folder>"""
import glob, os, struct, sys, zlib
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
    o = olive * (1 - body) + black * body; o = o * (1 - dr) + drag * dr; o = o * (1 - goat) + ash * goat
    return (np.clip(o, 0, 1) * 255).round().astype(np.uint8)


PAD = 26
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


def horns(a, rgb, x, y, at, d, raw):
    if at is None: return a, rgb, x, y
    a0, x0_, y0_, pal = raw; c0 = pal[a0] * (a0 > 1)[..., None]; hh = cv2.cvtColor(c0.astype(np.float32), cv2.COLOR_RGB2HSV)
    own = cv2.morphologyEx(((hh[..., 0] > 38) & (hh[..., 0] < 78) & (hh[..., 1] > .22) & (a0 > 1)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))      # the dragon itself
    a = np.pad(a, PAD); rgb = np.pad(rgb, ((PAD, PAD), (PAD, PAD), (0, 0))); x += PAD; y += PAD; h, w = a.shape
    keep = P3.PXF; P3.PXF = keep * .80; L = P3.Layers(w, h); PT.horns(L, d * 2, at + np.array([x, y - 1.5])); P3.PXF = keep
    far = P3.Layers(w, h); far.items = [i for i in L.items if i[0] < 60]; near = P3.Layers(w, h); near.items = [i for i in L.items if i[0] >= 60]; mask = np.where(a > 1, 2, a).astype(np.uint8); rgb = rgb.copy()
    for lay, free in ((far, True), (near, False)):
        if not lay.items: continue
        i = lay.render('front'); m = i[..., 3] > .5
        if free and d in (0, 6, 7):                                                        # its head comes before the lion's: only the head hides it
            D = np.zeros(mask.shape, bool); ys, xs = np.nonzero(own); yy, xx = ys + y - y0_, xs + x - x0_; ok = (yy >= 0) & (yy < h) & (xx >= 0) & (xx < w); D[yy[ok], xx[ok]] = True; m &= ~D
        elif free: m &= mask != 2                                                            # the far one behind the head
        rgb[m] = (np.clip(i[..., :3][m], 0, 1) * 255).astype(np.uint8); mask[m] = 2
    ys, xs = np.nonzero(mask); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return mask[y0:y1, x0:x1], rgb[y0:y1, x0:x1], x - x0, y - y0


def crocodile(a, rgb, pal, x, y, hd, d, open_):
    a = np.pad(a, PAD); rgb = np.pad(rgb, ((PAD, PAD), (PAD, PAD), (0, 0))); x += PAD; y += PAD
    if hd is None: return a, rgb, x, y
    at, e, size = hd; at = at + np.array([x, y]) + .5; mask = np.where(a > 1, 2, a).astype(np.uint8)
    # the horns and ears: the thin greys round the head's back
    c = pal[np.where(a > 1, a, 0)] * (a > 1)[..., None]; sat = (c.max(-1) - c.min(-1)) / np.maximum(c.max(-1), 1e-3); yy, xx = np.mgrid[:a.shape[0], :a.shape[1]]
    b = at - e * (9 if d in (0, 1, 2, 6, 7) else 4) + np.array([0, -3]); near = np.hypot(xx - b[0], yy - b[1]) < 17
    grey = (a > 1) & (sat < .38) & near; body = cv2.morphologyEx((a > 1).astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))) > 0
    gone = grey & ~body; mask[gone] = 0
    bright = grey & ~gone & (c @ np.array([.3, .59, .11], np.float32) > .30)
    if bright.any(): rgb = cv2.inpaint(rgb, cv2.dilate(bright.astype(np.uint8), np.ones((3, 3), np.uint8)), 3, cv2.INPAINT_TELEA)
    croc(rgb, mask, at, e, d, open_)
    nn, lab, st, _ = cv2.connectedComponentsWithStats((mask > 1).astype(np.uint8), connectivity=8)       # crumbs of horn
    for j in range(1, nn):
        if st[j, 4] < 14: mask[(lab == j) & (np.hypot(xx - at[0], yy - at[1]) < 34)] = 0
    ys, xs = np.nonzero(mask); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return mask[y0:y1, x0:x1], rgb[y0:y1, x0:x1], x - x0, y - y0


def write(path, fr, cy, lut):
    px = np.concatenate([o[a > 1] for a, o, _, _ in fr]); q = Image.fromarray(px[None]).quantize(254, method=Image.Quantize.MEDIANCUT); p = (q.getpalette() + [0] * 762)[:762]
    pal = struct.pack('<4B4B', 0, 255, 0, 0, 0, 0, 0, 0) + b''.join(struct.pack('<4B', p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 0) for i in range(254))
    fo = 0x18; po = fo + 12 * len(fr) + 4 * len(cy); lo = po + 1024; o0 = lo + 2 * len(lut); head = bytearray(); blob = bytearray()
    for a, o, x, y in fr:
        qa = np.array(Image.fromarray(o).quantize(palette=q, dither=Image.Dither.NONE), np.uint8) + 2
        head += struct.pack('<HHhhI', a.shape[1], a.shape[0], x, y, (o0 + len(blob)) | 0x80000000); blob += np.where(a > 1, qa, a).astype(np.uint8).tobytes()
    head += b''.join(struct.pack('<HH', *c) for c in cy)
    d = b'BAM V1  ' + struct.pack('<HBBIII', len(fr), len(cy), 0, fo, po, lo) + head + pal + b''.join(struct.pack('<H', i) for i in lut) + blob
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9))


os.makedirs(OUT, exist_ok=True); LAST = {}; LASTB = {}
ORDER = ['sd', 'sc', 'wk', 'a1', 'a2', 'a3', 'a4', 'ca', 'sp', 'gh', 'de', 'tw', 'sl', 'gu']
for act in ORDER:
    for east in ('', 'e'):
        f = f'{SRC}/mchi{act}{east}.bam'
        if not os.path.exists(f): continue
        fr, pal, cy, lut = read(f); done = {}
        for d, (n, s0) in enumerate(cy):
            if not n: continue
            ids = lut[s0:s0 + n]; start = LAST.get(d, HEAD[d]) if act in ('tw', 'sl', 'gu') else HEAD[d]
            hs = follow(fr, pal, ids, d, start); ok = [h for h in hs if h]
            if act == 'de' and ok: LAST[d] = tuple(ok[-1][0])
            leap = act in ('a4', 'ca')
            bs = brow(fr, pal, ids, BROW4[d] if leap else LASTB.get(d, BROW[d]) if act in ('tw', 'sl') else BROW[d], leap or act == 'gu')
            if act == 'de' and any(b is not None for b in bs): LASTB[d] = tuple([b for b in bs if b is not None][-1])
            for k, (i, h) in enumerate(zip(ids, hs)):
                if i in done: continue
                a, x, y = fr[i]; o = np.sin(np.pi * k / max(1, n - 1)) if act in ('a1', 'a2', 'a3', 'a4', 'ca') else 0.
                done[i] = horns(*crocodile(a, recolour(a, pal), pal, x, y, h, d, o), bs[k], d, (a, x, y, pal))
        for i, (a, x, y) in enumerate(fr): done.setdefault(i, (a, recolour(a, pal), x, y))
        write(f'{OUT}/nysb{act}{east}.bam', [done[i] for i in range(len(fr))], cy, lut)
        print(act + east, [sum(h is None for h in follow(fr, pal, lut[s0:s0 + n], d, HEAD[d])) for d, (n, s0) in enumerate(cy) if n], flush=True)
