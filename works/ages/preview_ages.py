"""Preview: young, adult, ancestor side by side, with Nysi for scale (enlarged x2)."""
import struct, sys, zlib
import numpy as np
from PIL import Image
def frame(f, c, k=0):
    b = open(f, 'rb').read(); b = zlib.decompress(b[12:]) if b[:4] == b'BAMC' else b
    n, nc, ti, fo, po, lo = struct.unpack_from('<HBBIII', b, 8); cnt, st = struct.unpack_from('<HH', b, fo + 12 * n + 4 * c); i = struct.unpack_from('<H', b, lo + 2 * (st + k % max(cnt, 1)))[0]
    w, h, cx, cy, o = struct.unpack_from('<HHhhI', b, fo + 12 * i); a = np.zeros(w * h, np.uint8); j = o & 0x7fffffff; q = 0
    if o >> 31: a[:] = np.frombuffer(b, np.uint8, w * h, j)
    else:
        while q < w * h:
            if b[j] == ti: q += b[j + 1] + 1; j += 2
            else: a[q] = b[j]; q += 1; j += 1
    p = np.frombuffer(b, np.uint8, 1024, po).reshape(256, 4); x = np.zeros((h, w, 4), np.uint8); a = a.reshape(h, w); x[..., :3] = p[a][..., 2::-1]; x[..., 3] = (a > 1) * 255
    return Image.fromarray(x), cx, cy


def sheet(rows, out, z=2):
    L = []
    for r, c in rows:
        A = [frame('bam/nysng1.bam', 20)] + [frame(f'bam/{t}{r}.bam', c) for t in ('n1', 'n2', 'ny')]
        up = max(a[2] for a in A); dn = max(a[0].height - a[2] for a in A); W = sum(a[0].width for a in A) + 30 * 5
        im = Image.new('RGBA', (W, up + dn + 16), (96, 104, 84, 255)); x = 30
        for p, cx, cy in A: im.alpha_composite(p, (x, 8 + up - cy)); x += p.width + 30
        L.append(im)
    W = max(i.width for i in L); im = Image.new('RGBA', (W, sum(i.height for i in L)), (96, 104, 84, 255)); y = 0
    for i in L: im.alpha_composite(i, (0, y)); y += i.height
    im.resize((im.width * z, im.height * z), Image.NEAREST).convert('RGB').save(out)


if __name__ == '__main__':
    R = [('sxg1', 11), ('dgg1', 11), ('aqg1', 9), ('dmsd', 1), ('ftsd', 1), ('hysd', 1), ('phg1', 11), ('bosd', 1)]
    sheet(R[:4], '/tmp/ages1.png'); sheet(R[4:], '/tmp/ages2.png')
