"""Creature BAM writer: frames (RGBA float, shadow mask, gx, gy), cycles as
frame lists; index 0 transparent, index 1 the creature's shadow (drawn
translucent by the engine), 254 opaque colours from k-means; compressed."""
import struct, zlib
import numpy as np, cv2
from scipy.spatial import cKDTree


def write(path, frames, cycles):
    crops = []
    for img, sh, gx, gy in frames:
        m = (img[..., 3] >= 0.5) | sh
        if not m.any():
            crops.append((np.zeros((1, 1, 3), np.float32), np.zeros((1, 1), np.uint8), 0, 0)); continue
        ys, xs = np.nonzero(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        cls = np.where(img[y0:y1, x0:x1, 3] >= 0.5, 2, np.where(sh[y0:y1, x0:x1], 1, 0)).astype(np.uint8)
        crops.append((img[y0:y1, x0:x1, :3], cls, gx - x0, gy - y0))
    px = np.concatenate([c[0][c[1] == 2] for c in crops if (c[1] == 2).any()]).astype(np.float32)
    rng = np.random.default_rng(0)
    smp = px[rng.choice(len(px), min(len(px), 150000), replace=False)] * 255
    _, _, cen = cv2.kmeans(smp, 254, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 2, cv2.KMEANS_PP_CENTERS)
    tree = cKDTree(cen)
    n = len(crops); nc = len(cycles); nl = sum(len(c) for c in cycles)
    fo = 0x18; co = fo + n * 12; po = co + nc * 4; lo = po + 1024; do = lo + nl * 2
    hdr = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, nc, 0, fo, po, lo)
    fr = bytearray(); data = bytearray()
    for rgb, cls, gx, gy in crops:
        h, w = cls.shape
        idx = np.zeros((h, w), np.uint8); idx[cls == 1] = 1
        if (cls == 2).any():
            idx[cls == 2] = (tree.query(rgb[cls == 2] * 255)[1] + 2).astype(np.uint8)
        p = idx.tobytes(); enc = bytearray(); i = 0
        while i < len(p):
            if p[i] == 0:
                j = i
                while j < len(p) and p[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(p[i]); i += 1
        fr += struct.pack('<HHhhI', w, h, int(gx), int(gy), do + len(data)); data += enc
    cyc = bytearray(); start = 0
    for c in cycles: cyc += struct.pack('<HH', len(c), start); start += len(c)
    palb = bytes((0, 255, 0, 0)) + bytes((0, 0, 0, 0))
    for c in np.clip(cen, 0, 255).astype(np.uint8):
        palb += bytes((int(c[2]), int(c[1]), int(c[0]), 0))
    lut = b''.join(struct.pack('<H', i) for c in cycles for i in c)
    out = bytes(hdr + fr + cyc) + palb + lut + bytes(data)
    out = b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(out, 9)
    open(path, 'wb').write(out)
    return len(out)
