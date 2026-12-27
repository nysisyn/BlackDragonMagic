"""Reads the game's wyvern (MWYV, its large version in four quarters) and puts
its quarters together: load(folder) -> {action: [5 facings][frames] of
(indices, H x W; palette quarter q's)}, each on a CELL canvas round the anchor."""
import os, struct, zlib
import numpy as np
CELL, AX, AY = 330, 165, 165
ACT = {'WK': ('mwyvg1', 0), 'SC': ('mwyvg2', 0), 'SD': ('mwyvg2', 16), 'GH': ('mwyvg2', 32), 'DE': ('mwyvg2', 48), 'TW': ('mwyvg2', 64),
       'A1': ('mwyvg3', 0), 'A2': ('mwyvg3', 16), 'A3': ('mwyvg3', 32)}


def bam(p):
    x = open(p, 'rb').read(); x = zlib.decompress(x[12:]) if x[:4] == b'BAMC' else x
    nf, nc, tr = struct.unpack_from('<HBB', x, 8); fo, po, lo = struct.unpack_from('<III', x, 12)
    pal = np.frombuffer(x, np.uint8, 1024, po).reshape(256, 4)[:, [2, 1, 0]].copy(); F = []
    for i in range(nf):
        w, h, cx, cy, o = struct.unpack_from('<HHhhI', x, fo + i * 12); raw = o >> 31; o &= 0x7fffffff; a = bytearray()
        while len(a) < w * h:
            if not raw and x[o] == tr: a += bytes([tr]) * (x[o + 1] + 1); o += 2
            else: a.append(x[o]); o += 1
        F.append((np.frombuffer(bytes(a[:w * h]), np.uint8).reshape(h, w), cx, cy))
    C = [struct.unpack_from('<HH', x, fo + nf * 12 + c * 4) for c in range(nc)]
    return F, [[struct.unpack_from('<H', x, lo + 2 * (s + k))[0] for k in range(n)] for n, s in C], pal, tr


def load(src):
    """{action: [facing S SW W NW N][frame] = (rgb uint8, opaque, shadow)}"""
    B = {}; out = {}
    for a, (f, base) in ACT.items():
        out[a] = []
        for c in (0, 2, 4, 6, 8):
            fr = []
            Q = [B.setdefault((f, q), bam(os.path.join(src, f'{f}{q}.bam'))) if (f, q) not in B else B[f, q] for q in (1, 2, 3, 4)]
            for k in range(len(Q[0][1][base + c])):
                rgb = np.zeros((CELL, CELL, 3), np.uint8); m = np.zeros((CELL, CELL), bool); s = m.copy()
                for F, C, pal, tr in Q:
                    i = C[base + c][k]
                    if i >= len(F): continue
                    x, cx, cy = F[i]; h, w = x.shape
                    if w < 2: continue
                    y0, x0 = AY - cy, AX - cx; v = x > 1
                    rgb[y0:y0 + h, x0:x0 + w][v] = pal[x[v]]; m[y0:y0 + h, x0:x0 + w] |= v; s[y0:y0 + h, x0:x0 + w] |= x == 1
                fr.append((rgb, m, s & ~m))
            out[a].append(fr)
    return out
