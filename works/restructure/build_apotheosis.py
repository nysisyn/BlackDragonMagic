"""2026-12-01, the half-dragon of D&D 3.5:
  - Dragon Apotheosis (APO, level 9), NY#TAPOE: +4 AC, +4 Strength, +2
    Charisma (Constitution removed), immunity to sleep (opcode 39),
    paralysis (109), hold (175, 185) - opcode 101 - and to acid (opcode 27
    +100); NY#BLIN removed (opcode 172): the global script then gives the
    empowered Breath Weapon NY#BLI2 (build_breath_apotheosis.py).
  - the level 20 marker NY#KM20: no more acid resistance (the 100% comes from
    the Apotheosis): 20% at 4, 8, 12, 16 = 80%.
  - Draconic Resilience (AMS, level 3, formerly Draconic Might; files
    NY#TAMS*): +1 Constitution and +1 to every saving throw (opcodes 33-37),
    doubled at level 15 (NY#TAMSE header 16+, NY#KM15 -> NY#TAMS2). No more
    Strength.
Usage: build_apotheosis.py [mod]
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
perm = lambda o, p1=0, p2=0, res='': mk_eff(o, tg=1, p1=p1, p2=p2, tm=9, res=res)

# Apotheosis
base, heads = read(P('spl', 'ny#tapoe.spl'))
hb, el = heads[0]
el = [e for e in el if op(e) in (324, 328)] + [
    perm(0, 4), perm(44, 4), perm(6, 2),
    perm(101, 0, 39), perm(101, 0, 109), perm(101, 0, 175), perm(101, 0, 185),
    perm(27, 100),
    mk_eff(172, tg=1, tm=1, res='NY#BLIN')]
write(P('spl', 'ny#tapoe.spl'), base, [(hb, el)])

# the level 20 marker: no acid resistance
base, heads = read(P('spl', 'ny#km20.spl'))
hb, el = heads[0]
write(P('spl', 'ny#km20.spl'), base, [(hb, [e for e in el if op(e) != 27])])

# Draconic Resilience
saves = lambda n: [perm(o, n) for o in (33, 34, 35, 36, 37)]
base, heads = read(P('spl', 'ny#tamse.spl'))
guard = [e for e in heads[0][1] if op(e) in (324, 328)]
h1, h2 = bytearray(heads[0][0]), bytearray(heads[1][0])
write(P('spl', 'ny#tamse.spl'), base, [(h1, guard + [perm(10, 1)] + saves(1)), (h2, guard + [perm(10, 2)] + saves(2))])
base, heads = read(P('spl', 'ny#tams2.spl'))
write(P('spl', 'ny#tams2.spl'), base, [(heads[0][0], [perm(10, 1)] + saves(1))])
print('ok')
