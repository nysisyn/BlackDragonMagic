"""Noxious Gas (NY#SNOX), level 6, Evocation, 2026-12-03: from the black
dragon's lair action (D&D 5e: a bubble of swamp gas, poisoned), made a
single-target damage spell, acid and poison (poison is a weak damage type:
the acid gets past poison immunity, the poison past acid resistance).
Range 40 ft., one creature, magic resistance applies:
  - the bubble bursts in its face: 1d6 acid and 1d6 poison per 2 levels
    (6d6 + 6d6 at level 12, 10d6 + 10d6 at most), save vs. Breath for half;
  - the vapours cling to it 3 rounds (4 at level 15, 5 at 18): 2d6 poison
    a round, THAC0 -2, poisoned icon; no save.
One header per caster level (1 to 20). Visuals (works/noxious/gas.py): the
bubble swelling under the target and bursting (VVC NY#SNOXP, once), then the
clinging vapours circling it (VVC NY#SNOXV, looping for the duration).
Icons NY#SNOXB / C: the toxic gas, necrotic green (RSI art, works/icons/rsi/
ny#snox_*; ordinary ones by works/restructure/art_icons.py).
Usage: build_noxious_gas.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure')); sys.path.insert(0, HERE)
from iemodel import mk_eff
from rgba_bam import write_rgba_bam
import gas
P = lambda *a: os.path.join(MOD, *a)
ACID, POISON = 0x10000, 0x200000
ROUND = 6

# visuals
write_rgba_bam(P('bam', 'ny#snoxp.bam'), gas.W, gas.H, gas.GX, gas.GY, [gas.burst()])
write_rgba_bam(P('bam', 'ny#snoxv.bam'), gas.W, gas.H, gas.GX, gas.GY, [gas.cling()])
for name, loop in (('NY#SNOXP', False), ('NY#SNOXV', True)):
    v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
    v[0x20] &= ~4                             # drawn at the creature's feet, not raised by its height
    v[0x08:0x10] = name.encode().ljust(8, b'\0')
    struct.pack_into('<I', v, 0x18, 1)                # transparent, not blended: the palette alpha
    if loop: v[0x20] |= 1; v[0x78:0x80] = bytes(8)    # looping, silent
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)

# spell: Corrupt Water's frame, made single-target
s = bytearray(open(P('spl', 'ny#scwt.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]
h0 = bytearray(s[ho:ho + 0x28]); base = bytearray(s[:ho])
struct.pack_into('<I', base, 0x34, 6)                             # level 6
base[0x25] = 6                                                    # Evocation
h0[0x0c] = 1; h0[0x0d] = 1                                        # target: one creature
struct.pack_into('<H', h0, 0x0e, 40)                              # range 40 ft.
struct.pack_into('<H', h0, 0x12, 5)                               # casting time 5
struct.pack_into('<H', h0, 0x26, 1)                               # no projectile
h0[0x04:0x0c] = b'NY#SNOXB'


def eff(op, **kw):
    e = mk_eff(op, tg=2, **kw); e[0x0d] = 1; return e             # magic resistance applies


heads, fx = [], []
for lv in range(1, 21):
    n = max(1, lv // 2); rounds = 3 + (lv >= 15) + (lv >= 18)
    mine = [eff(215, tm=1, p2=1, res='NY#SNOXP'),                                     # the bubble bursts
            eff(12, p2=ACID, dn=n, ds=6, sv=2, sp=0x100),                             # save vs. Breath for half
            eff(12, p2=POISON, dn=n, ds=6, sv=2, sp=0x100),
            eff(215, du=rounds * ROUND, p2=0, res='NY#SNOXV'),                        # the vapours cling
            eff(54, p1=-2, du=rounds * ROUND),                                        # THAC0 -2
            eff(142, p2=6, du=rounds * ROUND)]                                        # poisoned icon
    mine += [eff(12, tm=4, du=r * ROUND, p2=POISON, dn=2, ds=6) for r in range(1, rounds + 1)]
    h = bytearray(h0); struct.pack_into('<H', h, 0x10, lv)
    struct.pack_into('<HH', h, 0x1e, len(mine), len(fx))
    heads.append(bytes(h)); fx += mine
eo = ho + 0x28 * len(heads)
struct.pack_into('<IHI', base, 0x64, ho, len(heads), eo)
struct.pack_into('<HH', base, 0x6e, 0, 0)
base[0x3a:0x42] = b'NY#SNOXC'
open(P('spl', 'ny#snox.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx))
print('ok')
