"""BAM V1 writer for creature animations: unique RGBA frames (cropped to
their content), cycles as lists of frame numbers (frames shared between
cycles), one palette for all: index 0 transparent, index 1 the creature
shadow (unused), 254 colours with the palette alpha (EE)."""
import struct, zlib
import numpy as np
from PIL import Image


def write(path, frames, cycles, compress=True):
    """frames: list of (rgba float HxWx4, gx, gy); cycles: lists of indices"""
    crops = []
    for f, gx, gy in frames:
        a = f[..., 3] > 0.25
        if not a.any(): crops.append((np.zeros((1, 1, 4), np.float32), 0, 0)); continue
        ys, xs = np.nonzero(a); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        crops.append((f[y0:y1, x0:x1], int(round(gx - x0)), int(round(gy - y0))))
    W = max(c[0].shape[1] for c in crops); Hs = [c[0].shape[0] for c in crops]
    strip = np.zeros((sum(Hs), W, 4), np.float32); y = 0
    for (c, gx, gy), h in zip(crops, Hs): strip[y:y + h, :c.shape[1]] = c; y += h
    a8 = (np.clip(strip, 0, 1) * 255 + 0.5).astype(np.uint8)
    a8[a8[..., 3] < 64] = 0
    img = Image.fromarray(a8, 'RGBA')
    q = img.quantize(254, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    pal = q.getpalette('RGBA')[:254 * 4]
    qi = np.array(q, np.uint8)
    idx = np.where(np.array([pal[p * 4 + 3] for p in range(254)] + [0, 0], np.uint8)[qi] < 8, 0, qi.astype(np.int32) + 2).astype(np.uint8)
    n = len(crops); nc = len(cycles); nl = sum(len(c) for c in cycles)
    fo = 0x18; co = fo + n * 12; po = co + nc * 4; lo = po + 1024; do = lo + nl * 2
    hdr = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, nc, 0, fo, po, lo)
    fr = bytearray(); data = bytearray(); y = 0
    for (c, gx, gy), h in zip(crops, Hs):
        w = c.shape[1]; px = idx[y:y + h, :w].tobytes(); y += h
        enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', w, h, gx, gy, do + len(data)); data += enc
    cyc = bytearray(); start = 0
    for c in cycles: cyc += struct.pack('<HH', len(c), start); start += len(c)
    palb = bytes((0, 255, 0, 0)) + bytes((0, 0, 0, 0))
    for i in range(254):
        r, g, b, a = pal[i * 4:i * 4 + 4]
        palb += bytes((b, g, r, 255 if a >= 250 else max(a, 1)))
    lut = b''.join(struct.pack('<H', i) for c in cycles for i in c)
    out = bytes(hdr + fr + cyc) + palb + lut + bytes(data)
    if compress: out = b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(out, 9)
    open(path, 'wb').write(out)
    return len(out)
