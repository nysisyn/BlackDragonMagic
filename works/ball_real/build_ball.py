"""Breath Ball (NY#BBAL), its look (2026-12-11, validated): ball.py.
  - projectile NY#BBAL: travel BAM NY#BBALO = the slow smoking sphere of
    acid, 9 orientations (0x133 granularity 9), 12 frames looping, its own
    shadow (as Acid Reflux's: 0x100 not a light source only);
  - its explosion: BAM NY#BBALX = Skull Trap's burst at the ball's height,
    smokier (works/skull_trap/burst.py), as the explosion animation (0x21c);
    the breaths' SPBDIMSP / SPBDRAE2 removed;
  - on each creature hit: VVC NY#BBALC (acid over it, running down, smoking;
    VVC header as NY#BLHT's), put on the damage by tpa/breath.tpa
    (NY#ACID_SPLASH) instead of SHACID;
  - the spell: the black puffs (opcode 148 NY#BBALK) removed.
Usage: build_ball.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
sys.path.insert(0, os.path.join(HERE, '..', 'skull_trap'))
from PIL import Image
from rgba_bam import write_rgba_bam
import ball, burst
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


write_rgba_bam(P('bam', 'ny#bbalo.bam'), ball.OW, ball.OH, ball.OX, ball.OY,
               [[Image.fromarray(f, 'RGBA') for f in ball.orb(d)] for d in range(9)])
write_rgba_bam(P('bam', 'ny#bbalc.bam'), ball.CW, ball.CH_, ball.CX, ball.CY,
               [[Image.fromarray(f, 'RGBA') for f in ball.coat()]])
burst.Z0 = ball.OZ / burst.PZF
write_rgba_bam(P('bam', 'ny#bbalx.bam'), burst.W, burst.H, burst.CX, burst.CY,
               [[Image.fromarray(f, 'RGBA') for f in burst.burst(smoky=True, swell=False)]])   # 2026-12-11: no fumes, no swelling ball
v = bytearray(open(P('vvc', 'ny#blht.vvc'), 'rb').read()); w8(v, 0x08, 'NY#BBALC')
open(P('vvc', 'ny#bbalc.vvc'), 'wb').write(v)

p = bytearray(open(P('pro', 'ny#bbal.pro'), 'rb').read())
struct.pack_into('<I', p, 0x100, 0x08)
w8(p, 0x104, 'NY#BBALO'); w8(p, 0x10c, '')
p[0x133] = 9
w8(p, 0x21c, 'NY#BBALX'); w8(p, 0x228, '')
open(P('pro', 'ny#bbal.pro'), 'wb').write(p)

s = bytearray(open(P('spl', 'ny#bbal.spl'), 'rb').read())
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
open(P('spl', 'ny#bbal.spl'), 'wb').write(out)
print('ok')
