"""The black dragon's brood: the game's juvenile dragon (MDRJ, Siege of
Dragonspear's, red) made black: scales black with relief, the wings olive with
darker bones, the belly and the horns ivory; reduced (area averaging).
Usage: dragon.py <folder of mdrjg1/2.bam> <out folder> <prefix> <scale>"""
import os, struct, sys, zlib
import numpy as np, cv2
from PIL import Image
step = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def read(p):
    d = open(p, 'rb').read(); d = zlib.decompress(d[12:]) if d[:4] == b'BAMC' else d
    nf, nc, tr = struct.unpack_from('<HBB', d, 8); fo, po, lo = struct.unpack_from('<III', d, 12)
    pal = np.frombuffer(d, np.uint8, 1024, po).reshape(256, 4)[:, [2, 1, 0]].astype(np.float32) / 255; fr = []
    for i in range(nf):
        w, h, x, y, o = struct.unpack_from('<HHhhI', d, fo + i * 12); raw = o >> 31; o &= 0x7fffffff
        if raw: a = d[o:o + w * h]
        else:
            a = bytearray()
            while len(a) < w * h:
                if d[o] == tr: a += bytes([tr]) * (d[o + 1] + 1); o += 2
                else: a.append(d[o]); o += 1
        fr.append((np.frombuffer(bytes(a[:w * h]), np.uint8).reshape(h, w), x, y))
    cy = [struct.unpack_from('<HH', d, fo + nf * 12 + c * 4) for c in range(nc)]
    return fr, pal, cy, struct.unpack_from(f'<{max(n + s for n, s in cy)}H', d, lo), tr


def recolour(c, m, lift):
    l = c @ np.array([.3, .59, .11], np.float32); k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2) + 1e-4
    b = np.dstack([cv2.GaussianBlur(c[..., i] * m, (0, 0), 2) / k for i in range(3)]).astype(np.float32)
    hsv = cv2.cvtColor(np.clip(b, 0, 1), cv2.COLOR_RGB2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; h = np.where(h > 180, h - 360, h)
    r = c[..., 0]; own = cv2.cvtColor(c, cv2.COLOR_RGB2HSV); os_ = own[..., 1]; oh = np.where(own[..., 0] > 180, own[..., 0] - 360, own[..., 0])
    belly = step(oh, 22, 32) * step(l, .20, .36) * step(os_, .1, .2) * (oh < 70); horn = (1 - step(os_, .22, .34)) * step(l, .42, .56)
    wing = (1 - step(s, .42, .58)) * (1 - step(h, 14, 24))
    black = np.array([.030, .034, .026]) + (np.clip(r, 0, 1) ** 1.15)[..., None] * np.array([.50, .55, .42]) * lift
    olive = np.array([.78, 1., .28]) * (.030 + l ** 1.05 * .62 * (.62 + .38 * lift))[..., None]; iv = np.array([.94, .90, .72]) * np.clip(l * 1.15, 0, .92)[..., None]
    o = black * (1 - wing[..., None]) + olive * wing[..., None]; q = np.maximum(belly * .62, horn)[..., None]
    return np.clip(o * (1 - q) + iv * q, 0, 1)


def convert(fr, pal, tr, S, lift=1., sharp=.7):
    out = []
    for a, x, y in fr:
        c = pal[a]; dark = (c.max(-1) < .012) & (a != tr)                      # some sequences' shadow is black, not the shadow's colour
        n, lab, st, _ = cv2.connectedComponentsWithStats(dark.astype(np.uint8), connectivity=4); blk = (st[lab, 4] > 260) & (lab > 0)
        sh = (a == 1) | blk; m = (a > 1) & ~sh & (a != tr); o = recolour(c.astype(np.float32), m, lift).astype(np.float32)
        # the frame placed so that its centre falls on a whole pixel
        W, H = int(np.ceil(x * S)) + 2, int(np.ceil(y * S)) + 2; w = W + int(np.ceil((a.shape[1] - x) * S)) + 2; h = H + int(np.ceil((a.shape[0] - y) * S)) + 2
        M = np.float32([[S, 0, W - x * S], [0, S, H - y * S]]); K = int(round(1 / S))
        def red(im):
            b = cv2.GaussianBlur(im, (0, 0), .36 / S) if S < .8 else im
            return cv2.warpAffine(b, M, (w, h), flags=cv2.INTER_LINEAR)
        al = red(m.astype(np.float32)); col = red(o * m[..., None]) / np.maximum(al, 1e-3)[..., None]; s = red(sh.astype(np.float32))
        if sharp: g = cv2.GaussianBlur(col * al[..., None], (0, 0), 1.1) / np.maximum(cv2.GaussianBlur(al, (0, 0), 1.1), 1e-3)[..., None]; col = np.clip(col + sharp * (col - g), 0, 1)
        q = np.where(al > .40, 2, np.where(s > .42, 1, 0)).astype(np.uint8); ys, xs = np.nonzero(q); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out.append((q[y0:y1, x0:x1], np.ascontiguousarray((col[y0:y1, x0:x1] * 255).round().astype(np.uint8)), W - x0, H - y0))
    return out


def write(path, fr, cy, lut):
    px = np.concatenate([o[a > 1] for a, o, _, _ in fr]); g = px[(px[:, 1] > 150) & (px[:, 2] < 90) & (px[:, 1] > px[:, 0].astype(int) + 40)]; px = np.concatenate([px] + [g] * (1 + len(px) // (120 * max(1, len(g)))) if len(g) else [px]); q = Image.fromarray(px[None]).quantize(254, method=Image.Quantize.MEDIANCUT); p = (q.getpalette() + [0] * 762)[:762]
    pal = struct.pack('<4B4B', 0, 255, 0, 0, 0, 0, 0, 0) + b''.join(struct.pack('<4B', p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 0) for i in range(254))
    fo = 0x18; po = fo + 12 * len(fr) + 4 * len(cy); lo = po + 1024; o0 = lo + 2 * len(lut); head = bytearray(); blob = bytearray()
    for a, o, x, y in fr:
        qa = np.array(Image.fromarray(o).quantize(palette=q, dither=Image.Dither.NONE), np.uint8) + 2
        head += struct.pack('<HHhhI', a.shape[1], a.shape[0], x, y, (o0 + len(blob)) | 0x80000000); blob += np.where(a > 1, qa, a).astype(np.uint8).tobytes()
    head += b''.join(struct.pack('<HH', *c) for c in cy)
    d = b'BAM V1  ' + struct.pack('<HBBIII', len(fr), len(cy), 0, fo, po, lo) + head + pal + b''.join(struct.pack('<H', i) for i in lut) + blob
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9))


if __name__ == '__main__':
    src, out, pre, S = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]); os.makedirs(out, exist_ok=True)
    for g in ('g1', 'g2'):
        fr, pal, cy, lut, tr = read(f'{src}/mdrj{g}.bam'); f = convert(fr, pal, tr, S, 1.35 if S < .5 else 1.); write(f'{out}/{pre}{g}.bam', f, cy, lut); print(g, len(f), max(a.shape for a, *_ in f))
