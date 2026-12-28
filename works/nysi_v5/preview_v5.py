"""Previews of the built BAMs. preview_v5.py <folder of the BAMs> <out> [resref]
-> <out>/<resref>-directions.gif (4 angles: rest, walk, guard), -combat.gif (all
the blows, the casting, the fall), -planche.png (9 directions, a line an action),
-portrait.png (the model, large). ZOOM: 5 by default."""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'animate_breath')]
import bamread
A1 = ['WK', 'SC', 'SD', 'GH', 'DE', 'TW', 'SL', 'GU']; A2 = ['A1', 'A2', 'A3', 'A4', 'A5', 'SP', 'CA']; Z = int(os.environ.get('ZOOM', 5))


class Sprite:
    def __init__(s, folder, resref): s.b = [bamread.read(os.path.join(folder, f'{resref}g{i}.bam'.lower())) for i in (1, 2)]

    def _c(s, a, d): g = a in A2; return s.b[g], (A2 if g else A1).index(a) * 9 + d

    def count(s, a): b, c = s._c(a, 0); return len(b[2][c])

    def cell(s, a, d, k, box=(86, 86, 124, 66), bg=(107, 104, 86)):
        l, r, u, dn = box; (fr, pal, cyc, _), c = s._c(a, d); ix, x, y = fr[cyc[c][k % len(cyc[c])]]; im = np.tile(np.array(bg, np.uint8), (500, 500, 1)); q = im[300 - y:300 - y + ix.shape[0], 250 - x:250 - x + ix.shape[1]]
        q[ix == 1] = (q[ix == 1] * .6).astype(np.uint8); q[ix > 1] = pal[ix[ix > 1]][:, :3]; return im[300 - u:300 + dn, 250 - l:250 + r]


def big(i, z=Z): return np.repeat(np.repeat(i, z, 0), z, 1)


def gif(path, rows, seq, box):
    """rows: [[(sprite, direction), ...], ...]; seq: [(action, times), ...]"""
    L = []
    for a, t in seq:
        for k in range(rows[0][0][0].count(a) * t): L.append(big(np.vstack([np.hstack([s.cell(a, d, k, box) for s, d in r]) for r in rows])))
    p = Image.fromarray(np.vstack(L[::max(1, len(L) // 6)])).quantize(255, dither=0); Q = [Image.fromarray(i).quantize(palette=p, dither=0) for i in L]; Q[0].save(path, save_all=True, append_images=Q[1:], duration=85, loop=0); print(path, L[0].shape, len(L))


def portrait(path):
    import model as M, motion
    M.DETAIL = True; P = dict(motion.pose('SD', 0, 1), tail_out=1, o=.36); o = []
    for d in (1, 3):
        F, _ = M.figure(dict(P, swing=.35 if d == 1 else 0), d); im = M.render(F, 760, 1000, 360, 850, 112, 3); a = im[..., 3:]; g = np.linspace(.30, .12, 1000)[:, None, None] * np.array([.95, 1., .86]); o.append(np.clip(g * (1 - a) + np.clip(im[..., :3], 0, 1) ** .9 * a, 0, 1))
    Image.fromarray((np.hstack(o) * 255).astype(np.uint8)).save(path)


if __name__ == '__main__':
    src, out = sys.argv[1:3]; r = (sys.argv[3] if len(sys.argv) > 3 else 'NYSN').lower(); s = Sprite(src, r); o = os.path.join(out, r)
    gif(o + '-directions.gif', [[(s, 0), (s, 2)], [(s, 4), (s, 8)]], [('SD', 2), ('WK', 4), ('SC', 2)], (60, 60, 82, 44))
    gif(o + '-combat.gif', [[(s, 1), (s, 3)]], [(a, 1) for a in ('SC', 'A1', 'SC', 'A5', 'SC', 'A2', 'SC', 'A3', 'SC', 'A4', 'SP', 'CA', 'GH', 'DE', 'TW', 'GU')], (86, 86, 126, 66))
    Image.fromarray(big(np.vstack([np.hstack([s.cell(a, d, k) for d in range(9)]) for a, k in (('SD', 0), ('WK', 1), ('SC', 3), ('A1', 6), ('A2', 6), ('A3', 7), ('A4', 9), ('SP', 20), ('CA', 8), ('TW', 0))]), 2)).save(o + '-planche.png'); portrait(o + '-portrait.png')
