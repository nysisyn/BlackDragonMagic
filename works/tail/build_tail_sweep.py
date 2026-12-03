"""Draconic Tail's strike visual (2026-12-04, validated): NY#TTLV, the black
dragon's tail sweeping across the target (tail_sweep.py), replaces SPSDIMPA
in NY#TTLS. VVC from SHACID's: not looping, drawn at the feet (height bit
cleared), transparent (palette alpha), no sound."""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
from tail_sweep import frames, W, H, GX, GY
from rgba_bam import write_rgba_bam
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)

write_rgba_bam(P('bam', 'ny#ttlv.bam'), W, H, GX, GY, [frames()])
v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
v[0x08:0x10] = b'NY#TTLV\0'
struct.pack_into('<I', v, 0x18, 1)                       # transparent
struct.pack_into('<I', v, 0x20, struct.unpack_from('<I', v, 0x20)[0] & ~0x5)   # not looping, at the feet
v[0x78:0x80] = bytes(8)                                  # no sound
open(P('vvc', 'ny#ttlv.vvc'), 'wb').write(v)
s = bytearray(open(P('spl', 'ny#ttls.spl'), 'rb').read())
n = s.count(b'SPSDIMPA'); s = s.replace(b'SPSDIMPA', b'NY#TTLV\0')
open(P('spl', 'ny#ttls.spl'), 'wb').write(s)
print('ok', n)
