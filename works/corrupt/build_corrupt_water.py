"""Corrupt Water (NY#SCWT), level 4, Alteration, 2026-12-02: a black rain.
Visual: Ice Storm's (ICESTORM.PRO, BG2:EE, works/corrupt/icestorm.pro: its
explosion effect 3, the falling hail) in black: colour 0x218 = gradient 136
(MPALETTE: dark grey to black, as the wings); 20 ft. (its own size), one
pulse a round, 3 pulses (projectile NY#SCWTP, 29).
Each pulse, every creature in the rain, ally or enemy:
  - its invisibility is washed off (opcode 116; no save, magic resistance
    ignored: the thick, dirty rain reveals it);
  - save vs. Death or poisoned 1 round: 1 HP a second (opcode 25) and the
    poisoned icon; magic resistance applies.
No damage, no potion spoiled (the former Corrupt Water's, dropped).
Visual since 2026-12-03 (no more Ice Storm hail): Stinking Cloud's projectile
(CLOUD.PRO, as the Darkness; Ice Storm's showed the drops one second only),
its puffs NY#SCWTS: over the whole area, for the whole duration, drops fall one by one,
splash and leave oily black-green puddles with ripples that fade (works/
corrupt/drop.py; RGBA quantized, the palette alpha used: EE).
Icons NY#SCWTB / C: the necrotic rain (RSI art, works/icons/rsi/ny#scwt_*;
ordinary ones by works/restructure/art_icons.py).
Usage: build_corrupt_water.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import mk_eff
P = lambda *a: os.path.join(MOD, *a)

# Stinking Cloud's projectile, as the Darkness (2026-12-03, after the test:
# Ice Storm's showed the drops one second only): its puffs scattered in the
# area for the whole duration
p = bytearray(open(P('works', 'pool', 'cloud_bg2ee.pro'), 'rb').read())
p[0x10:0x18] = bytes(8); p[0x104:0x10c] = bytes(8); p[0x238:0x240] = bytes(8)   # no travel animation, no sound
struct.pack_into('<HH', p, 0x204, 256, 256); p[0x216] = 3; struct.pack_into('<H', p, 0x210, 90)
p[0x228:0x230] = b'NY#SCWTS'
open(P('pro', 'ny#scwtp.pro'), 'wb').write(p)

s = bytearray(open(P('spl', 'ny#sdrk.spl'), 'rb').read())      # Darkness: a level 2 Alteration, target a point
ho = struct.unpack_from('<I', s, 0x64)[0]
h = bytearray(s[ho:ho + 0x28])
base = bytearray(s[:ho])
struct.pack_into('<I', base, 0x34, 4)                            # level 4
struct.pack_into('<I', base, 0x18, 0x400)                        # hostile
h[0x0c] = 4; struct.pack_into('<H', h, 0x0e, 40); struct.pack_into('<H', h, 0x10, 1)
struct.pack_into('<H', h, 0x12, 4); struct.pack_into('<H', h, 0x26, 3029)
def eff(op, resist, **kw):
    e = mk_eff(op, **kw); e[0x0d] = resist; return e
fx = [eff(116, 0, tg=2, tm=1),
      eff(25, 1, tg=2, p1=1, p2=0, du=6, sv=4),
      eff(142, 1, tg=2, p2=6, du=6, sv=4)]
struct.pack_into('<HH', h, 0x1e, len(fx), 0)
struct.pack_into('<HI', base, 0x68, 1, ho + 0x28)
for o, v in ((0x3a, 'NY#SCWTC'),): base[o:o + 8] = v.encode().ljust(8, b'\0')
h[0x04:0x0c] = b'NY#SCWTB'
open(P('spl', 'ny#scwt.spl'), 'wb').write(bytes(base) + bytes(h) + b''.join(bytes(e) for e in fx))


def drop_bam(path):
    sys.path.insert(0, HERE)
    import drop
    from PIL import Image
    cyc = [drop.frames(0), drop.frames(1)]
    allf = [f for c in cyc for f in c]
    strip = Image.new('RGBA', (drop.W, drop.H * len(allf)))
    for i, f in enumerate(allf): strip.paste(f, (0, i * drop.H))
    q = strip.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    pal = q.getpalette('RGBA')[:255 * 4]
    alpha = [pal[i * 4 + 3] for i in range(255)]
    idx = bytes(0 if alpha[p] < 8 else p + 1 for p in q.tobytes())
    n = len(allf); fo = 0x18; po = fo + n * 12 + len(cyc) * 4; lo = po + 1024; do = lo + n * 2
    out = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cyc), 0, fo, po, lo)
    fr = bytearray(); data = bytearray(); fs = drop.W * drop.H
    for k in range(n):
        px = idx[k * fs:(k + 1) * fs]; enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', drop.W, drop.H, drop.GX, drop.GY, do + len(data)); data += enc
    out += fr + b''.join(struct.pack('<HH', len(c), sum(len(x) for x in cyc[:i])) for i, c in enumerate(cyc))
    out += bytes((0, 255, 0, 0))
    for i in range(255):
        r, g, b, a = pal[i * 4:i * 4 + 4]
        out += bytes((b, g, r, 255 if a >= 250 else max(a, 1)))
    out += b''.join(struct.pack('<H', i) for i in range(n)) + data
    open(path, 'wb').write(out)


drop_bam(P('bam', 'ny#scwts.bam'))
print('ok')
