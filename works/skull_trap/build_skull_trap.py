"""Skull Trap (NY#BTRP), its look (2026-12-11, validated): burst.py.
  - projectile NY#BTRP: the game's skull (SKLT, its shadow SHSKULL, as
    Skull Trap's TRAPSKUL.PRO) instead of the breaths' orb NY#BORBT;
  - its explosion: BAM NY#BTRPX (the acid burst over the 20 ft.), as the
    explosion animation (0x21c) instead of the breaths' SPBDIMSP; no spread
    animation (0x228, the breaths' puffs SPBDRAE2, cleared);
  - the spell: the Ball's black puffs (opcode 148 NY#BBALK on each creature
    hit) removed.
Patches pro/ny#btrp.pro and spl/ny#btrp.spl in place (after works/
restructure/build_breaths.py). Usage: build_skull_trap.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
from PIL import Image
from rgba_bam import write_rgba_bam
import burst
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


write_rgba_bam(P('bam', 'ny#btrpx.bam'), burst.W, burst.H, burst.CX, burst.CY,
               [[Image.fromarray(f, 'RGBA') for f in burst.burst()]])
p = bytearray(open(P('pro', 'ny#btrp.pro'), 'rb').read())
w8(p, 0x104, 'SKLT'); w8(p, 0x10c, 'SHSKULL')
w8(p, 0x21c, 'NY#BTRPX'); w8(p, 0x228, '')
open(P('pro', 'ny#btrp.pro'), 'wb').write(p)

s = bytearray(open(P('spl', 'ny#btrp.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
eo = struct.unpack_from('<I', s, 0x6a)[0]
heads, fx = [], []
for h in range(nh):
    hd = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28])
    n, i = struct.unpack_from('<HH', hd, 0x1e)
    mine = [bytes(s[eo + k * 0x30: eo + (k + 1) * 0x30]) for k in range(i, i + n)]
    mine = [e for e in mine if not (struct.unpack_from('<H', e, 0)[0] == 148 and e[0x14:0x1c].rstrip(b'\0') == b'NY#BBALK')]
    struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
    heads.append(bytes(hd)); fx += mine
out = bytearray(s[:ho]) + b''.join(heads)
struct.pack_into('<I', out, 0x6a, len(out))
out += b''.join(fx)
open(P('spl', 'ny#btrp.spl'), 'wb').write(out)
print('ok')
