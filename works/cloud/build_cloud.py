"""Meta-Breath: Cloud, level 6 (2026-12-24, the user's option A, after the
research "Sorts de nuage mortel"): the monk's line breath, then at the
point a lingering cloud of acid as Death Fog, in the line breath's colours.
  - NY#BCLD, the spell (WIZARD_NY_BREATH_CLOUD), on a point without a
    projectile (as Meta-Breath: Animation): the breath on the disciple (VVCs
    NY#BLKM / NY#BLGM, roar, pause), the line NY#BCLL and the cloud NY#BCLZ
    cast at the point (opcode 148); he is not hit by his line (opcode 206);
  - NY#BCLL, the line: projectile placeholder 1 (the monk's), 6d4 acid, save
    vs. Breath for half;
  - NY#BCLZ, the cloud: projectile NY#BCLZP (placeholder 51: Darkness's,
    "20 ft." by the game's scale (170), its enemies only, 10 pulses of 1
    round = 1 turn, spread animation NY#BCLS): 2d4 acid a round, save vs.
    Breath for half;
  - NY#BCLS: the cloud's puffs (Stinking Cloud's layout, as Darkness's
    works/darkness/puffs.py), black vapour lit acid yellow from within,
    yellow motes of acid in it.
All magic resistance ignored, as every Meta-Breath. (Dissolving Presence,
the aura it replaces: NY#BDPU, NY#BDPE, NY#BDPB / F, no longer used.)
Usage: build_cloud.py"""
import math, os, struct, sys, zlib
import numpy as np, cv2
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, os.path.join(MOD, 'works', 'darkness')); sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import puffs
from puffs import fbm
from rgba_bam import write_rgba_bam
from iemodel import mk_eff


def w8(b, o, s): b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def eff(op, **kw):
    e = bytearray(mk_eff(op, **kw)); e[0x0d] = 0; return e            # magic resistance ignored


TPL = open(P('spl', 'ny#sdrb.spl'), 'rb').read(); TPL_HO = struct.unpack_from('<I', TPL, 0x64)[0]


def spell(path, heads, level, school, icon='', rng=20, ct=3, flags=0x400):
    hdr = bytearray(TPL[:TPL_HO])
    struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    struct.pack_into('<I', hdr, 0x18, flags); hdr[0x25] = school
    struct.pack_into('<I', hdr, 0x34, level); w8(hdr, 0x3a, icon)
    struct.pack_into('<H', hdr, 0x68, len(heads))
    hs, fx = b'', b''; n = 0
    for lv, tgt, r, proj, effs in heads:
        h = bytearray(TPL[TPL_HO:TPL_HO + 0x28])
        w8(h, 0x04, icon[:-1] + 'B' if icon else ''); h[0x0c] = tgt
        struct.pack_into('<H', h, 0x0e, r); struct.pack_into('<H', h, 0x10, lv); struct.pack_into('<H', h, 0x12, ct)
        struct.pack_into('<HH', h, 0x1e, len(effs), n); struct.pack_into('<H', h, 0x26, proj)
        hs += bytes(h); fx += b''.join(bytes(e) for e in effs); n += len(effs)
    struct.pack_into('<IHH', hdr, 0x6a, TPL_HO + len(hs), 0, 0)
    open(path, 'wb').write(bytes(hdr) + hs + fx)

W, H, GX, GY = 340, 300, 170, 250
YEL = np.array([237, 204, 41], np.float32)


