"""Corrupt Water (NY#SCWT), level 5 (4 until 2026-12-03, swapped with Grasping Muck), Alteration, 2026-12-02: a black rain.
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
# area for the whole duration. Since 2026-12-03 (2nd), a very large storm
# around the caster: 448 (35 ft., the engine's largest useful area), only
# enemies (area flag bit 6); 3 rounds, 4 at level 12, 5 at 16, 6 at 20.
PROS = [(1, 3, 'NY#SCWTP', 3029), (12, 4, 'NY#SCWP4', 3035), (16, 5, 'NY#SCWP5', 3036), (20, 6, 'NY#SCWP6', 3037)]
for lv, n, name, num in PROS:
    p = bytearray(open(P('works', 'pool', 'cloud_bg2ee.pro'), 'rb').read())
    p[0x10:0x18] = bytes(8); p[0x104:0x10c] = bytes(8); p[0x238:0x240] = bytes(8)   # no travel animation, no sound
    struct.pack_into('<HH', p, 0x204, 448, 448); p[0x216] = n; struct.pack_into('<H', p, 0x210, 90)
    struct.pack_into('<H', p, 0x200, struct.unpack_from('<H', p, 0x200)[0] | 0x40)    # only enemies
    p[0x228:0x230] = b'NY#SCWTS'
    open(P('pro', name.lower() + '.pro'), 'wb').write(p)

s = bytearray(open(P('spl', 'ny#sdrk.spl'), 'rb').read())      # Darkness: a level 2 Alteration
ho = struct.unpack_from('<I', s, 0x64)[0]
h0 = bytearray(s[ho:ho + 0x28])
base = bytearray(s[:ho])
struct.pack_into('<I', base, 0x34, 5)                            # level 5 (4 before 2026-12-03)
struct.pack_into('<I', base, 0x18, 0x400)                        # hostile
h0[0x0c] = 5; struct.pack_into('<H', h0, 0x0e, 0)                # around the caster
struct.pack_into('<H', h0, 0x12, 5)                              # casting time 5
h0[0x04:0x0c] = b'NY#SCWTB'
def eff(op, resist, **kw):
    e = mk_eff(op, **kw); e[0x0d] = resist; return e
fx = [eff(116, 0, tg=2, tm=1),                                  # invisibility washed off, no save
      eff(101, 0, tg=2, p2=20, du=12),                          # soaked: cannot become invisible (this round and the next)
      eff(275, 0, tg=2, p1=-100, du=12),                        # nor hide in shadows
      eff(25, 1, tg=2, p1=1, p2=0, du=6, sv=4),                 # save vs. Death or poisoned 1 round
      eff(142, 1, tg=2, p2=6, du=6, sv=4)]
heads = []
for i, (lv, n, name, num) in enumerate(PROS):
    h = bytearray(h0); struct.pack_into('<H', h, 0x10, lv); struct.pack_into('<H', h, 0x26, num)
    struct.pack_into('<HH', h, 0x1e, len(fx), i * len(fx)); heads.append(bytes(h))
struct.pack_into('<IHI', base, 0x64, ho, len(heads), ho + 0x28 * len(heads))
struct.pack_into('<HH', base, 0x6e, 0, 0)
base[0x3a:0x42] = b'NY#SCWTC'
open(P('spl', 'ny#scwt.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx) * len(heads))

def drop_bam(path):
    sys.path.insert(0, HERE)
    import drop
    from PIL import Image
    cyc = [drop.shower(0), drop.shower(1)]
    allf = [f for c in cyc for f in c]
    strip = Image.new('RGBA', (drop.SW, drop.SH * len(allf)))
    for i, f in enumerate(allf): strip.paste(f, (0, i * drop.SH))
    q = strip.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    pal = q.getpalette('RGBA')[:255 * 4]
    alpha = [pal[i * 4 + 3] for i in range(255)]
    idx = bytes(0 if alpha[p] < 8 else p + 1 for p in q.tobytes())
    n = len(allf); fo = 0x18; po = fo + n * 12 + len(cyc) * 4; lo = po + 1024; do = lo + n * 2
    out = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cyc), 0, fo, po, lo)
    fr = bytearray(); data = bytearray(); fs = drop.SW * drop.SH
    for k in range(n):
        px = idx[k * fs:(k + 1) * fs]; enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', drop.SW, drop.SH, drop.SX, drop.SY, do + len(data)); data += enc
    out += fr + b''.join(struct.pack('<HH', len(c), sum(len(x) for x in cyc[:i])) for i, c in enumerate(cyc))
    out += bytes((0, 255, 0, 0))
    for i in range(255):
        r, g, b, a = pal[i * 4:i * 4 + 4]
        out += bytes((b, g, r, 255 if a >= 250 else max(a, 1)))
    out += b''.join(struct.pack('<H', i) for i in range(n)) + data
    open(path, 'wb').write(out)


drop_bam(P('bam', 'ny#scwts.bam'))
print('ok')
