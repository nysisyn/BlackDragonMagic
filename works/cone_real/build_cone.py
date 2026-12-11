"""Breath Cone (NY#BCON), its look (2026-12-11, validated): cone.py.
  - on the disciple, facing the target, as the Breath Weapon's line: VVC
    NY#BCOK (black layer, alpha) and NY#BCOG (glowing layer, blended), 9
    orientations mirrored to 16 (built as build_v3.py does the line's; VVC
    headers copied from NY#BLIK / NY#BLIG);
  - the projectile NY#BCON: no more explosion (SPBDIMSP) nor spread
    (SPBDRAE2);
  - the spell: the black puffs (opcode 148 NY#BCONK) replaced by the two
    VVCs (copies of the Breath Weapon's opcode 215 effects);
  - on each creature hit: Breath Ball's VVC NY#BBALC (tpa/breath.tpa).
Usage: build_cone.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'line_breath', 'source'))
import build_v3, cone
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
r8 = lambda b, o: bytes(b[o:o + 8]).split(b'\0')[0].decode('latin1').upper()


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


build_v3.render_layers = cone.render_layers
build_v3.build('/tmp/cone_bam', 1)
os.replace('/tmp/cone_bam/ny#blik.bam', P('bam', 'ny#bcok.bam'))
os.replace('/tmp/cone_bam/ny#blig.bam', P('bam', 'ny#bcog.bam'))
for a, c in (('ny#blik', 'NY#BCOK'), ('ny#blig', 'NY#BCOG')):
    v = bytearray(open(P('vvc', a + '.vvc'), 'rb').read())
    for o in (0x08, 0x60):
        if r8(v, o) == a.upper(): w8(v, o, c)
    open(P('vvc', c.lower() + '.vvc'), 'wb').write(v)

p = bytearray(open(P('pro', 'ny#bcon.pro'), 'rb').read())
w8(p, 0x21c, ''); w8(p, 0x228, '')
open(P('pro', 'ny#bcon.pro'), 'wb').write(p)

b = open(P('spl', 'ny#blin.spl'), 'rb').read()
_ho, _eo = struct.unpack_from('<I', b, 0x64)[0], struct.unpack_from('<I', b, 0x6a)[0]
_n, _i = struct.unpack_from('<HH', b, _ho + 0x1e)
tmpl = {r8(b, _eo + k * 0x30 + 0x14): bytes(b[_eo + k * 0x30:_eo + (k + 1) * 0x30]) for k in range(_i, _i + _n)}
vk = bytearray(tmpl['NY#BLIK']); w8(vk, 0x14, 'NY#BCOK')
vg = bytearray(tmpl['NY#BLIG']); w8(vg, 0x14, 'NY#BCOG')
s = bytearray(open(P('spl', 'ny#bcon.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
eo = struct.unpack_from('<I', s, 0x6a)[0]
heads, fx = [], []
for h in range(nh):
    hd = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28])
    n, i = struct.unpack_from('<HH', hd, 0x1e)
    mine = [bytes(s[eo + k * 0x30: eo + (k + 1) * 0x30]) for k in range(i, i + n)]
    mine = [e for e in mine if not (struct.unpack_from('<H', e, 0)[0] == 148 and r8(e, 0x14) == 'NY#BCONK')
            and not (struct.unpack_from('<H', e, 0)[0] == 215 and r8(e, 0x14) in ('NY#BCOK', 'NY#BCOG'))]
    mine = [bytes(vk), bytes(vg)] + mine
    struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
    heads.append(bytes(hd)); fx += mine
out = bytearray(s[:ho]) + b''.join(heads)
struct.pack_into('<I', out, 0x6a, len(out))
out += b''.join(fx)
open(P('spl', 'ny#bcon.spl'), 'wb').write(out)
print('ok')