def puff(nf, size, seed):
    """one puff of the acid cloud: Darkness's billows, black, lit acid yellow
    from within at their edges, yellow motes rising in it"""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    NA, NB = fbm(H, W, seed + 1, 6, 4), fbm(H, W, seed + 2, 6, 4)
    WX, WY = fbm(H, W, seed + 3, 4, 3), fbm(H, W, seed + 4, 4, 3)
    blobs = [(rng.normal(0, 0.45), rng.uniform(0.0, 1.0), rng.uniform(0.45, 0.85), rng.uniform(0, 2 * math.pi)) for _ in range(14)]
    motes = [(rng.normal(0, 0.5), rng.uniform(0, 1), rng.uniform(0, 1)) for _ in range(10)]
    out = []
    for t in range(nf):
        u = t / max(1, nf - 1)
        grow = min(1.0, u / 0.35) ** 0.7
        fade = 1.0 if u < 0.6 else max(0.0, 1 - (u - 0.6) / 0.4)
        ph = 2 * math.pi * u
        D = np.zeros((H, W), np.float32); r = size * (0.55 + 0.45 * grow)
        for bx, bz, bs, bp in blobs:
            cx = GX + bx * r + 0.12 * r * math.sin(ph + bp)
            cy = GY - 0.15 * r - bz * r * 0.95 * grow - 0.08 * r * math.cos(ph * 1.3 + bp)
            rr = bs * r * 0.55
            D += np.exp(-(((xx - cx) / rr) ** 2 + ((yy - cy) / (rr * 0.85)) ** 2))
        D = cv2.remap(D, xx + WX * size * 0.12 * (0.6 + u), yy + WY * size * 0.10 * (0.6 + u), cv2.INTER_LINEAR)
        n = NA * math.cos(ph * 0.5) + NB * math.sin(ph * 0.5)
        D = np.clip(D * (1 + 0.35 * n) - 0.22, 0, None)
        A = (1 - np.exp(-2.4 * D)) * fade * (0.55 + 0.45 * grow) * 0.82
        edge = np.clip(1 - D / 0.3, 0, 1) ** 1.2 * (D > 0.01)               # thin parts: lit acid yellow from within
        Db = cv2.GaussianBlur(D, (0, 0), 3.5)
        gx = cv2.Sobel(Db, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Db, cv2.CV_32F, 0, 1, ksize=3)
        L = np.clip((gx * 0.55 + gy * 0.85) * 3 + 0.04, 0, 1) ** 1.3
        dark = np.stack([8 + 22 * L, 9 + 24 * L, 6 + 14 * L], -1)
        inner = np.clip(n * 1.8 - 0.9, 0, 1) * np.clip(D / 0.6, 0, 1)        # glowing veins inside
        glow = (0.85 * edge + 0.4 * inner)[..., None]
        rgb = dark * (1 - glow) + YEL * glow
        for mx, mz, mp in motes:                                       # motes of acid rising in it
            q = (mp + u * 0.8) % 1
            px = GX + mx * r; py = GY - 0.15 * r - (0.1 + 0.9 * q) * r * grow
            if A[int(min(H - 1, max(0, py))), int(min(W - 1, max(0, px)))] > 0.2:
                cv2.circle(rgb, (int(px), int(py)), 1, (255, 235, 120), -1, cv2.LINE_AA)
        img = np.dstack([np.clip(rgb, 0, 255), np.clip(A * 255, 0, 255)]).astype(np.uint8)
        out.append(Image.fromarray(img, 'RGBA'))
    return out


def cycles():                                     # Darkness's sizes x 4/3, for the 170 area
    empty = [Image.new('RGBA', (W, H))]
    return [empty, puff(23, 41, 111), puff(33, 64, 222), puff(34, 47, 333), puff(33, 68, 444), puff(18, 36, 555)]


if __name__ == '__main__':
    bam = P('bam', 'ny#bcls.bam')
    import mist                                                          # 2026-12-24: the acid mist (mist.py)
    mist.write_mist_bam(bam, mist.cycles())
    d = open(bam, 'rb').read(); open(bam, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
    p = bytearray(open(P('pro', 'ny#sdrkp.pro'), 'rb').read())          # Darkness's: area, pulses, spread animation
    struct.pack_into('<H', p, 0x200, 0x40)                               # its enemies only
    struct.pack_into('<HH', p, 0x204, 170, 170)                          # "20 ft."
    struct.pack_into('<B', p, 0x216, 10)                                 # 10 pulses: 1 turn
    w8(p, 0x228, 'NY#BCLS')
    open(P('pro', 'ny#bclzp.pro'), 'wb').write(p)
    line = eff(12, tg=2, p2=0x10000, sv=2, sp=0x100); struct.pack_into('<II', line, 0x1c, 6, 4)
    spell(P('spl', 'ny#bcll.spl'), [(1, 4, 32767, 3001, [line])], 6, 6, ct=0)
    cloud = eff(12, tg=2, p2=0x10000, sv=2, sp=0x100); struct.pack_into('<II', cloud, 0x1c, 2, 4)
    spell(P('spl', 'ny#bclz.spl'), [(1, 4, 32767, 3051, [cloud])], 6, 6, ct=0)
    fx = [eff(165, tg=1, du=2), eff(174, tg=1, tm=1, res='NY#BROAR'),
          eff(215, tg=1, du=5, res='NY#BLKM'), eff(215, tg=1, du=5, res='NY#BLGM'),
          eff(206, tg=1, p1=-1, du=6, res='NY#BCLL'),
          eff(148, tg=1, p2=1, tm=1, res='NY#BCLL'), eff(148, tg=1, p2=1, tm=1, res='NY#BCLZ')]
    spell(P('spl', 'ny#bcld.spl'), [(1, 4, 30, 1, fx)], 6, 6, icon='NY#BCLDC', ct=4, flags=0)
    print('ok', os.path.getsize(bam))
