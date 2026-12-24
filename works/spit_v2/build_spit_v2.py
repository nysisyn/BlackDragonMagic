"""Meta-Breath: Spit, second look (2026-12-24):
  - NY#BSPTM: the jet of stream.py instead of the round glob;
  - NY#BSPM, the spray at the mouth: same drops, on a larger canvas (its drops
    were cut by a straight edge, 130 px from the mouth).
Both recoloured to the line breath's yellow (recolor_yellow/recolor.py).
Usage: build_spit_v2.py [out dir, default the mod's bam/]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
for p in ('spit_real', 'restructure', 'recolor_yellow'): sys.path.insert(0, os.path.join(HERE, '..', p))
sys.path.insert(0, HERE)
from PIL import Image
import spit, stream
from rgba_bam import write_rgba_bam
from recolor import recolor
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MOD, 'bam')
spit.MW, spit.MX, spit.MH = 420, 210, 300


def save(name, W, H, X, Y, cycles):
    path = os.path.join(OUT, name)
    write_rgba_bam(path, W, H, X, Y, cycles)
    d = open(path, 'rb').read(); open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
    recolor(path); print(name, os.path.getsize(path))


save('ny#bsptm.bam', spit.GW, spit.GH, spit.GX, spit.GY, [[Image.fromarray(f, 'RGBA') for f in stream.stream(d)] for d in range(9)])
# (the spray at the mouth, NY#BSPM, was dropped the same day: no longer built)
