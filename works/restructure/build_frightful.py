"""Frightful Presence, Draconic Transformation of level 8 (code FPR), from the
former transformation on branch draconic-transformations, same rules:
  - the transformation gives the innate ability NY#TFPON (opcode 171);
  - NY#TFPON turns the aura on: every round (opcode 272, EFF NY#TFPAE ->
    opcode 146) the disciple casts NY#TFPAU at his level, plus a portrait
    icon (NY#TFPRD, STATDESC row set at install); it swaps itself for
    NY#TFPOF, which turns the aura off (opcode 321 NY#TFPON) and swaps back;
  - NY#TFPAU (50 headers, header L at level L), 20 ft. around the disciple
    (projectile NY#TFPP, 21: Darkness' burst, 15 ft. = 192 px since 2026-12-03,
    20 ft. before, 10 ft. before 2026-12-01); never while he is invisible (NY#TFPAC): enemies only (SPLPROT
    row 20, EA < 200), only those of a lower level (row 21, LEVEL >= the
    parameter: immune); opcode 318, not 324, since 2026-12-03: 324 wrote
    "Unaffected by effects from" every round, save vs. Spell or panic for 2 rounds; then 24 hours
    of immunity (opcode 206), saved or not (wanted so, 2026-12-01).
Files: NY#TFPR (the spell learned), NY#TFPRE (its effects: once, spell state
FPR = placeholder 1012 / SPLPROT 2012), NY#TFPON, NY#TFPOF, NY#TFPAU,
NY#TFPAE (EFF), NY#TFPP (PRO). Icons NY#TFPRB / C (art: works/icons/rsi/
ny#tfpr_*), portrait icon NY#TFPRD (the art reduced to 13 px).
Usage: build_frightful.py [mod]
"""
import os, struct, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
STATE, PROT = 1012, 2012
NOT_ENEMY, LEVEL_GE, INVISIBLE = 2020, 2021, 2023
PRO = 3021
ROUND, DAY = 6, 7200


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target=1, p1=0, p2=0, timing=1, resist=0, dur=0, res='', save=0, special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, resist, dur)
    e[0x12] = 100; w8(e, 0x14, res)
    struct.pack_into('<I', e, 0x24, save)
    struct.pack_into('<I', e, 0x2c, special)
    return bytes(e)


def spl(path, heads, typ=4, icon='', icon_b=''):
    """heads: [(level, effects)]; frame of NY#TSWSE (innate, on himself)"""
    base = open(P('spl', 'ny#tswse.spl'), 'rb').read()
    s = bytearray(base[:0x72]); w8(s, 0x3a, icon)
    struct.pack_into('<H', s, 0x1c, typ)
    ho0 = struct.unpack_from('<I', base, 0x64)[0]; h0 = base[ho0:ho0 + 0x28]
    hs, fx = [], []
    for lv, mine, pro in heads:
        h = bytearray(h0); w8(h, 0x04, icon_b)
        struct.pack_into('<H', h, 0x10, lv); struct.pack_into('<H', h, 0x26, pro)
        struct.pack_into('<HH', h, 0x1e, len(mine), len(fx))
        hs.append(bytes(h)); fx += mine
    struct.pack_into('<I', s, 0x64, 0x72); struct.pack_into('<H', s, 0x68, len(hs))
    struct.pack_into('<I', s, 0x6a, 0x72 + 0x28 * len(hs)); struct.pack_into('<HH', s, 0x6e, 0, 0)
    open(path, 'wb').write(bytes(s) + b''.join(hs) + b''.join(fx))


# the aura's area: Darkness' burst (no visuals), 15 ft.
p = bytearray(open(P('pro', 'ny#sdrkp.pro'), 'rb').read())
struct.pack_into('<HH', p, 0x204, 192, 192)       # 15 ft. (10 ft. before 2026-12-01, 20 ft. until 2026-12-03)
struct.pack_into('<H', p, 0x200, struct.unpack_from('<H', p, 0x200)[0] | 0x40)   # enemies only (2026-12-03)
# no visuals, no sound: Darkness' projectile became its cloud of black clouds
# (2026-12-03: the aura showed a black cloud following the disciple)
p[0x18:0x20] = bytes(8)                           # impact sound
p[0x216] = 1                                      # one pulse; explosion fields kept as in Darkness
                                                  # (0 at 0x217 is the fireball's explosion!)
p[0x21c:0x224] = bytes(8); p[0x228:0x230] = bytes(8); p[0x230:0x238] = bytes(8)   # centre, spread, ring
struct.pack_into('<I', p, 0x240, 0)               # extended area flags
open(P('pro', 'ny#tfpp.pro'), 'wb').write(p)

