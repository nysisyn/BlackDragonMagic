"""NY#BLHT (2026-12-11, validated): the acid splash on a creature hit by the
Breath Weapon (acid_hit.py), BAM + VVC (from SHACID's: not looping, drawn at
the feet, transparent, no sound). Added by tpa/breath.tpa (NY#ACID_SPLASH)."""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', '..', 'restructure'))
from acid_hit import frames, W, H, GX, GY
from rgba_bam import write_rgba_bam
from PIL import Image
MOD = os.path.join(HERE, '..', '..', '..'); P = lambda *a: os.path.join(MOD, *a)
write_rgba_bam(P('bam', 'ny#blht.bam'), W, H, GX, GY, [[Image.fromarray(f, 'RGBA') for f in frames()]])
v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
v[0x08:0x10] = b'NY#BLHT\0'
struct.pack_into('<I', v, 0x18, 1)
struct.pack_into('<I', v, 0x20, struct.unpack_from('<I', v, 0x20)[0] & ~0x5)
v[0x78:0x80] = bytes(8)
open(P('vvc', 'ny#blht.vvc'), 'wb').write(v)
print('ok')
