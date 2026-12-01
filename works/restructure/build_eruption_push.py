"""Meta-Breath: Eruption (2026-12-01): the later half damage dropped, a push
added instead. A creature that fails a save vs. Breath is pushed back from
the disciple, about 10 ft. (3 m); allies too.
  - spl/ny#beru.spl: in every header, the later damage (opcode 12, timing 4)
    removed; opcode 148 NY#BERUP (cast at the disciple's point) added before
    his self-protection (opcode 206 NY#BERU would block it, as the Cone's
    black puffs);
  - spl/ny#berup.spl: the push. Its own spell, not starting with SP: opcode
    235 (Wing Buffet) zeroes its speed on any magic resistance when the
    spell's name starts with SP (IESDP), and the Eruption is renamed SPWI8xx
    by ADD_SPELL. Projectile NY#BERU (3013, 20 ft. around the disciple), the
    disciple not pushed (opcode 206 NY#BERUP first). Opcode 235: speed
    SPEED, away from the source (2), DUR seconds; save vs. Breath negates;
    magic resistance applies.
SPEED / DUR to tune in game (Wing Buffet: 30 for 2 s).
Usage: build_eruption_push.py [mod]
"""
import os, struct, sys
sys.path.insert(0, os.path.dirname(__file__))
from iemodel import mk_eff
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..')
P = lambda *a: os.path.join(MOD, *a)
SPEED, DUR = 20, 1
w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0'))


def read(path):
    s = bytearray(open(path, 'rb').read())
    ho, nh, eo = struct.unpack_from('<IHI', s, 0x64)
    heads = []
    for h in range(nh):
        hb = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28]); n, i = struct.unpack_from('<HH', hb, 0x1e)
        heads.append((hb, [bytearray(s[eo + k * 0x30: eo + (k + 1) * 0x30]) for k in range(i, i + n)]))
    return s[:0x72], heads


def write(path, base, heads):
    base = bytearray(base); ho = 0x72; out_h = bytearray(); fx = []
    for hb, el in heads:
        hb = bytearray(hb); struct.pack_into('<HH', hb, 0x1e, len(el), len(fx)); out_h += hb; fx += el
    struct.pack_into('<IHIHH', base, 0x64, ho, len(heads), ho + len(out_h), 0, 0)
    open(path, 'wb').write(bytes(base) + bytes(out_h) + b''.join(bytes(e) for e in fx))


op = lambda e: struct.unpack_from('<H', e, 0)[0]

# the push
base, heads = read(P('spl', 'ny#beruk.spl'))          # an innate sub-spell, target self
hb = bytearray(heads[0][0]); struct.pack_into('<H', hb, 0x26, 3013)   # NY#BERU's area
push = mk_eff(235, tg=2, p1=SPEED, p2=2, du=DUR, sv=2); push[0x0d] = 1
write(P('spl', 'ny#berup.spl'), base, [(hb, [mk_eff(206, tg=1, p1=-1, du=2, res='NY#BERUP'), push])])

# the Eruption
base, heads = read(P('spl', 'ny#beru.spl'))
new = []
for hb, el in heads:
    el = [e for e in el if not (op(e) == 12 and e[0x0c] == 4) and not (op(e) == 148 and bytes(e[0x14:0x1c]).startswith(b'NY#BERUP'))]
    k = next(i for i, e in enumerate(el) if op(e) == 206)
    el.insert(k, mk_eff(148, tg=1, tm=1, p2=1, res='NY#BERUP'))
    new.append((hb, el))
write(P('spl', 'ny#beru.spl'), base, new)
print('ok')
