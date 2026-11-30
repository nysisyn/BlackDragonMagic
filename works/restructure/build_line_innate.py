"""Black Dragon Breath: Line (NY#BLIN) as an innate ability with a recharge,
given to the kit at level 3 (by the global script, tpa/global.tpa), as the
HLA Final Breath:
  - level 3: 4d4 acid, save vs. Breath for half, recharge 10 rounds;
    every 3 levels: +1d4 and 1 round less, up to level 18 (9d4, 5 rounds);
  - used: removed (opcode 172), spell state LINECD (placeholder 1011) for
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
LINECD = 1011                     # placeholder spell state (tpa/kit.tpa)
STEPS = [(lv, 4 + k, (10 - k) * 6) for k, lv in enumerate(range(3, 19, 3))]   # level, d4, recharge s


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target, p1=0, p2=0, timing=1, dur=0, res='', dice=(0, 0), save=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, 0, dur)
    e[0x12] = 100
    w8(e, 0x14, res)
    struct.pack_into('<IIII', e, 0x1c, dice[0], dice[1], save, 0)
    return bytes(e)


s = bytearray(open(P('spl', 'ny#blin.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]; eo = struct.unpack_from('<I', s, 0x6a)[0]
hd0 = bytearray(s[ho:ho + 0x28])
n, i = struct.unpack_from('<HH', hd0, 0x1e)
keep = []                                    # pause, roar, VVCs, self-protection
for e in range(i, i + n):
    fx = bytes(s[eo + e * 0x30: eo + (e + 1) * 0x30])
    if struct.unpack_from('<H', fx, 0)[0] in (165, 174, 215, 206):
        keep.append(fx)

struct.pack_into('<H', s, 0x1c, 4)           # innate
struct.pack_into('<I', s, 0x34, 1)           # level 1
heads, fx = [], []
for k, (lv, d4, cd) in enumerate(STEPS):
    hd = bytearray(hd0)
    hd[0x02] = 4                             # innate slot
    struct.pack_into('<H', hd, 0x10, 1 if k == 0 else lv)
    struct.pack_into('<H', hd, 0x12, 0)      # casting time
    mine = [eff(172, 1, res='NY#BLIN'),
            eff(328, 1, p2=LINECD, timing=0, dur=cd),
            eff(139, 1, p1=-1, timing=4, dur=cd)] + keep + [
            eff(12, 2, p2=0x10000, timing=0, dice=(d4, 4), save=2)]      # save vs. Breath: half
    struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
    heads.append(bytes(hd)); fx += mine
out = s[:0x64] + s[0x64:ho]
out = bytearray(out) + b''.join(heads)
struct.pack_into('<H', out, 0x68, len(heads))
struct.pack_into('<I', out, 0x6a, len(out))
struct.pack_into('<HH', out, 0x6e, 0, 0)
out += b''.join(fx)
open(P('spl', 'ny#blin.spl'), 'wb').write(out)

g = bytearray(open(P('spl', 'ny#hfing.spl'), 'rb').read())   # the giver: opcode 171
g = g.replace(b'NY#HFINC', b'NY#BLINC').replace(b'NY#HFIN\0', b'NY#BLIN\0')
open(P('spl', 'ny#bling.spl'), 'wb').write(g)
print('ok', STEPS)
