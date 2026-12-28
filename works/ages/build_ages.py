"""The three ages of the black dragon's beasts (2026-12-28, the user's): the young ones and the
adults wear their ancestor's animation, smaller; the ancestor keeps his. Every frame is resized
about its centre (so that nothing trembles), in its own file's palette.
   N1xx  young, 65%        N2xx  adult, 82%        (NYxx the ancestor, 100%)
Run from the mod root: works/ages/build_ages.py -> bam/n1*.bam, bam/n2*.bam. Installed by tpa/beasts.tpa."""
import glob, os, struct, subprocess, sys, tempfile, zlib, ctypes
from multiprocessing import Pool
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

LOOKS = 'nysx', 'nyaq', 'nyft', 'nysb', 'nyhy', 'nyph', 'nybo'
AGES = (('n1', .65), ('n2', .82))
C = r'''
int dec(const unsigned char*s,int n,unsigned char*o){int k=0;while(k<n){if(*s==0){int r=s[1]+1;s+=2;while(r--&&k<n)o[k++]=0;}else o[k++]=*s++;}return 0;}
int enc(const unsigned char*s,int n,unsigned char*o){int k=0,i=0;while(i<n){if(s[i]==0){int j=i;while(j<n&&s[j]==0&&j-i<256)j++;o[k++]=0;o[k++]=j-i-1;i=j;}else o[k++]=s[i++];}return k;}'''


def lib():
    d = tempfile.gettempdir(); so = f'{d}/ny_rle_{os.getpid()}.so'; open(so[:-3] + '.c', 'w').write(C)
    subprocess.check_call(['gcc', '-O3', '-shared', '-fPIC', so[:-3] + '.c', '-o', so]); return ctypes.CDLL(so)


def one(f):
    L = lib(); b = open(f, 'rb').read(); b = zlib.decompress(b[12:]) if b[:4] == b'BAMC' else b
    n, nc, ti, fo, po, lo = struct.unpack_from('<HBBIII', b, 8); assert ti == 0
    pal = np.frombuffer(b, np.uint8, 1024, po).reshape(256, 4)[:, 2::-1].astype(np.float32)          # RGB
    co = fo + 12 * n; cyc = b[co:co + 4 * nc]; nl = max([sum(struct.unpack_from('<HH', cyc, 4 * i)) for i in range(nc)] + [0]); lut = b[lo:lo + 2 * nl]
    g = (np.arange(64) * 255 / 63).astype(np.float32); cube = np.stack(np.meshgrid(g, g, g, indexing='ij'), -1).reshape(-1, 3)
    near = (cKDTree(pal[2:]).query(cube)[1] + 2).astype(np.uint8)
    fr = []
    for i in range(n):
        w, h, cx, cy, off = struct.unpack_from('<HHhhI', b, fo + 12 * i); o = off & 0x7fffffff
        if off >> 31: a = np.frombuffer(b, np.uint8, w * h, o).reshape(h, w)
        else: a = np.zeros(max(w * h, 1), np.uint8); L.dec(b[o:o + 2 * w * h + 2], w * h, a.ctypes.data_as(ctypes.c_char_p)); a = a[:w * h].reshape(h, w)
        fr.append((a, cx, cy))
    for tag, s in AGES:
        F, D = b'', bytearray(); base = 24 + 12 * n + 4 * nc + 1024 + 2 * nl
        for a, cx, cy in fr:
            h, w = a.shape; on = a > 1; sh = a == 1; m = 4
            if not (on.any() or sh.any()): F += struct.pack('<HHhhI', 1, 1, 0, 0, base + len(D)); D += b'\0\0'; continue
            u0, v0 = int(np.floor(-cx * s)), int(np.floor(-cy * s)); u1, v1 = int(np.ceil((w - cx) * s)), int(np.ceil((h - cy) * s))
            p = np.zeros((h + 2 * m, w + 2 * m, 5), np.float32); q = p[m:-m, m:-m]; q[..., :3] = pal[a] * on[..., None]; q[..., 3] = on * 255; q[..., 4] = sh * 255
            box = (max(0, u0 / s + cx + m), max(0, v0 / s + cy + m), min(w + 2 * m, u1 / s + cx + m), min(h + 2 * m, v1 / s + cy + m))
            r = np.stack([np.asarray(Image.fromarray(p[..., k]).resize((u1 - u0, v1 - v0), Image.BICUBIC, box=box)) for k in range(5)], -1)
            al = r[..., 3]; c = np.clip(r[..., :3] * 255 / np.maximum(al, 1)[..., None], 0, 255); k = (c * 63 / 255 + .5).astype(np.int32)
            x = np.where(al >= 127, near[k[..., 0] * 4096 + k[..., 1] * 64 + k[..., 2]], np.where(r[..., 4] + al >= 127, 1, 0)).astype(np.uint8)
            ys, xs = np.nonzero(x)
            if not len(ys): F += struct.pack('<HHhhI', 1, 1, 0, 0, base + len(D)); D += b'\0\0'; continue
            y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; x = np.ascontiguousarray(x[y0:y1, x0:x1]); e = np.zeros(2 * x.size + 2, np.uint8)
            k = L.enc(x.ctypes.data_as(ctypes.c_char_p), x.size, e.ctypes.data_as(ctypes.c_char_p))
            F += struct.pack('<HHhhI', x1 - x0, y1 - y0, -u0 - x0, -v0 - y0, base + len(D)); D += e[:k].tobytes()
        q = 24 + 12 * n + 4 * nc; out = b'BAM V1  ' + struct.pack('<HBBIII', n, nc, 0, 24, q, q + 1024) + F + cyc + b[po:po + 1024] + lut + bytes(D)
        open('bam/' + tag + os.path.basename(f)[2:], 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(out, 9))
    return f


if __name__ == '__main__':
    fs = [f for l in (sys.argv[1:] or LOOKS) for f in sorted(glob.glob(f'bam/{l}*.bam'))]
    with Pool(os.cpu_count()) as p:
        for f in p.imap_unordered(one, fs): pass
    print(len(fs), 'files, two sizes;', sum(os.path.getsize(x) for x in glob.glob('bam/n[12]*.bam')) // 1000000, 'MB')
