"""Plant Growth (NY#SPLG), level 3, Alteration, 2026-12-02: roots burst
around the caster, 20 ft., for 1 turn (Entangle's ENTANG2.PRO, works/pool/
entang2_bg2ee.pro: centred on the caster, 10 pulses, one a round; darker:
colour 0x218 = gradient 54, a dark swamp green, instead of 65). Each pulse,
every creature in the roots, ally or enemy, the caster too: movement 50%
(opcode 126, type 2) for 7 seconds, renewed while it stays (opcode 321
first); no save, no damage, magic resistance ignored (it is the ground).
Swamp Stride makes the disciple immune (opcode 206 NY#SPLG, tpa/
transformations.tpa). Icons NY#SPLGB / C (RSI art, works/icons/rsi/
ny#splg_*; ordinary ones by works/restructure/art_icons.py).
Usage: build_plant_growth.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import mk_eff
P = lambda *a: os.path.join(MOD, *a)

p = bytearray(open(P('works', 'pool', 'entang2_bg2ee.pro'), 'rb').read())
p[0x218] = 54; p[0x216] = 10; struct.pack_into('<H', p, 0x210, 90)
open(P('pro', 'ny#splgp.pro'), 'wb').write(p)

s = bytearray(open(P('spl', 'ny#sdrk.spl'), 'rb').read())      # a level 2 Alteration (Darkness)
ho = struct.unpack_from('<I', s, 0x64)[0]
h = bytearray(s[ho:ho + 0x28]); base = bytearray(s[:ho])
struct.pack_into('<I', base, 0x34, 3); struct.pack_into('<I', base, 0x18, 0x400)
base[0x3a:0x42] = b'NY#SPLGC'; h[0x04:0x0c] = b'NY#SPLGB'
h[0x0c] = 5; struct.pack_into('<H', h, 0x0e, 0); struct.pack_into('<H', h, 0x10, 1)
struct.pack_into('<H', h, 0x12, 3); struct.pack_into('<H', h, 0x26, 3030)
def eff(op, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 0; return e
fx = [eff(321, tg=2, tm=1, res='NY#SPLG'), eff(126, tg=2, p1=50, p2=2, du=7)]
struct.pack_into('<HH', h, 0x1e, len(fx), 0)
struct.pack_into('<HI', base, 0x68, 1, ho + 0x28)
open(P('spl', 'ny#splg.spl'), 'wb').write(bytes(base) + bytes(h) + b''.join(bytes(e) for e in fx))
print('ok')
