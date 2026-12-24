"""Meta-Breath: Trap, the crystal (2026-12-24): BAMs NY#BTRPS (crystal.py, 9
frames as SKLT) and NY#BTRPH (its shadow, as SHSKULL); pro/ny#btrp.pro
patched to use them instead of the game's SKLT / SHSKULL.
Usage: build_crystal.py [out dir, default the mod: bam/ and pro/ patched]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
from PIL import Image
import crystal
from kbam import write_kbam as write_rgba_bam
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(MOD, 'bam')


def save(name, W, H, X, Y, cycles):
    path = os.path.join(out, name)
    write_rgba_bam(path, W, H, X, Y, cycles)
    d = open(path, 'rb').read(); open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
    print(name, os.path.getsize(path))


save('ny#btrps.bam', crystal.W, crystal.H, crystal.CX, crystal.CY, [[Image.fromarray(f, 'RGBA') for f in crystal.frames()]])
save('ny#btrph.bam', 16, 10, 8, 5, [[Image.fromarray(crystal.shadow(), 'RGBA')]])
if len(sys.argv) == 1:
    P = os.path.join(MOD, 'pro', 'ny#btrp.pro'); p = bytearray(open(P, 'rb').read())
    p[0x104:0x10c] = b'NY#BTRPS'; p[0x10c:0x114] = b'NY#BTRPH'
    open(P, 'wb').write(p); print('pro patched')
