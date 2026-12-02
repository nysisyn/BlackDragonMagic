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

p = bytearray(open(os.path.join(HERE, 'icestorm.pro'), 'rb').read())
p[0x218] = 136; p[0x216] = 3; struct.pack_into('<H', p, 0x210, 90)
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
print('ok')
