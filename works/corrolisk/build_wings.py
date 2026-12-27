"""Corrolisk's wings (2026-12-27): the black dragon spirits' bat wings (the
manti-drake's, works/semptriolix/parts.py), larger, on the mod's hydra NYHY
(works/hydra_mm7_source, whose BAMs in <in> have no wings). The shoulders and
the rump are followed from pose to pose; the wings beat as it walks, open as it
bites, fall as it dies.
Usage: build_wings.py <folder of the wingless nyhy*.bam> <out folder> [preview.gif]"""
import math, os, struct, sys, zlib
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'semptriolix'))
import parts as PT
from parts import P3, over
SRC, OUT = sys.argv[1], sys.argv[2]
CW, CH, FX, FY = 480, 420, 240, 330; SCALE = 3.2
_bone = PT.bone
PT.bone = lambda L, z, a, b, w0, w1, col, hi, n=6: _bone(L, z, a, b, w0 * 1.6, w1 * 1.6, col, hi, n)      # as large as the wings
# shoulders and rump from the ground point, standing: S SW W NW N
PTS = {0: ((0, -60), (0, -46)), 1: ((-6, -58), (34, -40)), 2: ((-18, -56), (38, -44)), 3: ((-12, -57), (28, -42)), 4: ((0, -54), (0, -30))}


class Bam:
    def __init__(s, p):
        d = open(p, 'rb').read(); s.d = d = zlib.decompress(d[12:]) if d[:4] == b'BAMC' else d
        nf, nc, s.tr = struct.unpack_from('<HBB', d, 8); s.fo, po, s.lo = struct.unpack_from('<III', d, 12)
        s.pal = np.frombuffer(d, np.uint8, 1024, po).reshape(256, 4)[:, [2, 1, 0]] / 255.
        s.cyc = [struct.unpack_from('<HH', d, s.fo + nf * 12 + c * 4) for c in range(nc)]
    def ids(s, c): n, a = s.cyc[c]; return list(struct.unpack_from(f'<{n}H', s.d, s.lo + 2 * a))
    def canvas(s, i):
        w, h, x, y, o = struct.unpack_from('<HHhhI', s.d, s.fo + i * 12); raw = o >> 31; o &= 0x7fffffff; a = bytearray()
        while len(a) < w * h:
            if not raw and s.d[o] == s.tr: a += bytes([s.tr]) * (s.d[o + 1] + 1); o += 2
            else: a.append(s.d[o]); o += 1
        a = np.frombuffer(bytes(a[:w * h]), np.uint8).reshape(h, w)
        C = np.zeros((CH, CW, 4), np.float32); S = np.zeros((CH, CW), bool)
        C[FY - y:FY - y + h, FX - x:FX - x + w] = np.dstack([s.pal[a] * (a > 1)[..., None], a > 1]); S[FY - y:FY - y + h, FX - x:FX - x + w] = a == 1
        return C, S


BAMS = {a: Bam(f'{SRC}/nyhy{a}.bam') for a in ('sd', 'sc', 'wk', 'a1', 'gh', 'de', 'tw', 'sl', 'gu')}
def pose(row, col):
    a, k = ('sd', 0) if col == 1 else ('a1', (col - 3) * 2) if col <= 11 else ('gh', col - 12) if col <= 17 else ('wk', col - 18)
    return BAMS[a].canvas(BAMS[a].ids(row)[k])


# --- the marks: followed by correlation from the standing pose ---
def follow():
    G = lambda r, c: (lambda C: (np.clip(C[..., :3].mean(-1) * 2.2, 0, 1) ** .6 * C[..., 3] * 255).astype(np.uint8))(pose(r, c)[0])
    def step(g0, g1, p, r=15, s=22):
        x, y = p; m = cv2.matchTemplate(g1[y - s - r:y + s + r + 1, x - s - r:x + s + r + 1], g0[y - r:y + r + 1, x - r:x + r + 1], cv2.TM_CCOEFF_NORMED)
        yy, xx = np.mgrid[-s:s + 1, -s:s + 1]; j = np.unravel_index((m - .0006 * (xx ** 2 + yy ** 2)).argmax(), m.shape); return x + int(j[1]) - s, y + int(j[0]) - s
    M = {}
    for r in (4, 1, 2, 3):
        M[r, 1] = [(FX + p[0], FY + p[1]) for p in PTS[r]]
        for ch in ([1, 3, 4, 5, 6, 7, 8, 9, 10, 11], [1, 17, 16, 15, 14, 13, 12], [1, 18, 19, 20, 21, 22, 23, 24, 25]):
            for a, b in zip(ch, ch[1:]): M[r, b] = [step(G(r, a), G(r, b), p) for p in M[r, a]]
        v = np.subtract(M[r, 1][0], M[r, 1][1])
        for c in [7, 8, 9, 10, 11] + ([12, 13] if r == 1 else []):           # the necks take the shoulder's mark with them: from the rump
            if r != 4: M[r, c][0] = tuple(np.add(M[r, c][1], v))
    for (r, c), m in list(M.items()):
        if r == 4: M[0, c] = [(FX, m[0][1] - 6), (FX, m[1][1] - 16)]
    return M
MARK = follow()
DEAD = [((-20, -57), (-16, -44)), ((-28, -75), (-18, -60)), ((14, -54), (12, -40)), ((10, -58), (8, -42)), ((10, -34), (8, -22))]


