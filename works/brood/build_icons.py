"""Manifest Dragon Heritage's icons: the feline's head from its own animation; for
Remastered Spell Icons (one flat colour) drawn here. Run from the mod root."""
import os, struct, zlib
import math, shutil, subprocess, sys
import numpy as np, cairocffi as cairo
from PIL import Image
COL = (54, 141, 21); K = 16
SIZES = {'B_90': 90, 'C_80': 80, 'A_52': 52, 'A_42': 42, 'B_38': 38}
R = 'works/icons/rsi/'


def canvas(k=.86):
    s = cairo.ImageSurface(cairo.FORMAT_A8, 90 * K, 90 * K); c = cairo.Context(s); c.scale(K, K); c.translate(45, 45); c.scale(k, k); c.translate(-45, -45)      # about 64 px wide, as the others
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); return s, c


def spline(c, pts, close=True):
    """pts: (x, y) smooth or (x, y, 1) sharp corners; quadratic-ish Catmull-Rom"""
    n = len(pts); P = [(p[0], p[1]) for p in pts]; sharp = [len(p) > 2 for p in pts]
    def tan(i):
        if sharp[i]: return None
        a, b = P[(i - 1) % n], P[(i + 1) % n]; return ((b[0] - a[0]) / 6, (b[1] - a[1]) / 6)
    c.move_to(*P[0])
    for i in range(n if close else n - 1):
        j = (i + 1) % n; a, b = P[i], P[j]; ta, tb = tan(i), tan(j)
        ta = ta or ((b[0] - a[0]) / 3, (b[1] - a[1]) / 3); tb = tb or ((b[0] - a[0]) / 3, (b[1] - a[1]) / 3)
        c.curve_to(a[0] + ta[0], a[1] + ta[1], b[0] - tb[0], b[1] - tb[1], *b)
    if close: c.close_path()


def shape(c, pts, gap=1.3):
    """a filled shape, with a gap cut round it in what lies behind"""
    spline(c, pts)
    if gap: c.set_operator(cairo.OPERATOR_CLEAR); c.set_line_width(2 * gap); c.stroke_preserve()
    c.set_operator(cairo.OPERATOR_OVER); c.set_source_rgba(0, 0, 0, 1); c.fill()


def cut(c, pts, w=0.):
    c.set_operator(cairo.OPERATOR_CLEAR)
    if w: spline(c, pts, False); c.set_line_width(w); c.stroke()
    else: spline(c, pts); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)


def both(c, f):
    for m in (1, -1):
        c.save(); c.translate(45, 0); c.scale(m, 1); f(); c.restore()


def sym(c, half, gap=1.3):
    """a symmetrical shape from its right half (from the axis to the axis)"""
    full = [((45 + p[0],) + tuple(p[1:])) for p in half] + [((45 - p[0],) + tuple(p[1:])) for p in half[::-1] if p[0] > 0]
    shape(c, full, gap)




def frame(path, cycle, k=0):
    d = open(path, 'rb').read(); d = zlib.decompress(d[12:]) if d[:4] == b'BAMC' else d
    nf, nc, tr = struct.unpack_from('<HBB', d, 8); fo, po, lo = struct.unpack_from('<III', d, 12); pal = np.frombuffer(d, np.uint8, 1024, po).reshape(256, 4)[:, [2, 1, 0]]
    i = struct.unpack_from('<H', d, lo + 2 * (struct.unpack_from('<HH', d, fo + nf * 12 + cycle * 4)[1] + k))[0]; w, h, _, _, o = struct.unpack_from('<HHhhI', d, fo + i * 12); raw = o >> 31; o &= 0x7fffffff; a = bytearray()
    while len(a) < w * h:
        if not raw and d[o] == tr: a += bytes([tr]) * (d[o + 1] + 1); o += 2
        else: a.append(d[o]); o += 1
    a = np.frombuffer(bytes(a[:w * h]), np.uint8).reshape(h, w); return np.dstack([pal[a], np.where(a > 1, 255, 0)]).astype(np.uint8)


