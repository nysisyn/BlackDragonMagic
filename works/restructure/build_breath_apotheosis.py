"""SUPERSEDED 2026-12-12 by build_breath_tiers.py (the three versions of the
breath): kept for the record, do not run (it would rebuild the old breath).
Breath Weapon at Dragon Apotheosis (2026-12-01): NY#BLI2. Since
2026-12-11 the same line as NY#BLIN (30 ft., projectile NY#BLIL, VVCs
NY#BLIK / NY#BLIG): only its recharge differs (before: twice as long and
twice as wide, projectile NY#BLIL2, the line at 200% NY#BLK2 / NY#BLG2;
NY#BLIL2 is still built, unused). Half the damage again the next round on a failed save:
inherited from NY#BLIN since 2026-12-11 (before, its own). Its recharge: 5
rounds (2026-12-11: the spell state LINECD and the message after 30 s; the
normal breath is once a day). Otherwise as NY#BLIN (works/restructure/
build_line_innate.py).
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
# (the VVCs NY#BLK2 / NY#BLG2 on the 200% BAMs: removed 2026-12-11)

# the spell
s = bytearray(open(P('spl', 'ny#blin.spl'), 'rb').read())
ho, nh, eo = struct.unpack_from('<IHI', s, 0x64)
heads, fx = [], []
op = lambda e: struct.unpack_from('<H', e, 0)[0]
for h in range(nh):
    hb = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28]); n, i = struct.unpack_from('<HH', hb, 0x1e)
    # same range and line as NY#BLIN (2026-12-11: no more 60 ft. nor 3025)
    el = []
    for k in range(i, i + n):
        e = bytearray(s[eo + k * 0x30: eo + (k + 1) * 0x30])
        if op(e) in (172, 206) and r8(e, 0x14) == 'NY#BLIN': w8(e, 0x14, 'NY#BLI2')
        el.append(e)
        if op(e) in (328, 139):                   # the recharge: 5 rounds
            struct.pack_into('<I', e, 0x0e, 30)
    struct.pack_into('<HH', hb, 0x1e, len(el), len(fx)); heads.append(bytes(hb)); fx += el
base = bytearray(s[:ho]); struct.pack_into('<I', base, 0x6a, ho + len(heads) * 0x28)
open(P('spl', 'ny#bli2.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx))

# the giver
g = bytearray(open(P('spl', 'ny#bling.spl'), 'rb').read())
eo = struct.unpack_from('<I', g, 0x6a)[0]; w8(g, eo + 0x14, 'NY#BLI2')
open(P('spl', 'ny#bli2g.spl'), 'wb').write(g)
print('ok')