def winged(C, row, marks, o, fl, dead=0., open_=0.):
    w, r = [np.array(p, float) for p in marks]; d = row * 2
    near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; fls = {near: fl, -near: fl}
    if d == 6: fls[near] = fl - .55 - .25 * open_
    if d == 8: fls = {1: fl - .12, -1: fl - .12}
    L = P3.Layers(CW, CH); seg = PT.wings(L, d, w, r, o, fls, SCALE)
    if d == 0: L.items = [(z - 60, k, v) for z, k, v in L.items]; seg = []
    m = np.zeros((CH, CW), np.uint8)
    for p, q in seg: cv2.line(m, tuple(int(round(v)) for v in p), tuple(int(round(v)) for v in q), 255, 9)
    D = C.copy(); D[..., :3] *= 1 - .35 * cv2.GaussianBlur(m, (0, 0), 3).astype(np.float32)[..., None] / 255
    return over(over(L.render('back'), D), L.render('front'))


def make(act, row, i, k, n):
    """the k-th different picture (of n) of an action"""
    C, S = BAMS[act].canvas(i); u = k / n; s2 = math.sin(2 * math.pi * u); at = math.sin(math.pi * u)
    if act in ('de', 'tw', 'sl', 'gu'):
        j = {'de': k, 'gu': 4 - k}.get(act, 4); q = j / 4; q = q * q * (3 - 2 * q)
        img = winged(C, 0, [(FX + a, FY + b) for a, b in DEAD[j]], .92 - .42 * q, .28 - .56 * q)
    elif act == 'sd':
        b = [0, 24, 24][0] or 24; ph = 2 * math.pi * min(k, b) / b                  # 24 of breathing, then (S) its fidget
        dy = 0 if k >= 24 else round(-60 * .02 * math.sin(ph) * .8)
        img = winged(C, row, [(x, y + dy) for x, y in MARK[row, 1]], .92 + .02 * math.sin(ph), .27 + .06 * math.sin(ph))
    elif act == 'sc': img = winged(C, row, MARK[row, (1, 3, 4)[k]], .94, .32 + .04 * k)
    elif act == 'wk': img = winged(C, row, MARK[row, 18 + k], .92, .28 + .16 * s2)
    elif act == 'gh': img = winged(C, row, MARK[row, 12 + k if k < 6 else 1], .92 + .05 * (1 - u), .28 + .25 * (1 - u))
    else: img = winged(C, row, MARK[row, 3 + k if k < 9 else 1], .92 + .08 * at, .28 + .34 * at, open_=at)
    return img, S & (img[..., 3] < .5)


def frames(act):
    """{(row, source frame): (image, shadow)} and the cycles"""
    out, cyc = {}, []
    for row in range(5):
        ids = BAMS[act].ids(row); uniq = list(dict.fromkeys(ids))
        for k, i in enumerate(uniq): out[row, i] = make(act, row, i, k, len(uniq))
        cyc.append([(row, i) for i in ids])
    return out, cyc


def write(path, pics, cycles, mirror=False):
    keys = list(dict.fromkeys(f for c in cycles for f in c)); data = []; allpx = []
    for f in keys:
        img, S = pics[f]; a = img[..., 3] > .5; rgb = (img[..., :3] * 255).clip(0, 255).round().astype(np.uint8)
        if mirror: a, S, rgb = a[:, ::-1], S[:, ::-1], rgb[:, ::-1]
        ys, xs = np.nonzero(a | S); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        ax = FX if not mirror else CW - 1 - FX
        data.append((rgb[y0:y1, x0:x1], a[y0:y1, x0:x1], S[y0:y1, x0:x1], ax - x0, FY - y0)); allpx.append(rgb[a])
    px = np.concatenate(allpx); q = Image.fromarray(px[None]).quantize(254, method=Image.Quantize.MEDIANCUT); p = (q.getpalette() + [0] * 762)[:762]
    pal = struct.pack('<4B4B', 0, 255, 0, 0, 0, 0, 0, 0) + b''.join(struct.pack('<4B', p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 0) for i in range(254))
    nf, nc = len(keys), len(cycles); idx = {f: i for i, f in enumerate(keys)}; lut = [idx[f] for c in cycles for f in c]
    fo = 0x18; po = fo + 12 * nf + 4 * nc; lo = po + 1024; o = lo + 2 * len(lut); head = bytearray(); blob = bytearray()
    for rgb, a, S, cx, cy in data:
        qa = np.array(Image.fromarray(rgb).quantize(palette=q, dither=Image.Dither.NONE), np.uint8) + 2
        im = np.where(a, qa, np.where(S, 1, 0)).astype(np.uint8); h, w = im.shape
        head += struct.pack('<HHhhI', w, h, cx, cy, (o + len(blob)) | 0x80000000); blob += im.tobytes()
    s = 0
    for c in cycles: head += struct.pack('<HH', len(c), s if c else 0); s += len(c)
    d = b'BAM V1  ' + struct.pack('<HBBIII', nf, nc, 0, fo, po, lo) + head + pal + b''.join(struct.pack('<H', i) for i in lut) + blob
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9))


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); done = {}
    for a in BAMS:
        pics, cyc = done[a] = frames(a)
        for name in ((a,) if a != 'a1' else ('a1', 'a2', 'a3', 'a4', 'sp', 'ca')):
            write(f'{OUT}/nyhy{name}.bam', pics, cyc); write(f'{OUT}/nyhy{name}e.bam', pics, [[]] * 5 + [cyc[3], cyc[2], cyc[1]], True)
    import pickle; pickle.dump(done, open('/tmp/corr.pkl', 'wb'))
    print('ok', sum(len(p) for p, _ in done.values()))
