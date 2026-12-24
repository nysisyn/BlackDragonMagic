"""write_kbam: as rgba_bam.write_rgba_bam, but the palette from k-means in
premultiplied colour (alpha weighted), so soft edges and halos get enough
alpha levels (the octree left jumps of 9 -> 44 that drew a ring)."""
import struct
import numpy as np, cv2


def write_kbam(path, W, H, GX, GY, cycles):
    allf = [np.asarray(f, np.float32) for c in cycles for f in c]
    px = np.concatenate([f.reshape(-1, 4) for f in allf]); px = px[px[:, 3] >= 2]
    a = px[:, 3:] / 255
    feat = np.concatenate([px[:, :3] * a, px[:, 3:] * 1.5], 1).astype(np.float32)
    rng = np.random.default_rng(0)
    smp = feat[rng.choice(len(feat), min(len(feat), 60000), replace=False)]
    K = min(255, len(np.unique(smp, axis=0)))
    _, _, cen = cv2.kmeans(smp, K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.2), 3, cv2.KMEANS_PP_CENTERS)
    from scipy.spatial import cKDTree
    tree = cKDTree(cen)
    al = np.clip(cen[:, 3] / 1.5, 1, 255)
    rgb = np.clip(cen[:, :3] / (al[:, None] / 255), 0, 255)
    n = len(allf); fo = 0x18; po = fo + n * 12 + len(cycles) * 4; lo = po + 1024; do = lo + n * 2
    out = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cycles), 0, fo, po, lo)
    fr = bytearray(); data = bytearray()
    for f in allf:
        flat = f.reshape(-1, 4); idx = np.zeros(len(flat), np.uint8); on = flat[:, 3] >= 2
        if on.any():
            aa = flat[on, 3:] / 255
            idx[on] = tree.query(np.concatenate([flat[on, :3] * aa, flat[on, 3:] * 1.5], 1))[1] + 1
        p = idx.tobytes(); enc = bytearray(); i = 0
        while i < len(p):
            if p[i] == 0:
                j = i
                while j < len(p) and p[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(p[i]); i += 1
        fr += struct.pack('<HHhhI', W, H, GX, GY, do + len(data)); data += enc
    start = 0
    for c in cycles: fr += struct.pack('<HH', len(c), start); start += len(c)
    out += fr + bytes((0, 255, 0, 0))
    for i in range(255):
        if i < len(cen):
            r, g, b = rgb[i]; A = int(round(al[i]))
            out += bytes((int(b), int(g), int(r), 255 if A >= 250 else max(A, 1)))
        else:
            out += bytes((0, 0, 0, 1))
    out += b''.join(struct.pack('<H', i) for i in range(n)) + data
    open(path, 'wb').write(out)
