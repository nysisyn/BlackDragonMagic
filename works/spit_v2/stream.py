"""Meta-Breath: Spit, second look (2026-12-24): the projectile NY#BSPTM, not a
round glob any more but a jet of acid as the spray at the mouth: an elongated,
ragged head, a stream behind it that frays into threads and drops, drops
falling from it. 9 orientations, 8 looping frames; shading of spit.py."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
import numpy as np
from spit import _noise, _field, shade, _over, _finish, SS, GW, GH, GX, GY, GZ, NG


def stream(d, seed=7):
    rnd = np.random.default_rng(seed + d)
    a = math.radians(d * 22.5)
    ux, uy = -math.sin(a) * 16, math.cos(a) * 12            # travel, on screen
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    px_, py_ = -uy, ux                                       # across
    shape = (GH * SS, GW * SS)
    noise = _noise(shape, rnd, 30 * SS)
    cx, cy = GX + ux * 18, GY - GZ + uy * 18                 # the head a little ahead of the ground point
    L = 96                                                   # stream length (px)
    body = [dict(dd=max(0.0, 2.4 * i + rnd.uniform(-0.6, 0.6)), off=rnd.normal(0, 1), w=rnd.uniform(0, 6.3),
                 gap=rnd.random()) for i in range(int(L / 2.4))]
    drops = [dict(ph=k / 6 + rnd.uniform(-0.05, 0.05), off=rnd.normal(0, 2.5), w=rnd.uniform(0.35, 0.7),
                  pos=rnd.random()) for k in range(6)]
    out = []
    for t in range(NG):
        ph = 2 * math.pi * t / NG
        pts, thin = [], []
        for b in body:
            dd = b['dd']; k = dd / L                         # 0 at the head, 1 at the tail
            if k > 0.3 and b['gap'] < 0.05 + 0.40 * (k - 0.3):      # torn further back
                continue
            wob = 0.9 * math.sin(ph + b['w']) + 0.5 * math.sin(2 * ph + 1.7 * b['w'])
            lat = (b['off'] * (0.3 + 4.0 * k ** 1.5) + wob * (0.2 + 1.4 * k))
            x, y = cx - ux * dd + px_ * lat, cy - uy * dd + py_ * lat + 4 * k * k
            if dd < 20:                                      # the head: thick, ragged, a little pointed
                w = (0.35 + 0.65 * min(1, dd / 6)) * (0.75 + 0.15 * math.sin(ph * 2 + b['w'])) * (1 - 0.3 * dd / 20) * 1.5
                pts.append((x, y, w))
            else:
                thin.append((x, y, (1.6 - 1.1 * k) * (0.85 + 0.25 * math.sin(ph + b['w']))))
        for dp in drops:                                     # drops leaving the stream and falling
            f = (t / NG + dp['ph']) % 1.0
            dd = 18 + 55 * dp['pos'] + f * 8
            fall = 2 + 24 * f * f
            if f < 0.85:
                thin.append((cx - ux * dd + px_ * dp['off'], cy - uy * dd + fall, dp['w'] * 1.6 * (1 - f * 0.5)))
        F = _field(pts, shape, 3.6) + _field(thin, shape, 2.3)
        cov, col = shade(F, 0.3, 3.0 * SS, 1.0, 0.35, noise)
        cb = np.zeros(shape + (4,), np.float32)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / SS   # its shadow on the ground
        sx, sy = GX + ux * 8, GY + uy * 8
        sh = np.exp(-((((xx - sx) * ux + (yy - sy) * uy) / 22) ** 2 + (((xx - sx) * px_ + (yy - sy) * py_) / 4) ** 2)) * 0.30
        cb = _over(cb, np.zeros(shape + (3,), np.float32), sh)
        cb = _over(cb, col, cov)
        out.append(_finish(cb, GW, GH))
    return out


if __name__ == '__main__':
    import struct, zlib
    sys.path.insert(0, os.path.join(HERE, '..', 'restructure')); sys.path.insert(0, os.path.join(HERE, '..', 'recolor_yellow'))
    from PIL import Image
    from rgba_bam import write_rgba_bam
    from recolor import recolor
    out = sys.argv[1]
    write_rgba_bam(out, GW, GH, GX, GY, [[Image.fromarray(f, 'RGBA') for f in stream(d)] for d in range(9)])
    dd = open(out, 'rb').read(); open(out, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(dd)) + zlib.compress(dd, 9))
    recolor(out)                                             # the line breath's yellow, as the other Spit BAMs
    print('ok', os.path.getsize(out))
