"""The Swamp Beast's animation NYSB (2026-12-27): Icewind Dale II's chimera (the
mod's MCHI) in the black dragon spirits' colours: black scales, olive mane and
wings, the goat ash grey, the dragon's head and tail green black. What a pixel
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
    olive = np.array([.82, 1.0, .24]) * (l * 1.22)[..., None]
    ash = np.array([.92, .94, .84]) * np.where(l < .55, l * .66, .363 + (l - .55) * 1.15)[..., None]
    drag = c * np.array([.60, .72, .48])
    body = np.maximum(step(h, 24.5, 30) * step(v, .30, .42), step(l, .25, .34))[..., None]; goat = (1 - step(s, .22, .36))[..., None]; dr = step(h, 40, 46)[..., None]
    o = olive * (1 - body) + black * body; o = o * (1 - dr) + drag * dr; o = o * (1 - goat) + ash * goat
    return (np.clip(o, 0, 1) * 255).round().astype(np.uint8)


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


os.makedirs(OUT, exist_ok=True)
for f in sorted(glob.glob(f'{SRC}/mchi*.bam')):
    fr, pal, cy, lut = read(f)
    write(f'{OUT}/' + os.path.basename(f).replace('mchi', 'nysb'), [(a, recolour(a, pal), x, y) for a, x, y in fr], cy, lut)
print('ok')
