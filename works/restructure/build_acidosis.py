"""Acidosis (NY#SACD), level 2, Alteration, reserved to the kit: the disciple's
blood turns to acid.
  - cast on himself (casting time 9), 1 turn per level (headers 1 to 20);
  - he suffers 15% of his maximum hit points as acid damage (opcode 12,
    percentage mode; his acid resistance reduces it);
  - for the duration, any creature that hits him in melee is splashed (as
    the game's Fire Shield, BG2EE SPWI403: EFF NY#SACDE, opcode 232 "hit by"
    -> NY#SACDH cast on the attacker): 1d2 acid, THAC0 -3 for 3 rounds, not
    cumulative (NY#SACDH removes its own former effects first, opcode 321);
  - recast: the former Acidosis removed first (opcode 321 NY#SACD, remapped
    to the spell's SPWI name at install, tpa/global.tpa);
  - only melee attackers: NY#SACDH flies on NY#MELEE (projectile 20, the
    game's RANGE10 widened to 102 px, about 12 ft.: long weapons and large
    creatures included), as the former Acidosis (branch main);
  - portrait icon NY#SACDP (the former Acidosis' NY#ACDSD: IWD:EE's Beltyn's
    Burning Blood drop in acid yellow), STATDESC row added at install;
  - icons NY#SACDC / NY#SACDB from the RSI art (works/icons/rsi/ny#sacd_*).
Sources in works/acidosis_bg2ee (BG2EE SPWI403, SPWI403D, SPWI115, RANGE10).
Usage: build_acidosis.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
SRC = lambda n: P('works', 'acidosis_bg2ee', n)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target, p1=0, p2=0, timing=1, resist=0, dur=0, res='', dice=(0, 0), save=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, resist, dur)
    e[0x12] = 100
    w8(e, 0x14, res)
    struct.pack_into('<IIII', e, 0x1c, dice[0], dice[1], save, 0)
    return bytes(e)


def spell(src, heads_fx, icon_c, icon_b):
    """heads_fx: [(level, effects)]; the header of src as the model"""
    s = bytearray(open(src, 'rb').read())
    w8(s, 0x3a, icon_c)
    ho = struct.unpack_from('<I', s, 0x64)[0]
    hd0 = bytearray(s[ho:ho + 0x28])
    heads, fx = [], []
    for lv, mine in heads_fx:
        hd = bytearray(hd0)
        w8(hd, 0x04, icon_b)
        struct.pack_into('<H', hd, 0x10, lv)
        struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
        heads.append(bytes(hd)); fx += mine
    out = bytearray(s[:ho]) + b''.join(heads)
    struct.pack_into('<H', out, 0x68, len(heads))
    struct.pack_into('<I', out, 0x6a, len(out))
    struct.pack_into('<HH', out, 0x6e, 0, 0)
    return out + b''.join(fx)


# the main spell: Fire Shield's frame, Shocking Grasp's school (Alteration)
shock = open(SRC('shock.spl'), 'rb').read()
heads = []
for lv in range(1, 21):
    d = lv * 60                                                      # 1 turn per level
    heads.append((lv, [
        eff(321, 1, res='NY#SACD'),                                   # no stacking
        eff(12, 1, p1=15, p2=0x10003, timing=1),                      # 15% of max HP, acid
        eff(177, 1, p2=2, timing=0, resist=3, dur=d, res='NY#SACDE'),  # the splash
        eff(142, 1, timing=0, resist=3, dur=d),                       # portrait icon NY#SACDP: STATDESC row set at install
        eff(174, 1, res='NY#BROAR'),
    ]))
main = spell(SRC('spwi403.spl'), heads, 'NY#SACDC', 'NY#SACDB')
main[0x1e:0x22] = shock[0x1e:0x22]          # exclusion: as Alteration
main[0x25] = shock[0x25]                     # school: Alteration
struct.pack_into('<I', main, 0x34, 2)        # level 2
for h in range(20):                          # casting time 9
    struct.pack_into('<H', main, struct.unpack_from('<I', main, 0x64)[0] + h * 0x28 + 0x12, 9)
open(P('spl', 'ny#sacd.spl'), 'wb').write(main)

# the splash on the attacker: Fire Shield's (SPWI403D: projectile, range)
hit = spell(SRC('spwi403d.spl'), [(1, [
    eff(321, 2, res='NY#SACDH'),                                      # THAC0 not cumulative
    eff(12, 2, p2=0x10000, dice=(1, 2)),                              # 1d2 acid
    eff(54, 2, p1=-3, timing=0, dur=18),                              # THAC0 -3, 3 rounds
    eff(215, 2, res='SHACID'),                                        # Melf's acid on it
])], 'NY#SACDC', 'NY#SACDB')
ho = struct.unpack_from('<I', hit, 0x64)[0]
struct.pack_into('<H', hit, ho + 0x26, 3020)    # NY#MELEE: only melee attackers are reached
open(P('spl', 'ny#sacdh.spl'), 'wb').write(hit)

e = bytearray(open(SRC('spwi403d.eff'), 'rb').read())   # opcode 232: hit by -> cast on the attacker
w8(e, 0x30, 'NY#SACDH')
open(P('eff', 'ny#sacde.eff'), 'wb').write(e)

from build_spit import icons
icons('sacd')
print('ok')
