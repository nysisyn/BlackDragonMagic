"""2026-12-01: the transformations reordered.
  - Draconic Might (code AMS, the former Acid Mastery's slot: its spell
    state AMS 1014 / SPLPROT 2014 and its files NY#TAMS / NY#TAMSE), level 3:
    +2 Strength, +1 Constitution, permanent; doubled at level 15 (+4 / +2):
      NY#TAMSE header 1 (levels 1-15): +2 / +1; header 16+: +4 / +2 (learned
      after level 15: everything at once);
      NY#KM15 (the level 15 marker, applied once by the global script, after
      the transformations): if he has AMS (opcode 326, row 2014), NY#TAMS2
      +2 / +1 more. Learned at level 15 exactly: header 1, then the marker.
  - Acidosis (ACD) level 7 (5 at first, then 7 with Dragon Wings at 5): + acid damage +20% (opcode 332, type 4) in
    NY#TACDE, besides the 1d2 splash.
  - Draconic Tail (TAL) level 4 (tpa/transformations.tpa, ny_t_level).
Usage: build_might.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from iemodel import mk_eff
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)


def read(path):
    s = bytearray(open(path, 'rb').read())
    ho, nh, eo = struct.unpack_from('<IHI', s, 0x64)
    heads = []
    for h in range(nh):
        hb = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28]); n, i = struct.unpack_from('<HH', hb, 0x1e)
        heads.append((hb, [bytearray(s[eo + k * 0x30: eo + (k + 1) * 0x30]) for k in range(i, i + n)]))
    return bytearray(s[:0x72]), heads


def write(path, base, heads):
    base = bytearray(base); ho = 0x72; out_h = bytearray(); fx = []
    for hb, el in heads:
        hb = bytearray(hb); struct.pack_into('<HH', hb, 0x1e, len(el), len(fx)); out_h += hb; fx += el
    struct.pack_into('<IHIHH', base, 0x64, ho, len(heads), ho + len(out_h), 0, 0)
    open(path, 'wb').write(bytes(base) + bytes(out_h) + b''.join(bytes(e) for e in fx))


op = lambda e: struct.unpack_from('<H', e, 0)[0]
stats = lambda s, c: [mk_eff(44, tg=1, p1=s, tm=9), mk_eff(10, tg=1, p1=c, tm=9)]   # STR, CON

# Draconic Might
base, heads = read(P('spl', 'ny#tamse.spl'))
hb, el = heads[0]
guard = [e for e in el if op(e) in (324, 328)]                   # once, the state AMS
h1 = bytearray(hb); struct.pack_into('<H', h1, 0x10, 1)
h2 = bytearray(hb); struct.pack_into('<H', h2, 0x10, 16)
write(P('spl', 'ny#tamse.spl'), base, [(h1, guard + stats(2, 1)), (h2, guard + stats(4, 2))])
write(P('spl', 'ny#tams2.spl'), base, [(bytearray(hb), stats(2, 1))])
base, heads = read(P('spl', 'ny#tams.spl'))
struct.pack_into('<I', base, 0x34, 2)               # level 2 (3 at first; swapped with Swamp Stride)
write(P('spl', 'ny#tams.spl'), base, heads)

# the level 15 marker
base, heads = read(P('spl', 'ny#km15.spl'))
hb, el = heads[0]
el = [e for e in el if not (op(e) == 326 and bytes(e[0x14:0x1c]).startswith(b'NY#TAMS2'))]
el.append(mk_eff(326, tg=1, tm=1, p2=2014, res='NY#TAMS2'))
write(P('spl', 'ny#km15.spl'), base, [(hb, el)])

# Acidosis: acid damage +20%
base, heads = read(P('spl', 'ny#tacde.spl'))
hb, el = heads[0]
el = [e for e in el if op(e) != 332] + [mk_eff(332, tg=1, p1=20, p2=4, tm=9)]
write(P('spl', 'ny#tacde.spl'), base, [(hb, el)])
for f, lv in (('ny#tacd.spl', 7), ('ny#ttal.spl', 4), ('ny#twng.spl', 5), ('ny#tbls.spl', 6), ('ny#tsws.spl', 3)):
    base, heads = read(P('spl', f)); struct.pack_into('<I', base, 0x34, lv); write(P('spl', f), base, heads)
print('ok')
