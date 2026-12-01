"""Dragon Wings (WNG, level 7), 2026-12-01: Wing Buffet removed; +4
movement kept; the wings shown on the disciple: an item in the helmet slot
NY#TWNGW, built at install (tpa/transformations.tpa) on the game's wings
item (WINGS01.ITM in BG2:EE, BDWINGS.ITM in SoD / EET, as the former branch
did) for its paperdoll animation and icon. Two innate abilities swap
themselves, as the claws: Spread Wings NY#TWGS (opcode 143, slot 6: the
helmet) and Fold Wings NY#TWGF (opcode 112), so a helmet can be worn
instead. NY#TWNGE gives Spread Wings (opcode 171) instead of Wing Buffet.
Usage: build_wings.py [mod]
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


w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0'))
op = lambda e: struct.unpack_from('<H', e, 0)[0]

base, heads = read(P('spl', 'ny#tcle.spl'))                  # Extend Claws: an innate of the same kind
hb = bytearray(heads[0][0])
w8(base, 0x3a, 'NY#TWNGC'); w8(hb, 0x04, 'NY#TWNGB')
write(P('spl', 'ny#twgs.spl'), base, [(hb, [mk_eff(143, tg=1, tm=1, p1=6, res='NY#TWNGW'),
                                             mk_eff(172, tg=1, tm=1, res='NY#TWGS'), mk_eff(171, tg=1, tm=1, res='NY#TWGF')])])
write(P('spl', 'ny#twgf.spl'), base, [(hb, [mk_eff(112, tg=1, tm=1, res='NY#TWNGW'),
                                             mk_eff(172, tg=1, tm=1, res='NY#TWGF'), mk_eff(171, tg=1, tm=1, res='NY#TWGS')])])

base, heads = read(P('spl', 'ny#twnge.spl'))
h, el = heads[0]
el = [e for e in el if not (op(e) == 171)] + [mk_eff(171, tg=1, tm=1, res='NY#TWGS')]
write(P('spl', 'ny#twnge.spl'), base, [(h, el)])
print('ok')
