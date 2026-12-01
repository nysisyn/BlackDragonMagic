"""UNUSED (not drawn by the game for the trap's explosion, 2026-12-01).
Trap: the black puffs of the other breaths at its explosion. The Ball and
the Cone cast their black puffs (a second projectile, spread NY#BDBS) when
cast; the Trap explodes later, so its own projectile carries them: explosion
animation (0x21c) = the VVC NY#BTRPK (drawn as it is, not brightened), a BAM
pre-rendered here: 16 of NY#BDBS's puffs over the 20-ft. area (ellipse
512 x 256 px), each starting at its own moment. Composed in RGBA (overlapping puffs
blend), reduced to 255 colours with alpha. The spread (SPBDRAE2, yellow) stays;
the centre burst SPBDIMSP is replaced.
Usage: trap_black.py [mod]
"""
import os, random, struct, sys, zlib
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..')
P = lambda *a: os.path.join(MOD, *a)
random.seed(7)

d = open(P('bam', 'ny#bdbs.bam'), 'rb').read()
d = zlib.decompress(d[12:]) if d[:4] == b'BAMC' else d
nf, nc, ck = struct.unpack_from('<HBB', d, 8); fo, po, lo = struct.unpack_from('<III', d, 12)
pal = d[po:po + 1024]


def frame(i):
    w, h, cx, cy, off = struct.unpack_from('<HHhhI', d, fo + 12 * i)
    rle = not (off & 0x80000000); p = off & 0x7fffffff; px = []
    while len(px) < w * h:
        v = d[p]; p += 1
        if rle and v == ck:
            px += [ck] * (d[p] + 1); p += 1
        else:
            px.append(v)
    return w, h, cx, cy, px[:w * h]


puff = [frame(i) for i in range(1, nf)]          # frame 0: the empty one
W, H, CX, CY = 640, 380, 320, 190
RX, RY = 230, 115                                 # inside the 20-ft. area
N, NF = 16, 48
puffs = []
for _ in range(N):
    while True:
        x, y = random.uniform(-1, 1), random.uniform(-1, 1)
        if x * x + y * y <= 1:
            break
    puffs.append((CX + x * RX, CY + y * RY, random.randint(0, 14)))
# composed in RGBA (overlapping puffs blend), then back to 255 colours
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rsi_icons.py')).read()
exec(_src[_src.index('def reduce('):_src.index('def write(')])      # rsi_icons.py runs on import
palette = [struct.unpack_from('<BBBB', pal, 4 * i) for i in range(256)]       # B G R A


def rgba(i):
    b, g, r, a = palette[i]
    return (r, g, b, a if a else 255)                                          # EE: alpha 0 = opaque


imgs = []
for k in range(len(puff)):
    w, h, cx, cy, px = puff[k]
    im = Image.new('RGBA', (w, h)); im.putdata([(0, 0, 0, 0) if v == ck else rgba(v) for v in px])
    imgs.append((im, cx, cy))
frames_img = []
for t in range(NF):
    canvas = Image.new('RGBA', (W, H))
    for x, y, start in puffs:
        k = t - start
        if 0 <= k < len(imgs):
            im, cx, cy = imgs[k]
            canvas.alpha_composite(im, (int(x) - cx, int(y) - cy))
    frames_img.append(canvas)
cols, idx = reduce(frames_img, 255)
pal = b''.join([struct.pack('<BBBB', 0, 255, 0, 0)] +
               [struct.pack('<BBBB', c[2], c[1], c[0], c[3]) for c in cols]) + b'\0' * 4 * (255 - len(cols))
frames = [bytes(idx.get(p, 0) if p[3] > 0 else 0 for p in f.get_flattened_data()) for f in frames_img]
ck = 0
fo2 = 0x18; po2 = fo2 + 12 * NF + 4; lo2 = po2 + 1024; ds = lo2 + 2 * NF
out = bytearray(b'BAM V1  ' + struct.pack('<HBBIII', NF, 1, 0, fo2, po2, lo2))
data = bytearray()
for f in frames:
    out += struct.pack('<HHhhI', W, H, CX, CY, (ds + len(data)) | 0x80000000); data += f
out += struct.pack('<HH', NF, 0) + pal + b''.join(struct.pack('<H', i) for i in range(NF)) + data
open(P('bam', 'ny#btrpk.bam'), 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(bytes(out), 9))
# the VVC: Eruption's black layer's (drawn as it is), this BAM
v = bytearray(open(P('vvc', 'ny#berud.vvc'), 'rb').read())
v[0x08:0x10] = b'NY#BTRPK'
open(P('vvc', 'ny#btrpk.vvc'), 'wb').write(v)
p = bytearray(open(P('pro', 'ny#btrp.pro'), 'rb').read())
p[0x21c:0x224] = b'NY#BTRPK'
open(P('pro', 'ny#btrp.pro'), 'wb').write(p)
print('ok, transparent index', ck)
