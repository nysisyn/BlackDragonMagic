"""Eruption (NY#BERU), its look (2026-12-11, validated): eruption.py, the
acid wave rolling out to 20 ft. around the disciple.
  - BAMs NY#BERUB (back: the far half of the wave and the ground) and
    NY#BERUF (front, the fumes); VVCs from NY#BLHT's header, NY#BERUB drawn
    behind the creatures (0x2c = -1, as the game's SPAURAFB), NY#BERUF in
    front of them (0x2c = 1, as SPAURAFF);
  - the spell: they replace the swirl NY#BERUS / NY#BERUD (opcode 215 on the
    disciple), 3 s.
Usage: build_eruption.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
from PIL import Image
from rgba_bam import write_rgba_bam
import eruption as E
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
r8 = lambda b, o: bytes(b[o:o + 8]).split(b'\0')[0].decode('latin1').upper()


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


back, front = E.eruption()
write_rgba_bam(P('bam', 'ny#berub.bam'), E.W, E.H, E.CX, E.CY, [[Image.fromarray(f) for f in back]])
write_rgba_bam(P('bam', 'ny#beruf.bam'), E.W, E.H, E.CX, E.CY, [[Image.fromarray(f) for f in front]])
for name, bg in (('NY#BERUB', -1), ('NY#BERUF', 1)):   # 0x2c: -1 behind the creatures, 1 in front (SPAURAFB / SPAURAFF)
    v = bytearray(open(P('vvc', 'ny#blht.vvc'), 'rb').read())
    w8(v, 0x08, name); struct.pack_into('<i', v, 0x2c, bg)
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)

s = bytearray(open(P('spl', 'ny#beru.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
eo = struct.unpack_from('<I', s, 0x6a)[0]
for k in range((len(s) - eo) // 0x30):
    e = eo + k * 0x30
    if struct.unpack_from('<H', s, e)[0] == 215 and r8(s, e + 0x14) in ('NY#BERUS', 'NY#BERUD', 'NY#BERUB', 'NY#BERUF'):
        w8(s, e + 0x14, 'NY#BERUB' if r8(s, e + 0x14) in ('NY#BERUD', 'NY#BERUB') else 'NY#BERUF')
        struct.pack_into('<I', s, e + 0x0e, 3)
open(P('spl', 'ny#beru.spl'), 'wb').write(s)
print('ok')
