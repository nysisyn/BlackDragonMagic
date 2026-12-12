"""Breath Weapon in three versions (2026-12-12), innate abilities, each with
its own line, damage, save and recharge (the power of each version fixed):
  NY#BLIN  version 1, from level 3:  10-ft. line, 4d4 acid, save vs. Breath
           for half, recharge 24 rounds (144 s; 15 rounds until 2026-12-12); VVCs NY#BLKS / NY#BLGS
  NY#BLIM  version 2, from level 10: 20-ft. line, 8d4 acid, save vs. Breath
           at -2 for half, recharge 12 rounds (72 s; 10 rounds before); VVCs NY#BLKM / NY#BLGM
  NY#BLI2  version 3, Dragon Apotheosis (permanent): 30-ft. line, 12d4 acid,
           save vs. Breath at -4 for half, recharge 6 rounds (36 s; 5 rounds before); VVCs
           NY#BLIK / NY#BLIG
Common: casting time 1, the disciple paused 2 s (opcode 165), roar, ignores
magic resistance, the disciple not hit by his own breath (opcode 206). No
more half damage again the next round (removed 2026-12-12). Used: removed
(opcode 172), and given back by itself after the recharge (opcode 171
delayed, 2026-12-12), spell state LINECD for the recharge (1 s longer),
"Breath Weapon Recharged"
after it, floating over the disciple (opcode 330, string set at install;
until 2026-12-12 opcode 139, in the message log). The global script (tpa/
global.tpa) gives the version the disciple is entitled to only when he does
not know it at all and is not recharging (first time, level 10, Dragon
Apotheosis, a death during the recharge): until 2026-12-12 it gave the
breath back after each recharge, seeing it spent while it was being cast
and giving it again at once. The givers: NY#BLING
(-> NY#BLIN), NY#BLIMG (removes NY#BLIN, -> NY#BLIM), NY#BLI2G (removes
NY#BLIN and NY#BLIM, -> NY#BLI2).
Before (2026-12-11): NY#BLIN once a day, 5d4 to 15d4, and NY#BLI2 the same
recharging in 5 rounds (build_line_innate.py, build_breath_apotheosis.py,
superseded); Recover Breath (NY#BRCV) removed the same day.
The template is the current NY#BLI2 (its pause, roar, VVCs, protection).
Usage: build_breath_tiers.py [mod]"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
LINECD = 1009                     # placeholder spell state (tpa/kit.tpa)
# resource, range ft, d4, save bonus, recharge s, black VVC, glow VVC
TIERS = [('NY#BLIN', 10, 4, 0, 144, 'NY#BLKS', 'NY#BLGS'),
         ('NY#BLIM', 20, 8, -2, 72, 'NY#BLKM', 'NY#BLGM'),
         ('NY#BLI2', 30, 12, -4, 36, 'NY#BLIK', 'NY#BLIG')]
w8 = lambda b, o, s: b.__setitem__(slice(o, o + 8), s.encode().ljust(8, b'\0'))
r8 = lambda b, o: bytes(b[o:o + 8]).split(b'\0')[0].decode('latin1')
op = lambda e: struct.unpack_from('<H', e, 0)[0]


def eff(opc, target, p1=0, p2=0, timing=1, dur=0, res='', dice=(0, 0), save=0, bonus=0, special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, opc, target, 0, p1, p2, timing, 0, dur)
    e[0x12] = 100
    w8(e, 0x14, res)
    struct.pack_into('<IIIiI', e, 0x1c, dice[0], dice[1], save, bonus, special)
    return bytes(e)


tpl = bytearray(open(P('spl', 'ny#bli2.spl'), 'rb').read())
ho, nh, eo = struct.unpack_from('<IHI', tpl, 0x64)
hd0 = bytearray(tpl[ho:ho + 0x28])
n, i = struct.unpack_from('<HH', hd0, 0x1e)
tfx = [bytearray(tpl[eo + k * 0x30: eo + (k + 1) * 0x30]) for k in range(i, i + n)]
pause = next(e for e in tfx if op(e) == 165)
roar = next(e for e in tfx if op(e) == 174)
vvck = next(e for e in tfx if op(e) == 215 and r8(e, 0x14) == 'NY#BLIK')
vvcg = next(e for e in tfx if op(e) == 215 and r8(e, 0x14) == 'NY#BLIG')
prot = next(e for e in tfx if op(e) == 206)

for res, rng, d4, bonus, cd, vk, vg in TIERS:
    hd = bytearray(hd0)
    struct.pack_into('<H', hd, 0x0e, rng)        # range: the line's length
    struct.pack_into('<H', hd, 0x10, 1)          # one header, the power fixed
    struct.pack_into('<H', hd, 0x12, 1)          # casting time 1
    k_, g_, p_ = bytearray(vvck), bytearray(vvcg), bytearray(prot)
    w8(k_, 0x14, vk); w8(g_, 0x14, vg); w8(p_, 0x14, res)
    fx = [eff(172, 1, res=res),
          eff(328, 1, p2=LINECD, timing=0, dur=cd + 1, special=1),   # 1 s longer than the delayed give
          eff(171, 1, timing=4, dur=cd, res=res),                   # the breath gives itself back (2026-12-12)
          eff(330, 1, p1=-1, p2=0, timing=4, dur=cd),   # floating text over the disciple (2026-12-12; was opcode 139, the log)
          bytes(pause), bytes(roar), bytes(k_), bytes(g_), bytes(p_),
          eff(12, 2, p2=0x10000, timing=0, dice=(d4, 4), save=2, bonus=bonus, special=0x100)]  # save vs. Breath: half
    struct.pack_into('<HH', hd, 0x1e, len(fx), 0)
    out = bytearray(tpl[:ho])
    struct.pack_into('<H', out, 0x68, 1)
    struct.pack_into('<I', out, 0x6a, ho + 0x28)
    out += hd + b''.join(fx)
    open(P('spl', res.lower() + '.spl'), 'wb').write(out)

# the givers: remove the lower versions, give this one
g = bytearray(open(P('spl', 'ny#bling.spl'), 'rb').read())
gho, gnh, geo = struct.unpack_from('<IHI', g, 0x64)
gfx = bytearray(g[geo:geo + 0x30])
# Each giver first removes its own version too (2026-12-12): the global script
# can see the charge spent while the breath is being cast, before the breath
# sets its recharge state, and give it again; without that removal the
# disciple got a second copy, still charged, when the breath removed the first.
for giver, removed, given in (('NY#BLING', ['NY#BLIM', 'NY#BLIN'], 'NY#BLIN'),   # NY#BLIM: a level drained below 10
                              ('NY#BLIMG', ['NY#BLIN', 'NY#BLIM'], 'NY#BLIM'),
                              ('NY#BLI2G', ['NY#BLIN', 'NY#BLIM', 'NY#BLI2'], 'NY#BLI2')):
    fx = []
    for r in removed:
        e = bytearray(gfx); struct.pack_into('<H', e, 0, 172); w8(e, 0x14, r); fx.append(bytes(e))
    e = bytearray(gfx); struct.pack_into('<H', e, 0, 171); w8(e, 0x14, given); fx.append(bytes(e))
    out = bytearray(g[:geo])
    struct.pack_into('<HH', out, gho + 0x1e, len(fx), 0)
    out += b''.join(fx)
    open(P('spl', giver.lower() + '.spl'), 'wb').write(out)

# the VVCs of the shorter lines, from the 30-ft. ones
for src, dst, bam in (('ny#blik', 'ny#blks', 'NY#BLKS'), ('ny#blig', 'ny#blgs', 'NY#BLGS'),
                      ('ny#blik', 'ny#blkm', 'NY#BLKM'), ('ny#blig', 'ny#blgm', 'NY#BLGM')):
    v = bytearray(open(P('vvc', src + '.vvc'), 'rb').read())
    w8(v, 0x08, bam)
    open(P('vvc', dst + '.vvc'), 'wb').write(v)
print('ok', [t[:5] for t in TIERS])
