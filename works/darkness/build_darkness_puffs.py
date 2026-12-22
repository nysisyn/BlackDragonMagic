"""Darkness's clouds in the game, remade (2026-12-21, after the test of the
single cloud): back to a spread animation, which the engine plays without a
break for the whole duration (the explosion VVC NY#SDRKX played once and
stood still), with puffs drawn as the thick cloud (works/darkness/puffs.py):
BAM NY#SDRKS (instead of Stinking Cloud's puffs in black, build_darkness_
cloud.py's first part), projectiles NY#SDRKP / NY#SDKP5 / 7 / 9: spread
animation NY#SDRKS again, no explosion animation, area flag 0x400 off.
Usage: build_darkness_puffs.py [mod]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import puffs
from rgba_bam import write_rgba_bam
w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0')[:8])

bam = os.path.join(MOD, 'bam', 'ny#sdrks.bam')
write_rgba_bam(bam, puffs.W, puffs.H, puffs.GX, puffs.GY, puffs.cycles())
d = open(bam, 'rb').read()
open(bam, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
for name in ('ny#sdrkp', 'ny#sdkp5', 'ny#sdkp7', 'ny#sdkp9'):
    p = bytearray(open(os.path.join(MOD, 'pro', name + '.pro'), 'rb').read())
    struct.pack_into('<I', p, 0x200, struct.unpack_from('<I', p, 0x200)[0] & ~0x400)
    w8(p, 0x21c, ''); w8(p, 0x228, 'NY#SDRKS')
    struct.pack_into('<HH', p, 0x204, 128, 128)       # "15 ft.": the game's own scale, 256 = "30 ft." (2026-12-22)
    open(os.path.join(MOD, 'pro', name + '.pro'), 'wb').write(p)
print('ok', os.path.getsize(bam))
