"""Meta-Breath: Cloud, second look (2026-12-24): an acid mist instead of the
dark billows. Wide, low, very transparent pale yellow-green veils with no dark
core, drifting and thinning out, a few yellow glints twinkling in them.
Same canvas and cycles as build_cloud.puff (NY#BCLS, spread animation)."""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'darkness')); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'restructure'))
import numpy as np, cv2
from PIL import Image
from puffs import fbm
W, H, GX, GY = 480, 420, 240, 330          # 2026-12-24: larger, the veils were cut at the edges
THIN = np.array([190, 200, 105], np.float32)        # pale grey-green where the veil is thin
DENSE = np.array([222, 222, 118], np.float32)      # pale acid yellow where it gathers
GLINT = (255, 242, 150)


def puff(nf, size, seed):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    NA, NB = fbm(H, W, seed + 1, 6, 3), fbm(H, W, seed + 2, 6, 5)
    WX, WY = fbm(H, W, seed + 3, 4, 2), fbm(H, W, seed + 4, 4, 2)
    veils = [(rng.normal(0, 0.5), rng.uniform(0.0, 0.8), rng.uniform(0.55, 1.0), rng.uniform(0, 2 * math.pi)) for _ in range(9)]
    glints = [(rng.normal(0, 0.6), rng.uniform(0.05, 0.5), rng.uniform(0, 1)) for _ in range(5)]
    drift = rng.choice([-1, 1]) * rng.uniform(0.10, 0.22)
    out = []
    for t in range(nf):
        u = t / max(1, nf - 1)
        grow = min(1.0, u / 0.4) ** 0.6
        fade = 1.0 if u < 0.5 else max(0.0, 1 - (u - 0.5) / 0.5) ** 1.3
        ph = 2 * math.pi * u
        r = size * (0.7 + 0.6 * grow)                                   # the mist spreads as it thins
        D = np.zeros((H, W), np.float32)
        for bx, bz, bs, bp in veils:
            cx = GX + bx * r + drift * r * u + 0.10 * r * math.sin(ph * 0.7 + bp)
            cy = GY - 0.25 * r - bz * r * 1.1 * grow
            rx = bs * r * 0.85; ry = rx * 0.80                          # 2026-12-24: taller (0.42 was too flat)
            D += np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
        D = cv2.remap(D, xx + WX * size * 0.30, yy + WY * size * 0.14, cv2.INTER_LINEAR)
        n = NA * math.cos(ph * 0.4) + NB * math.sin(ph * 0.4)
        D = np.clip(D * (0.80 + 0.45 * n), 0, None)                     # wisps, soft holes in the veil
        D = cv2.GaussianBlur(D, (0, 0), 6)                              # 2026-12-24: no visible edges
        A = (1 - np.exp(-1.1 * D)) ** 1.6 * fade * (0.5 + 0.5 * grow) * 0.34
        k = np.clip(D / 1.2, 0, 1)[..., None]
        rgb = THIN * (1 - k) + DENSE * k
        for gx_, gz, gp in glints:                                      # a few glints of acid, twinkling
            tw = math.sin(2 * math.pi * (gp + u * 1.6))
            if tw < 0.55:
                continue
            px = int(GX + gx_ * r + drift * r * u); py = int(GY - 0.25 * r - gz * r * 1.6 * grow)
            if 0 <= px < W and 0 <= py < H and A[py, px] > 0.08:
                cv2.circle(rgb, (px, py), 1, GLINT, -1, cv2.LINE_AA)
                A[max(0, py - 1):py + 2, max(0, px - 1):px + 2] = np.maximum(A[max(0, py - 1):py + 2, max(0, px - 1):px + 2], 0.85 * fade)
        img = np.dstack([np.clip(rgb, 0, 255), np.clip(A * 255, 0, 255)]).astype(np.uint8)
        out.append(Image.fromarray(img, 'RGBA'))
    return out


def cycles():                                     # as build_cloud.cycles, a little longer and wider
    empty = [Image.new('RGBA', (W, H))]
    return [empty, puff(30, 48, 111), puff(40, 70, 222), puff(40, 55, 333), puff(40, 74, 444), puff(26, 44, 555)]


def write_mist_bam(path, cycles):
    """as rgba_bam.write_rgba_bam, but with a palette made for the mist: the
    octree gave 11 alpha levels only, and the jumps between them drew contours.
    Here: 2 colours x 100 alpha levels for the veils, 50 entries for the glints."""
    import struct
    from scipy.spatial import cKDTree
    pal = []
    for kk in (0.0, 0.5, 1.0):
        c = THIN * (1 - kk) + DENSE * kk
        for a in np.unique(np.round(np.linspace(1, 120, 66) ** 1).astype(int)):
            pal.append((*c, a))
    for a in np.linspace(40, 255, 40):
        pal.append((*GLINT, a))
    pal = np.array(pal[:255], np.float32)
    tree = cKDTree(pal * np.array([1, 1, 1, 3], np.float32))
    allf = [np.array(f, np.float32) for c in cycles for f in c]
    n = len(allf); fo = 0x18; po = fo + n * 12 + len(cycles) * 4; lo = po + 1024; do = lo + n * 2
    out = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cycles), 0, fo, po, lo)
    fr = bytearray(); data = bytearray()
    for f in allf:
        flat = f.reshape(-1, 4); px = np.zeros(len(flat), np.uint8)
        on = flat[:, 3] >= 1
        if on.any():
            px[on] = tree.query(flat[on] * np.array([1, 1, 1, 3], np.float32))[1] + 1
        px = px.tobytes(); enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', W, H, GX, GY, do + len(data)); data += enc
    start = 0
    for c in cycles: fr += struct.pack('<HH', len(c), start); start += len(c)
    out += fr + bytes((0, 255, 0, 0))
    for i in range(255):
        r, g, b, a = (pal[i] if i < len(pal) else (0, 0, 0, 1))
        a = int(round(a)); out += bytes((int(b), int(g), int(r), 255 if a >= 250 else max(a, 1)))
    out += b''.join(struct.pack('<H', i) for i in range(n)) + data
    open(path, 'wb').write(out)


if __name__ == '__main__':
    import os, struct, sys, zlib
    out = sys.argv[1]
    write_mist_bam(out, cycles())
    d = open(out, 'rb').read(); open(out, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
    print('ok', os.path.getsize(out))
