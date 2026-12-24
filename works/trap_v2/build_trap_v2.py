"""Meta-Breath: Trap, second look (2026-12-24): NY#BTRPX = vortex.py's whirl of acid
(the ground-level streaks of ground.py dropped), recoloured to the line
breath's yellow. The projectile and the spell are unchanged.
Usage: build_trap_v2.py [out bam, default the mod's bam/ny#btrpx.bam]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE)
for p in ('restructure', 'recolor_yellow'): sys.path.insert(0, os.path.join(HERE, '..', p))
from PIL import Image
import vortex as ground
from rgba_bam import write_rgba_bam
from recolor import recolor
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MOD, 'bam', 'ny#btrpx.bam')
write_rgba_bam(out, ground.W, ground.H, ground.CX, ground.CY, [[Image.fromarray(f, 'RGBA') for f in ground.vortex()]])
d = open(out, 'rb').read(); open(out, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
recolor(out); print('ok', os.path.getsize(out))
