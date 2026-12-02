"""Darkness's black clouds: NY#SDRKS, Stinking Cloud's SPCLOUDS (BG2:EE
PATCH26.BIF, works/darkness/spclouds_bg2ee.bam) in black: every palette
colour (but index 0, the transparent green) turned to a dark grey of the same
lightness / 4 with a slight blue, its alpha raised by 40% (EE palette alpha;
0 = opaque, kept). Frames, cycles, centres unchanged.
Usage: build_darkness_cloud.py [mod]
"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
d = bytearray(open(os.path.join(HERE, 'spclouds_bg2ee.bam'), 'rb').read())
if d[:4] == b'BAMC': d = bytearray(zlib.decompress(d[12:]))
po = struct.unpack_from('<I', d, 0x10)[0]
for i in range(1, 256):
    b, g, r, a = d[po + 4 * i: po + 4 * i + 4]
    lum = (0.3 * r + 0.59 * g + 0.11 * b) / 4
    nr, ng, nb = int(lum * 0.9), int(lum * 0.95), int(min(255, lum * 1.15))
    na = a if a == 0 else min(255, int(a * 1.4))
    d[po + 4 * i: po + 4 * i + 4] = bytes((nb, ng, nr, na))
open(os.path.join(MOD, 'bam', 'ny#sdrks.bam'), 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9))
print('ok')

# --- 2. the cloud and the spell --------------------------------------------
"""A cloud of black clouds cast at a point within 30 ft., 15 ft. radius,
one pulse a round (CLOUD.PRO, works/pool/cloud_bg2ee.pro: spread animation
NY#SDRKS, no travel animation, no sound): 3 rounds, 5 at level 6, 7 at 11,
9 at 16 (projectiles NY#SDRKP / NY#SDKP5 / NY#SDKP7 / NY#SDKP9, 0, 26-28).
Each pulse, every creature inside, ally or enemy, the caster too: invisible
(opcode 20, type 1: unseen from outside, not broken by acting) and blinded
(opcode 74: sees nothing outside) for 7 seconds, renewed while it stays
(opcode 321 first: no pile-up); magic resistance ignored (a darkness, not a
spell on the creature). Blindsense makes the disciple immune to the
blindness.
"""
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import mk_eff
cloud = bytearray(open(os.path.join(MOD, 'works', 'pool', 'cloud_bg2ee.pro'), 'rb').read())
w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0')[:8])
for name, rep in (('ny#sdrkp', 3), ('ny#sdkp5', 5), ('ny#sdkp7', 7), ('ny#sdkp9', 9)):
    p = bytearray(cloud)
    struct.pack_into('<HH', p, 0x204, 192, 192); struct.pack_into('<H', p, 0x210, 90); p[0x216] = rep
    w8(p, 0x104, ''); w8(p, 0x228, 'NY#SDRKS'); w8(p, 0x238, ''); w8(p, 0x10, '')
    open(os.path.join(MOD, 'pro', name + '.pro'), 'wb').write(p)

s = bytearray(open(os.path.join(MOD, 'spl', 'ny#sdrk.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]
h0 = bytearray(s[ho:ho + 0x28])
def eff(op, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 0; return e
fx = [eff(321, tg=2, tm=1, res='NY#SDRK'), eff(20, tg=2, p2=1, du=7), eff(74, tg=2, du=7)]
heads = []
for i, (lvl, pro) in enumerate(((1, 3000), (6, 3026), (11, 3027), (16, 3028))):
    h = bytearray(h0); h[0x0c] = 4; struct.pack_into('<H', h, 0x0e, 30); struct.pack_into('<H', h, 0x10, lvl)
    struct.pack_into('<H', h, 0x26, pro); struct.pack_into('<HH', h, 0x1e, 3, 3 * i); heads.append(bytes(h))
base = bytearray(s[:ho]); struct.pack_into('<HI', base, 0x68, 4, ho + 4 * 0x28)
open(os.path.join(MOD, 'spl', 'ny#sdrk.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx) * 4)
print('spell ok')
