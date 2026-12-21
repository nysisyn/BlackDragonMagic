"""Darkness's cloud in the game (2026-12-21): the explosion animation of its
projectiles NY#SDRKP / NY#SDKP5 / 7 / 9, played at each pulse (one a round):
VVC NY#SDRKX (in front of the creatures, 15 fps, not looping, 90 frames = 6 s,
the pulse) of the BAM NY#SDRKX (works/darkness/cloud_real.py). Area flag 0x400:
the explosion animation is a VVC (as Holy Smite's, Glyph of Warding's). The
spread animation (Stinking Cloud's black puffs NY#SDRKS, build_darkness_cloud.py)
cleared (NY#SDRKS used by nothing else).
Usage: build_darkness_vvc.py [mod]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import cloud_real
from rgba_bam import write_rgba_bam
w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0')[:8])

fr = cloud_real.frames()
bam = os.path.join(MOD, 'bam', 'ny#sdrkx.bam')
write_rgba_bam(bam, cloud_real.W, cloud_real.H, cloud_real.GX, cloud_real.GY, [fr])
d = open(bam, 'rb').read()
open(bam, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))

v = bytearray(open(os.path.join(MOD, 'vvc', 'ny#bsph.vvc'), 'rb').read())   # an impact VVC: in front, 15 fps, no loop
w8(v, 0x08, 'NY#SDRKX')
struct.pack_into('<i', v, 0x2c, 1)        # in front of the creatures
struct.pack_into('<I', v, 0x34, 15)
struct.pack_into('<i', v, 0x5c, -1)
open(os.path.join(MOD, 'vvc', 'ny#sdrkx.vvc'), 'wb').write(v)

for name in ('ny#sdrkp', 'ny#sdkp5', 'ny#sdkp7', 'ny#sdkp9'):
    p = bytearray(open(os.path.join(MOD, 'pro', name + '.pro'), 'rb').read())
    struct.pack_into('<I', p, 0x200, struct.unpack_from('<I', p, 0x200)[0] | 0x400)
    w8(p, 0x21c, 'NY#SDRKX'); w8(p, 0x228, '')
    open(os.path.join(MOD, 'pro', name + '.pro'), 'wb').write(p)
print('ok', len(fr), os.path.getsize(bam))
