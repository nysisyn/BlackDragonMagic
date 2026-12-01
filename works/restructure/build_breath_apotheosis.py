"""Breath Weapon at Dragon Apotheosis (2026-12-01): NY#BLI2, the Line twice
as long (range 60 ft.) and twice as wide (projectile NY#BLIL2, 25: 160 px on
either side), its line of explosions at 200% (NY#BLK2 / NY#BLG2, BAMs scaled
by scale_bam.py), and a creature that fails its save vs. Breath suffers half
the damage again the next round (opcode 12 delayed 6 s, ceil(n/2)d4, same
save: negated on a success). Otherwise as NY#BLIN (works/restructure/
build_line_innate.py): same recharge, same spell state LINECD, same message.
NY#BLI2G gives it (opcode 171); the global script gives NY#BLI2G instead of
NY#BLING once the disciple has Dragon Apotheosis (state APO); NY#TAPOE
removes NY#BLIN.
Usage: build_breath_apotheosis.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from iemodel import mk_eff
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0'))
r8 = lambda b, o: bytes(b[o:o + 8]).split(b'\0')[0].decode('latin1')

# projectile: twice as wide
b = bytearray(open(P('pro', 'ny#blil.pro'), 'rb').read())
struct.pack_into('<H', b, 0x2a, 2 * struct.unpack_from('<H', b, 0x2a)[0])
open(P('pro', 'ny#blil2.pro'), 'wb').write(b)
# VVCs on the 200% BAMs
for a, c in (('ny#blik', 'NY#BLK2'), ('ny#blig', 'NY#BLG2')):
    v = bytearray(open(P('vvc', a + '.vvc'), 'rb').read())
    for o in (0x08, 0x60):
        if r8(v, o).upper() == a.upper(): w8(v, o, c)
    open(P('vvc', c.lower() + '.vvc'), 'wb').write(v)

# the spell
s = bytearray(open(P('spl', 'ny#blin.spl'), 'rb').read())
ho, nh, eo = struct.unpack_from('<IHI', s, 0x64)
heads, fx = [], []
op = lambda e: struct.unpack_from('<H', e, 0)[0]
for h in range(nh):
    hb = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28]); n, i = struct.unpack_from('<HH', hb, 0x1e)
    struct.pack_into('<H', hb, 0x0e, 60); struct.pack_into('<H', hb, 0x26, 3025)
    el = []
    for k in range(i, i + n):
        e = bytearray(s[eo + k * 0x30: eo + (k + 1) * 0x30])
        if op(e) in (172, 206) and r8(e, 0x14) == 'NY#BLIN': w8(e, 0x14, 'NY#BLI2')
        if op(e) == 215 and r8(e, 0x14) == 'NY#BLIK': w8(e, 0x14, 'NY#BLK2')
        if op(e) == 215 and r8(e, 0x14) == 'NY#BLIG': w8(e, 0x14, 'NY#BLG2')
        el.append(e)
        if op(e) == 12 and e[0x0c] == 0:
            dn = struct.unpack_from('<I', e, 0x1c)[0]
            el.append(mk_eff(12, tg=2, p2=0x10000, tm=4, du=6, dn=(dn + 1) // 2, ds=4, sv=2))
    struct.pack_into('<HH', hb, 0x1e, len(el), len(fx)); heads.append(bytes(hb)); fx += el
base = bytearray(s[:ho]); struct.pack_into('<I', base, 0x6a, ho + len(heads) * 0x28)
open(P('spl', 'ny#bli2.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx))

# the giver
g = bytearray(open(P('spl', 'ny#bling.spl'), 'rb').read())
eo = struct.unpack_from('<I', g, 0x6a)[0]; w8(g, eo + 0x14, 'NY#BLI2')
open(P('spl', 'ny#bli2g.spl'), 'wb').write(g)
print('ok')
