"""The spirits' icons (the choice of Call Draconic Ancestor): each one's head,
from its own animation in bam/, brightened. Run from the mod root."""
import os, struct, subprocess, sys, zlib
import numpy as np
from PIL import Image


def frame(path, cycle, k=0):
    d = open(path, 'rb').read()
    if d[:4] == b'BAMC': d = zlib.decompress(d[12:])
    nf, nc, tr = struct.unpack_from('<HBB', d, 8); fo, po, lo = struct.unpack_from('<III', d, 12)
    pal = np.frombuffer(d, np.uint8, 1024, po).reshape(256, 4)[:, [2, 1, 0]]
    i = struct.unpack_from('<H', d, lo + 2 * (struct.unpack_from('<HH', d, fo + nf * 12 + cycle * 4)[1] + k))[0]
    w, h, _, _, o = struct.unpack_from('<HHhhI', d, fo + i * 12); raw = o >> 31; o &= 0x7fffffff; a = bytearray()
    while len(a) < w * h:
        if not raw and d[o] == tr: a += bytes([tr]) * (d[o + 1] + 1); o += 2
        else: a.append(d[o]); o += 1
    a = np.frombuffer(bytes(a[:w * h]), np.uint8).reshape(h, w)
    return np.dstack([pal[a], np.where(a > 1, 255, 0)]).astype(np.uint8)


# icon: animation, cycle, crop (fractions of the frame: left, top, right, bottom), gain
ICONS = {
    'ny#ancn': ('nyhdsd', 0, (0.0, 0.12, 1.0, 0.50), 1.35),      # Nydra'Nath
    'ny#hmdk': ('nysxg1', 21, (0.08, 0.42, 0.48, 0.80), 2.0),    # Semptriolix
    'ny#aqzt': ('nyaqg1', 16, (0.36, 0.66, 0.66, 1.0), 2.0),     # Aquazz'atrix
    'ny#phat': ('nyphg1', 18, (0.34, 0.50, 0.66, 0.96), 1.6),    # Pharaon Hekatomb I
    'ny#cort': ('nyhysd', 0, (0.24, 0.24, 0.76, 0.72), 1.8),        # Corrolisk: its heads
    'ny#best': ('nysbsd', 1, (0.0, 0.18, 0.52, 0.75), 2.1),      # The Swamp Beast: its heads
    'ny#baaz': ('nybzg1', 18, (0.38, 0.0, 0.86, 0.50), 2.0),      # Baazel'Split
    'ny#fyzz': ('nyftsd', 2, (0.0, 0.0, 1.0, 1.0), 1.7),         # Fyzz'Tikrana
    'ny#boga': ('nybosd', 2, (0.0, 0.0, 1.0, 1.0), 1.7),         # Boganatrazz
}
for s, (b, c, (l, t, r, bo), g) in ICONS.items():
    f = frame(f'bam/{b}.bam', c); h, w = f.shape[:2]
    f = f[int(t * h):int(bo * h), int(l * w):int(r * w)].copy()
    f[..., :3] = np.clip((f[..., :3] / 255.) ** 0.85 * g * 255, 0, 255)
    im = Image.fromarray(f, 'RGBA'); im = im.crop(im.getchannel('A').getbbox())
    k = 80 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
    im.save(f'works/icons/rsi/{s}_C_80.png')
    subprocess.run([sys.executable, 'works/restructure/art_icons.py', s, '.'], check=True)
subprocess.run([sys.executable, 'works/ancestors/build_icons_rsi.py'], check=True)      # (takes back its own _C_80.png)