def kamadrake():
    s, c = canvas(.96)
    def serpents():
        for x0, x1, y1, x2, y2 in ((6, 20, 16, 12, 6), (9, 33, 26, 34, 13), (10, 36, 44, 41, 33)):                    # three necks a side, each with its horned skull
            spline(c, [(x0, 58), (x1 * .8, y1 + 14), (x1, y1 + 3), (x2, y2)], False); c.set_operator(cairo.OPERATOR_CLEAR); c.set_line_width(8.2); c.stroke_preserve(); c.set_operator(cairo.OPERATOR_OVER); c.set_line_width(5.4); c.stroke()
            t = math.atan2(y2 + 7 - y2, 1.2); c.save(); c.translate(x2, y2); c.rotate(.55 if x2 > 20 else .2)
            shape(c, [(-4.2, -3.6), (0, -5), (4.2, -3.6), (3.4, 1.6), (1.9, 7.6, 1), (-1.9, 7.6, 1), (-3.4, 1.6)], 1.2)
            for m in (-1, 1): spline(c, [(m * 3, -3.4), (m * 6.6, -6), (m * 7.6, -.5)], False); c.set_line_width(1.9); c.stroke(); cut(c, [(m * .9, -.9), (m * 3., -1.9), (m * 2.4, .6)])
            c.restore()
    both(c, serpents)
    sym(c, [(0, 40), (7, 39), (12, 41), (16, 32, 1), (20, 46), (20, 58), (15, 68), (8, 73), (6, 80), (0, 82)], 2.0)                      # the leopard
    both(c, lambda: shape(c, [(10, 43), (17, 35), (27, 38), (30, 50), (25, 62, 1), (25, 50), (20, 45), (13, 48)], 1.5))                       # horns forward
    both(c, lambda: cut(c, [(4, 57), (14, 51.5, 1), (12.5, 58.5), (7, 60.5)])); cut(c, [(41, 72), (45, 70.8), (49, 72), (45, 76.5, 1)]); both(c, lambda: cut(c, [(1.5, 78), (6.5, 76)], 1.3))
    return s


def lynx():
    s, c = canvas(1.)
    def spines():
        for x, y, h in ((5, 33, 21), (13, 34, 17)): shape(c, [(x - 2.4, y + 6), (x - 1.2, y - h * .6), (x + 3.4, y - h, 1), (x + 1.8, y - h * .5), (x + 2.6, y + 6)], 1.0)      # the crest behind
    both(c, spines)
    both(c, lambda: shape(c, [(5, 44), (10, 26), (13.5, 16, 1), (18, 30), (19, 46)], 1.4))                                              # tufted ears
    sym(c, [(0, 38), (9, 39), (17, 43), (20, 52), (17, 61), (10, 67), (8, 76), (4, 81), (0, 82)], 1.8)
    both(c, lambda: shape(c, [(13, 42), (22, 33), (34, 36), (40, 50), (36, 66), (26, 77, 1), (30, 64), (30, 52), (25, 46), (17, 49)], 1.6))                 # horns from the temples, down and forward
    both(c, lambda: [cut(c, [(28 + 1.6 * i, 37 + 9 * i), (38 + .4 * i, 41 + 8 * i)], 1.1) for i in (0, 1)])
    both(c, lambda: cut(c, [(4, 58), (14, 53, 1), (12.5, 59), (7, 61)])); cut(c, [(41, 72), (45, 70.8), (49, 72), (45, 76.5, 1)])
    return s


for n, (b, cyc, k, (l, t, r, bo), g), draw in (('ny#dh1', ('nylxg1', 18, 2, (0, .50, 1, 1), 2.0), lynx), ('ny#dh2', ('nykmg1', 18, 2, (0, .30, 1, .92), 1.75), kamadrake),):
    f = frame(f'bam/{b}.bam', cyc, k); h, w = f.shape[:2]; f = f[int(t * h):int(bo * h), int(l * w):int(r * w)].copy(); f[..., :3] = np.clip((f[..., :3] / 255.) ** .85 * g * 255, 0, 255)
    im = Image.fromarray(f, 'RGBA'); im = im.crop(im.getchannel('A').getbbox()); q = 80 / max(im.size); im.resize((round(im.width * q), round(im.height * q)), Image.NEAREST).save(f'{R}{n}_C_80.png'); subprocess.run([sys.executable, 'works/restructure/art_icons.py', n, '.'], check=True)
    s = draw(); s.flush(); a = np.frombuffer(s.get_data(), np.uint8).reshape(90 * K, s.get_stride())[:, :90 * K]
    for key, z in SIZES.items(): al = np.array(Image.fromarray(a).resize((z, z), Image.LANCZOS)); Image.fromarray(np.dstack([np.full((z, z), v, np.uint8) for v in COL] + [al]), 'RGBA').save(f'{R}{n}_{key}.png')
    subprocess.run([sys.executable, 'works/restructure/rsi_icons.py', n, '.'], check=True)
