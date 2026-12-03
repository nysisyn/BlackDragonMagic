"""Grasping Muck (NY#SMUK), level 4 (5 until 2026-12-03, swapped with Corrupt Water), Alteration, 2026-12-03: from the black
dragon's lair action (D&D 5e): tendrils of roiling muck grasp up to three
creatures of the dragon's choice; Strength save or restrained.
Adapted: a pool of black muck at a point within 40 ft., 20 ft., 3 rounds
(4 at level 12, 5 at 15, 6 at 18; 2026-12-03, as the save); each round three
tendrils grasp three enemies in it (never allies): save vs. Death at -2 or
restrained 1 round: cannot move (opcode 126, 0 %, as Entangle),
AC -2, THAC0 -2; it can still attack and cast. Magic resistance applies.
Projectiles NY#SMUKP / NY#SMKP4 / 5 / 6 (31-34): Corrupt Water's (explosion effect 0xFE, extended
flags 0x16), 3 to 6 pulses a round apart, area flags: only enemies (bit 6) and
single target (bit 15) with the dice for multiple targets 3d1 (0x244 /
0x246): three victims per pulse. Spread animation NY#SMUKS: patches of muck
welling up and bubbling (works/muck/muck.py slick). On each victim, the VVC
NY#SMUKT: three tendrils of glossy mud (Entangle's SPENTAAI) coiling round
its feet for the round.
Icons NY#SMUKB / C: the mud tendrils, necrotic green (RSI art, works/icons/
rsi/ny#smuk_*; ordinary ones by works/restructure/art_icons.py).
Usage: build_grasping_muck.py [mod]
"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure')); sys.path.insert(0, HERE)
from iemodel import mk_eff
from PIL import Image
import muck
P = lambda *a: os.path.join(MOD, *a)


def read_bam(path):
    d = open(path, 'rb').read()
    if d[:4] == b'BAMC': d = zlib.decompress(d[12:])
    nf, nc, tr, fo, po, lo = struct.unpack_from('<HBBIII', d, 8)
    pal = [struct.unpack_from('<BBBB', d, po + i * 4) for i in range(256)]
    cyc = [struct.unpack_from('<HH', d, fo + nf * 12 + c * 4) for c in range(nc)]
    lut = [struct.unpack_from('<H', d, lo + i * 2)[0] for i in range(max(n + s for n, s in cyc))]
    frames = []
    for f in range(nf):
        w, h, cx, cy, dat = struct.unpack_from('<HHhhI', d, fo + f * 12)
        rle = not (dat >> 31); i = dat & 0x7fffffff; px = bytearray()
        while len(px) < w * h:
            b = d[i]; i += 1
            if rle and b == tr: px += bytes([tr]) * (d[i] + 1); i += 1
            else: px.append(b)
        im = Image.new('RGB', (max(w, 1), max(h, 1)))
        if w * h: im.putdata([(0, 0, 0) if p == tr else (pal[p][2], pal[p][1], pal[p][0]) for p in px[:w * h]])
        frames.append((im, cx, cy))
    return [[frames[lut[s + k]] for k in range(n)] for n, s in cyc]


def write_rgba_bam(path, W, H, GX, GY, cycles):
    """cycles: lists of RGBA frames -> BAM V1, palette alpha (EE)."""
    allf = [f for c in cycles for f in c]
    strip = Image.new('RGBA', (W, H * len(allf)))
    for i, f in enumerate(allf): strip.paste(f, (0, i * H))
    q = strip.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    pal = q.getpalette('RGBA')[:255 * 4]
    idx = bytes(0 if pal[p * 4 + 3] < 8 else p + 1 for p in q.tobytes())
    n = len(allf); fo = 0x18; po = fo + n * 12 + len(cycles) * 4; lo = po + 1024; do = lo + n * 2
    out = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cycles), 0, fo, po, lo)
    fr = bytearray(); data = bytearray(); fs = W * H
    for k in range(n):
        px = idx[k * fs:(k + 1) * fs]; enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', W, H, GX, GY, do + len(data)); data += enc
    start = 0
    for c in cycles: out_c = struct.pack('<HH', len(c), start); start += len(c); fr += out_c
    out += fr + bytes((0, 255, 0, 0))
    for i in range(255):
        r, g, b, a = pal[i * 4:i * 4 + 4]
        out += bytes((b, g, r, 255 if a >= 250 else max(a, 1)))
    out += b''.join(struct.pack('<H', i) for i in range(n)) + data
    open(path, 'wb').write(out)


# drawings
W, H, GX, GY, a = muck.slick(0); _, _, _, _, b = muck.slick(1)
write_rgba_bam(P('bam', 'ny#smuks.bam'), W, H, GX, GY, [a, b])
W, H, GX, GY, t = muck.tendrils(read_bam(os.path.join(HERE, 'spentaai.bam')))
write_rgba_bam(P('bam', 'ny#smukt.bam'), W, H, GX, GY, [t])
v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
v[0x20] &= ~4                             # drawn at the creature's feet, not raised by its height
v[0x08:0x10] = b'NY#SMUKT'
struct.pack_into('<I', v, 0x18, 1)            # transparent, not blended: the palette alpha
v[0x20] |= 1                                  # looping, for the effect's duration
v[0x78:0x80] = bytes(8)                       # no sound each loop
open(P('vvc', 'ny#smukt.vvc'), 'wb').write(v)

# projectiles: 3 rounds, 4 from level 12, 5 from 15, 6 from 18 (31-34)
PROS = [(1, 3, 'NY#SMUKP', 3031), (12, 4, 'NY#SMKP4', 3032), (15, 5, 'NY#SMKP5', 3033), (18, 6, 'NY#SMKP6', 3034)]
for lv, n, name, num in PROS:
    p = bytearray(open(P('pro', 'ny#scwtp.pro'), 'rb').read())
    p[0x216] = n; struct.pack_into('<H', p, 0x210, 90)
    struct.pack_into('<HH', p, 0x204, 256, 256)                   # 20 ft.
    struct.pack_into('<H', p, 0x200, struct.unpack_from('<H', p, 0x200)[0] | 0x40 | 0x8000)
    struct.pack_into('<HH', p, 0x244, 3, 1)
    p[0x228:0x230] = b'NY#SMUKS'
    open(P('pro', name.lower() + '.pro'), 'wb').write(p)

# spell: Corrupt Water's frame (a point within 40 ft., hostile); one header
# per duration
s = bytearray(open(P('spl', 'ny#scwt.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]
h0 = bytearray(s[ho:ho + 0x28]); base = bytearray(s[:ho])
struct.pack_into('<I', base, 0x34, 4)                            # level 4 (5 before 2026-12-03)
struct.pack_into('<H', h0, 0x12, 4)                              # casting time 4
h0[0x04:0x0c] = b'NY#SMUKB'
h0[0x0c] = 4; struct.pack_into('<H', h0, 0x0e, 40)                # a point within 40 ft.
def eff(op, **kw):
    e = mk_eff(op, du=6, sv=4, sb=-2, **kw); e[0x0d] = 1; return e   # save vs. Death at -2, MR applies
fx = [eff(126, tg=2, p1=0, p2=5),                                 # cannot move (as Entangle)
      eff(0, tg=2, p1=-2),                                        # AC -2
      eff(54, tg=2, p1=-2),                                       # THAC0 -2
      eff(142, tg=2, p2=144),                                     # entangled icon
      eff(215, tg=2, p2=1, res='NY#SMUKT')]                       # the tendrils on it (1: attached, follow it, gone with it)
heads = []
for i, (lv, n, name, num) in enumerate(PROS):
    h = bytearray(h0)
    struct.pack_into('<H', h, 0x10, lv)                          # from caster level lv
    struct.pack_into('<H', h, 0x26, num)
    struct.pack_into('<HH', h, 0x1e, len(fx), i * len(fx))
    heads.append(bytes(h))
eo = ho + 0x28 * len(heads)
struct.pack_into('<IHI', base, 0x64, ho, len(heads), eo)
struct.pack_into('<HH', base, 0x6e, 0, 0)                        # no global effects
base[0x3a:0x42] = b'NY#SMUKC'
open(P('spl', 'ny#smuk.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx) * len(heads))
print('ok')
