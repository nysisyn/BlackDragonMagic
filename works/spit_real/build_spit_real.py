"""Acid Reflux (NY#BSPT), realistic look (2026-12-11, validated): spit.py.
  - projectile NY#BSPT: travel BAM NY#BSPTM = the glob and its chain of
    drops, 9 orientations (0x133 face target granularity 9), 8 frames
    looping; own colours (0x100: not a light source only);
  - NY#BSPM: the spray at the mouth, VVC on the caster facing the target (as
    the Breath Weapon's NY#BLIK: its VVC header), 14 frames;
  - NY#BSPH: the hit on the target (VVC as NY#BLHT's), 16 frames, replaces
    SHACID at the hit; the burning rounds keep SHACID (tpa/breath.tpa).
Patches pro/ny#bspt.pro and spl/ny#bspt.spl in place (run after
works/restructure/build_spit.py, which writes them from the game's files).
Usage: build_spit_real.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
from PIL import Image
from rgba_bam import write_rgba_bam
import spit
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


# the BAMs
write_rgba_bam(P('bam', 'ny#bsptm.bam'), spit.GW, spit.GH, spit.GX, spit.GY,
               [[Image.fromarray(f, 'RGBA') for f in spit.glob(d)] for d in range(9)])
write_rgba_bam(P('bam', 'ny#bspm.bam'), spit.MW, spit.MH, spit.MX, spit.MY,
               [[Image.fromarray(f, 'RGBA') for f in spit.mouth(d)] for d in range(9)])
write_rgba_bam(P('bam', 'ny#bsph.bam'), spit.SW, spit.SH_, spit.SX, spit.SY,
               [[Image.fromarray(f, 'RGBA') for f in spit.splash()]])
# the VVCs
v = bytearray(open(P('vvc', 'ny#blik.vvc'), 'rb').read()); w8(v, 0x08, 'NY#BSPM')
open(P('vvc', 'ny#bspm.vvc'), 'wb').write(v)
v = bytearray(open(P('vvc', 'ny#blht.vvc'), 'rb').read()); w8(v, 0x08, 'NY#BSPH')
open(P('vvc', 'ny#bsph.vvc'), 'wb').write(v)
# the projectile
p = bytearray(open(P('pro', 'ny#bspt.pro'), 'rb').read())
struct.pack_into('<I', p, 0x100, 0x08)
w8(p, 0x104, 'NY#BSPTM')
p[0x133] = 9
open(P('pro', 'ny#bspt.pro'), 'wb').write(p)
# the Breath Weapon's NY#BLIK effect, the template of the spray's
b_ = open(P('spl', 'ny#blin.spl'), 'rb').read()
_ho, _eo = struct.unpack_from('<I', b_, 0x64)[0], struct.unpack_from('<I', b_, 0x6a)[0]
_n, _i = struct.unpack_from('<HH', b_, _ho + 0x1e)
BLIK = next(b_[_eo + k * 0x30:_eo + (k + 1) * 0x30] for k in range(_i, _i + _n)
            if b_[_eo + k * 0x30 + 0x14:_eo + k * 0x30 + 0x1c].rstrip(b'\0') == b'NY#BLIK')
# the spell: NY#BSPH at the hit instead of SHACID, NY#BSPM on the caster
s = bytearray(open(P('spl', 'ny#bspt.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
eo = struct.unpack_from('<I', s, 0x6a)[0]
fx = [bytearray(s[eo + i * 0x30: eo + (i + 1) * 0x30]) for i in range((len(s) - eo) // 0x30)]
heads, out_fx = [], []
for h in range(nh):
    hd = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28])
    n, i = struct.unpack_from('<HH', hd, 0x1e)
    mine = [bytearray(e) for e in fx[i:i + n] if not (struct.unpack_from('<H', e, 0)[0] == 215 and e[0x14:0x1c].rstrip(b'\0').upper() == b'NY#BSPM')]
    for e in mine:
        if struct.unpack_from('<H', e, 0)[0] == 215 and e[0x14:0x1c].rstrip(b'\0').upper() == b'SHACID' and e[0x0c] == 1:
            w8(e, 0x14, 'NY#BSPH')
    m = bytearray(BLIK)                                  # the spray, on the caster (as the breath's)
    w8(m, 0x14, 'NY#BSPM')
    mine.insert(0, m)
    struct.pack_into('<HH', hd, 0x1e, len(mine), len(out_fx))
    heads.append(bytes(hd)); out_fx += [bytes(e) for e in mine]
out = s[:ho] + b''.join(heads)
struct.pack_into('<I', out, 0x6a, len(out))
out += b''.join(out_fx)
open(P('spl', 'ny#bspt.spl'), 'wb').write(out)
print('ok')