# the aura's effect, header L for a disciple of level L
spl(P('spl', 'ny#tfpau.spl'), [(lv, [
    eff(318, target=2, timing=0, dur=1, p2=NOT_ENEMY, res='NY#TFPAU'),            # not an enemy (318: no message)
    eff(318, target=2, timing=0, dur=1, p1=lv, p2=LEVEL_GE, res='NY#TFPAU'),      # level >= his (318: no message)
    eff(24, target=2, timing=0, dur=2 * ROUND, resist=1, save=1),                 # panic, save vs. Spell
    eff(206, target=2, timing=0, dur=DAY, p1=-1, res='NY#TFPAU'),                 # 24 hours of immunity
], PRO) for lv in range(1, 51)])

# every round, NY#TFPAC on the disciple: nothing while he is invisible (SPLPROT
# row 23), else he casts the aura (opcode 146, at his level) (2026-12-03)
spl(P('spl', 'ny#tfpac.spl'), [(1, [
    eff(318, timing=0, dur=1, p2=INVISIBLE, res='NY#TFPAC'),   # invisible: nothing
    eff(146, p2=1, res='NY#TFPAU'),                            # the aura
], 1)])

# every round: the EFF casts NY#TFPAC (opcode 146, at the caster's level)
e = bytearray(open(P('works', 'acidosis_bg2ee', 'spwi403d.eff'), 'rb').read())
struct.pack_into('<IIIiIII', e, 0x10, 146, 1, 0, 0, 1, 1, 0)   # opcode, target, power, p1, p2, timing, duration
w8(e, 0x30, 'NY#TFPAC')
open(P('eff', 'ny#tfpae.eff'), 'wb').write(e)

# on / off, swapping themselves
spl(P('spl', 'ny#tfpon.spl'), [(1, [
    eff(272, p1=ROUND, p2=3, res='NY#TFPAE'),         # the aura, every round
    eff(142, p2=0),                                   # portrait icon: STATDESC row set at install
    eff(172, res='NY#TFPON'),
    eff(171, res='NY#TFPOF'),
], 1)], icon='NY#TFPRC', icon_b='NY#TFPRB')
spl(P('spl', 'ny#tfpof.spl'), [(1, [
    eff(321, res='NY#TFPON'),                         # the aura and its icon off
    eff(172, res='NY#TFPOF'),
    eff(171, res='NY#TFPON'),
], 1)], icon='NY#TFPRC', icon_b='NY#TFPRB')
for f in ('ny#tfpon.spl', 'ny#tfpof.spl'):            # innate abilities: ability location 4
    s = bytearray(open(P('spl', f), 'rb').read())
    struct.pack_into('<H', s, 0x72 + 0x02, 4); struct.pack_into('<H', s, 0x72 + 0x12, 1 if 'on' in f else 0)
    open(P('spl', f), 'wb').write(s)

# the transformation: Swamp Stride's frame, level 8
s = bytearray(open(P('spl', 'ny#tsws.spl'), 'rb').read())
struct.pack_into('<I', s, 0x34, 8)
ho = struct.unpack_from('<I', s, 0x64)[0]
w8(s, 0x3a, 'NY#TFPRC'); w8(s, ho + 4, 'NY#TFPRB')
open(P('spl', 'ny#tfpr.spl'), 'wb').write(s)
sw = open(P('spl', 'ny#tswse.spl'), 'rb').read()
eo = struct.unpack_from('<I', sw, 0x6a)[0]; hoe = struct.unpack_from('<I', sw, 0x64)[0]
fx = [eff(324, timing=0, dur=1, p2=PROT, res='NY#TFPRE'), eff(328, timing=9, p2=STATE, special=1),
      eff(171, timing=1, res='NY#TFPON')]
t = bytearray(sw[:eo]); struct.pack_into('<HH', t, hoe + 0x1e, len(fx), 0)
open(P('spl', 'ny#tfpre.spl'), 'wb').write(bytes(t) + b''.join(fx))

# portrait icon: the art at 13 px, opaque pixels only
from build_heritage import write_icon
art = Image.open(P('works', 'icons', 'rsi', 'ny#tfpr_C_80.png')).convert('RGBA')
art = art.crop(art.getchannel('A').getbbox()); art.thumbnail((13, 13), Image.LANCZOS)
art.putalpha(art.getchannel('A').point(lambda v: 255 if v >= 100 else 0))
pd = Image.new('RGBA', (13, 13)); pd.alpha_composite(art, ((13 - art.width) // 2, (13 - art.height) // 2))
pd.save(P('works', 'icons', 'ny#tfprd.png')); write_icon(P('bam', 'ny#tfprd.bam'), pd)
print('ok')
