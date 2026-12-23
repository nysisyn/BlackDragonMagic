"""Read a BAM V1 (or BAMC): frames as palette indices, palette, cycles."""
import struct, zlib
import numpy as np


def read(path):
    d = open(path, 'rb').read()
    if d[:4] == b'BAMC': d = zlib.decompress(d[12:])
    n, nc, tr, fo, po, lo = struct.unpack_from('<HBBIII', d, 8)
    pal = np.array([[d[po + i * 4 + 2], d[po + i * 4 + 1], d[po + i * 4], d[po + i * 4 + 3]] for i in range(256)], np.uint8)
    frames = []
    for k in range(n):
        W, H, gx, gy, off = struct.unpack_from('<HHhhI', d, fo + k * 12)
        rle = not (off & 0x80000000); off &= 0x7fffffff; px = []; i = off
        while len(px) < W * H:
            v = d[i]; i += 1
            if rle and v == tr: px += [tr] * (d[i] + 1); i += 1
            else: px.append(v)
        frames.append((np.array(px[:W * H], np.uint8).reshape(H, W), gx, gy))
    cyc = []
    for c in range(nc):
        cnt, idx = struct.unpack_from('<HH', d, fo + n * 12 + c * 4)
        cyc.append([struct.unpack_from('<H', d, lo + (idx + j) * 2)[0] for j in range(cnt)])
    return frames, pal, cyc, tr


def bmp_palette(path):
    d = open(path, 'rb').read()
    off = struct.unpack_from('<I', d, 10)[0]; hs = struct.unpack_from('<I', d, 14)[0]
    p = d[14 + hs:14 + hs + 1024]
    return np.array([[p[i * 4 + 2], p[i * 4 + 1], p[i * 4]] for i in range(256)], np.uint8), d
