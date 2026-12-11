"""The acid running down a creature (drip.py), 2026-12-11, validated:
BAM / VVC NY#BDRP (VVC header from NY#BLHT, drawn over the creature:
0x2c = 1, in front of the creature, as the game's SPAURAFF), put on the Black Dragon Bite's hit by
tpa/breath.tpa (NY#ACID_SPLASH on NY#BBI<level>.ITM) instead of SHACID.
Usage: build_drip.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
from PIL import Image
from rgba_bam import write_rgba_bam
import drip as D
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
write_rgba_bam(P('bam', 'ny#bdrp.bam'), D.DW, D.DH, D.DX, D.DY, [[Image.fromarray(f) for f in D.drip(side=0)]])
v = bytearray(open(P('vvc', 'ny#blht.vvc'), 'rb').read())
v[0x08:0x10] = b'NY#BDRP\0'; struct.pack_into('<i', v, 0x2c, 1)   # 0x2c: 1 drawn in front of the creature, -1 behind (as the game's SPAURAFF / SPAURAFB)
open(P('vvc', 'ny#bdrp.vvc'), 'wb').write(v)
print('ok')
