"""SUPERSEDED 2026-12-12 by build_breath_tiers.py (the three versions of the
breath): kept for the record, do not run (it would rebuild the old breath).
Black Dragon Breath: Line (NY#BLIN) as an innate ability, given to the kit
at level 3 (by the global script, tpa/global.tpa):
  - level 3: 5d4 acid, every 3 levels +2d4, up to level 18 (15d4: the
    original Dragon Disciple's 3d8 to 8d8 in d4, 2026-12-11; before 4d4 to
    9d4); casting time 1 and the disciple paused 2 s (opcode 165), as the
    original's (before: 0 and 1 s); save vs.
    Breath for half; a creature that fails it suffers half the damage again
    the next round (2026-12-11, the Meta-Breaths' rule: opcode 12 delayed
    6 s, ceil(n/2)d4, same save: negated on a success); ignores magic
    resistance;
  - once a day (2026-12-11; before: a recharge of 10 to 5 rounds): the spell
    state LINECD lasts 2340 s, a little less than the 8 hours (2400 s) of a
    rest, so it is back after resting (or after 8 hours); the recharge in
    rounds is the empowered breath's, at Dragon Apotheosis
    (build_breath_apotheosis.py);
  - used: removed (opcode 172), spell state LINECD (placeholder 1009) for
    the recharge, then "Breath Weapon Recharged" over the disciple (opcode
    139, delayed; string set at install); the global script gives it back
    (NY#BLING, opcode 171) to a disciple of level 3+ who has it not and is
    not recharging;
  - kept from the spell: pause, roar, the line VVCs, the disciple not hit.
Usage: build_line_innate.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
LINECD = 1009                     # placeholder spell state (tpa/kit.tpa)
STEPS = [(lv, 5 + 2 * k, 2340) for k, lv in enumerate(range(3, 19, 3))]   # level, d4, recharge s (a rest)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target, p1=0, p2=0, timing=1, dur=0, res='', dice=(0, 0), save=0, special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, 0, dur)
    e[0x12] = 100
    w8(e, 0x14, res)
    struct.pack_into('<IIIII', e, 0x1c, dice[0], dice[1], save, 0, special)
    return bytes(e)


s = bytearray(open(P('spl', 'ny#blin.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]; eo = struct.unpack_from('<I', s, 0x6a)[0]
hd0 = bytearray(s[ho:ho + 0x28])
n, i = struct.unpack_from('<HH', hd0, 0x1e)
keep = []                                    # pause, roar, VVCs, self-protection
for e in range(i, i + n):
    fx = bytes(s[eo + e * 0x30: eo + (e + 1) * 0x30])
    if struct.unpack_from('<H', fx, 0)[0] in (165, 174, 215, 206):
        if struct.unpack_from('<H', fx, 0)[0] == 165:            # paused 2 s
            fx = bytearray(fx); struct.pack_into('<I', fx, 0x0e, 2); fx = bytes(fx)
        keep.append(fx)

struct.pack_into('<H', s, 0x1c, 4)           # innate
struct.pack_into('<I', s, 0x34, 1)           # level 1
heads, fx = [], []
for k, (lv, d4, cd) in enumerate(STEPS):
    hd = bytearray(hd0)
    hd[0x02] = 4                             # innate slot
    struct.pack_into('<H', hd, 0x10, 1 if k == 0 else lv)
    struct.pack_into('<H', hd, 0x12, 1)      # casting time 1
    mine = [eff(172, 1, res='NY#BLIN'),
            eff(328, 1, p2=LINECD, timing=0, dur=cd, special=1),
            eff(139, 1, p1=-1, timing=4, dur=cd)] + keep + [
            eff(12, 2, p2=0x10000, timing=0, dice=(d4, 4), save=2, special=0x100),   # save vs. Breath: half (special 0x100)
            eff(12, 2, p2=0x10000, timing=4, dur=6, dice=((d4 + 1) // 2, 4), save=2)]  # failed: half again next round
    struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
    heads.append(bytes(hd)); fx += mine
out = s[:0x64] + s[0x64:ho]
out = bytearray(out) + b''.join(heads)
struct.pack_into('<H', out, 0x68, len(heads))
struct.pack_into('<I', out, 0x6a, len(out))
struct.pack_into('<HH', out, 0x6e, 0, 0)
out += b''.join(fx)
open(P('spl', 'ny#blin.spl'), 'wb').write(out)

# the giver NY#BLING (opcode 171 NY#BLIN) is stored as it is in spl/
print('ok', STEPS)
