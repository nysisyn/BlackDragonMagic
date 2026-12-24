"""Meta-Breath: Ball, its sphere a third smaller (2026-12-24, the user's
wish: it looked much bigger in game than in the preview). ball_real/ball.py's
orb with every size times S (0.8: the sphere comes out about 2/3 as wide), at the same height. BAM NY#BBALO.
Usage: orb_small.py [out bam, default the mod's bam/ny#bbalo.bam]"""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'ball_real'))
from ball import *
from ball import _smoke, _noise, _field, _over, _finish


def orb(d, seed=21, S=0.8):
    rnd = np.random.default_rng(seed + d)
    a = math.radians(d * 22.5)
    ux, uy = -math.sin(a) * 16, math.cos(a) * 12
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    shape = (OH * SS, OW * SS)
    noise = _noise(shape, rnd, 26 * SS); noise3 = _noise(shape, rnd, 16 * SS)
    cx, cy = OX, OY - OZ
    drips = [dict(ph=k / 4 + rnd.uniform(-0.05, 0.05), ox=rnd.normal(0, 5 * S), w=rnd.uniform(0.5, 0.9)) for k in range(4)]
    wisps = [dict(ph=k / 12 + rnd.uniform(-0.03, 0.03), ox=rnd.normal(0, 8 * S)) for k in range(12)]
    out = []
    for t in range(NO):
        ph = 2 * math.pi * t / NO
        pts = []
        for k in range(10):                          # the sphere, wobbling
            ang = k / 10 * 2 * math.pi
            r = (10.5 + 2.0 * math.sin(ph * 2 + k * 1.7) + 1.2 * math.sin(ph + k * 0.9)) * S
            pts.append((cx + math.cos(ang) * r, cy + math.sin(ang) * r * 0.9, 1.3))
        pts.append((cx, cy, 4.0))
        for k in range(5):
            ang = k / 5 * 2 * math.pi - ph
            pts.append((cx + math.cos(ang) * 5 * S, cy + math.sin(ang) * 4.5 * S, 1.2))
        pts.append((cx - ux * 6 * S, cy - uy * 6 * S + 3 * S, 1.0))   # a little tail of liquid
        for dp in drips:                             # drops sliding off and falling
            f = (t / NO + dp['ph']) % 1.0
            if f < 0.25:
                pts.append((cx + dp['ox'] - ux * 4 * S * f, cy + 12 * S + 10 * S * f, dp['w'] * (0.6 + f)))
            else:
                g = (f - 0.25) / 0.75
                y = cy + 12 * S + (OZ - 12 * S) * g * g
                if y < OY - 2:
                    pts.append((cx + dp['ox'] - ux * (4 + 26 * g), y, dp['w']))
        smoke = []
        for wp in wisps:                             # fumes rising, trailing behind
            f = (t / NO + wp['ph']) % 1.0
            smoke.append((cx + wp['ox'] - ux * 36 * S * f, cy - 10 * S - 40 * S * f - uy * 36 * S * f, 1.2 * (1.0 - f)))
        cb = np.zeros(shape + (4,), np.float32)
        yy, xx = np.mgrid[0:shape[0], 0:shape[1]].astype(np.float32) / SS
        sh = np.exp(-(((xx - OX) / (18 * S)) ** 2 + ((yy - OY) / (7 * S)) ** 2)) * 0.4
        cb = _over(cb, np.zeros(shape + (3,), np.float32), sh)
        F = _field(pts, shape, 5.4 * S)
        cov, col = shade(F, 0.3, 5.4 * SS * S, 1.0, 0.45, noise3)
        cb = _over(cb, col, cov)
        a_f = _smoke(smoke, shape, noise, 7.0 * S, 0.4, 0.6)
        cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
        out.append(_finish(cb, OW, OH))
    return out



if __name__ == '__main__':
    import struct, zlib
    sys.path.insert(0, os.path.join(HERE, '..', 'trap_v2')); sys.path.insert(0, os.path.join(HERE, '..', 'recolor_yellow'))
    from PIL import Image
    from kbam import write_kbam
    from recolor import recolor
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MOD, 'bam', 'ny#bbalo.bam')
    write_kbam(out, OW, OH, OX, OY, [[Image.fromarray(f, 'RGBA') for f in orb(d)] for d in range(9)])
    dd = open(out, 'rb').read(); open(out, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(dd)) + zlib.compress(dd, 9))
    recolor(out); print('ok', os.path.getsize(out))
