"""Draconic Tail, 2026-12-01 (after build_tail.py):
  - the strike NY#TTLS: save vs. Breath negates it all (damage, the fall, its
    log line): it stands for an attack roll, which a spell cannot make;
    one creature (the nearest enemy, NY#MELEE); damage by level: 1d6, 2d6 at
    10, 3d6 at 15, 4d6 at 20;
  - not while the disciple is invisible: the strike (NY#TTLP, opcode 232)
    now fires on condition 21 CheckSpellState(Myself, TAILON) (state 1020,
    special written at install by NY#PLACEHOLDERS), and a second holder
    NY#TTLQ (condition 20 HPPercentLT(Myself,102): each round, target
    Myself) casts NY#TTLC on him: if he is not invisible (opcode 326,
    SPLPROT row 22: no STATE_INVISIBLE / STATE_IMPROVEDINVISIBILITY bit),
    NY#TTLN sets TAILON for 7 seconds (removing itself first). Invisible:
    TAILON runs out within a round, the tail stays still.
  - NY#TTALE casts NY#TTLQ too.
Usage: build_tail_v2.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from iemodel import mk_eff
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
TAILON, NOTINV = 1020, 2022
STEPS = [(1, 1), (10, 2), (15, 3), (20, 4)]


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

# the strike
base, heads = read(P('spl', 'ny#ttls.spl'))
hb0, el0 = heads[0]
new = []
for lvl, dice in STEPS:
    hb = bytearray(hb0); struct.pack_into('<H', hb, 0x10, lvl)
    el = []
    for e in el0:
        e = bytearray(e)
        struct.pack_into('<I', e, 0x24, 2)                       # save vs. Breath negates
        if op(e) == 12: struct.pack_into('<II', e, 0x1c, dice, 6)
        el.append(e)
    new.append((hb, el))
write(P('spl', 'ny#ttls.spl'), base, new)

# the strike's holder: on TAILON
base, heads = read(P('spl', 'ny#ttlp.spl'))
e = heads[0][1][0]; assert op(e) == 232
struct.pack_into('<I', e, 0x08, 21); struct.pack_into('<I', e, 0x2c, TAILON)
write(P('spl', 'ny#ttlp.spl'), base, heads)

# the round check: NY#TTLQ (holder, opcode 232 alone), NY#TTLC, NY#TTLN
hb = bytearray(heads[0][0])
def spl(name, effs, target=5):
    h = bytearray(hb); h[0x0c] = target
    write(P('spl', name.lower() + '.spl'), base, [(h, effs)])
q = mk_eff(232, tg=1, p1=0, p2=20, tm=9, res='NY#TTLC'); struct.pack_into('<I', q, 0x2c, 102)
spl('NY#TTLQ', [q])
spl('NY#TTLC', [mk_eff(326, tg=2, tm=1, p2=NOTINV, res='NY#TTLN')], target=1)
n = mk_eff(328, tg=2, p2=TAILON, du=7); struct.pack_into('<I', n, 0x2c, 1)
spl('NY#TTLN', [mk_eff(321, tg=2, tm=1, res='NY#TTLN'), n], target=1)

# NY#TTALE casts NY#TTLQ too
base2, heads2 = read(P('spl', 'ny#ttale.spl'))
el = [e for e in heads2[0][1] if not (op(e) == 146 and bytes(e[0x14:0x1c]).startswith(b'NY#TTLQ'))]
el.append(mk_eff(146, tg=1, tm=1, p2=1, res='NY#TTLQ'))
write(P('spl', 'ny#ttale.spl'), base2, [(heads2[0][0], el)])
print('ok')
