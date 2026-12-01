"""Meta-Breath: Pool (NY#BPOL), level 9, replaces the Bolt: the disciple
breathes a pool of acid on the ground (the former Black Dragon Pooling
Breath of branch main, its animation), bigger and stronger.
  - projectile NY#BPOLP (22): Stinking Cloud's CLOUD.PRO (1 turn, the spell
    applied again to the creatures in the area about once per round),
    15 ft. radius (as Incendiary Cloud; 20 ft. before); spread NY#BPOLD = the former pool's acid puddles (Grease's
    GREASED, NY#PBRD) recoloured in the breaths' yellow; travelling: Acid
    Spit's yellow blob NY#BSPTM; explosion colour 67 (the breaths')
  - each pulse: 6d6 acid, save vs. Breath for half (special 0x100); allies
    hit, not the disciple (immune to the spell for 1 turn, opcode 206, after
    the pause and the roar so they come only once); magic resistance applies
  - icons NY#BPOLB / C from the RSI art works/icons/rsi/ny#bpol_*
Sources in works/pool (main's NY#PBRD / NY#PBRT, BG2EE CLOUD.PRO).
Usage: build_pool.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, P('works', 'restructure'))
from rain_yellow import recolour


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target=1, p1=0, p2=0, timing=0, dur=0, res='', dice=(0, 0), save=0, special=0, resist=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, resist, dur)
    e[0x12] = 100; w8(e, 0x14, res)
    struct.pack_into('<IIIII', e, 0x1c, dice[0], dice[1], save, 0, special)
    return bytes(e)


# the puddles in the breaths' yellow
recolour(P('works', 'pool', 'ny#pbrd_main.bam'), P('bam', 'ny#bpold.bam'),
         lambda h, s, v: 30 <= h <= 150 and s > 0.08, lambda s, v: (58 / 360, min(0.8, s * 1.05), min(1, v * 1.5)))

# the projectile
p = bytearray(open(P('works', 'pool', 'cloud_bg2ee.pro'), 'rb').read())
w8(p, 0x104, 'NY#BSPTM')            # travelling: the yellow acid blob
p[0x100] = 0x88                     # its own colours
p[0x11c:0x12b] = b'\0' * 15
struct.pack_into('<HH', p, 0x204, 192, 192)   # 15 ft., as Incendiary Cloud
p[0x218] = 67
w8(p, 0x228, 'NY#BPOLD')            # the puddles instead of the cloud
open(P('pro', 'ny#bpolp.pro'), 'wb').write(p)

# the spell: the Cloud's frame (Meta-Breath, level 6), one header
s = bytearray(open(P('spl', 'ny#bcld.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]
w8(s, 0x3a, 'NY#BPOLC'); struct.pack_into('<I', s, 0x34, 9)
h = bytearray(s[ho:ho + 0x28]); w8(h, 0x04, 'NY#BPOLB')
struct.pack_into('<HH', h, 0x10, 1, 9)             # level 1, casting time 9
struct.pack_into('<H', h, 0x26, 3022)
fx = [eff(165, dur=1),                              # the pause while he breathes
      eff(174, timing=1, res='NY#BROAR'),
      eff(206, p1=-1, dur=60, res='NY#BPOL'),       # the disciple not hit
      eff(12, target=2, p2=0x10000, dice=(6, 6), save=2, special=0x100, resist=1)]
struct.pack_into('<HH', h, 0x1e, len(fx), 0)
out = bytearray(s[:ho]) + h
struct.pack_into('<H', out, 0x68, 1); struct.pack_into('<I', out, 0x6a, len(out))
open(P('spl', 'ny#bpol.spl'), 'wb').write(bytes(out) + b''.join(fx))
print('ok')
