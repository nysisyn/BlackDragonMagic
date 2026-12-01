"""Acidosis, Draconic Transformation of level 4 (code ACD; from the former
transformation on branch draconic-transformations, without its acid
resistance and its health threshold):
  - (the acid damage +20% moved to Acid Mastery, level 5, as +30%)
  - any creature that hits the disciple in melee suffers 1d4 acid (1d2 before 2026-12-01), with
    Melf's acid on it: NY#TACP (permanent, opcode 232 "hit by" -> NY#TACH on
    the attacker, flying on NY#MELEE: melee attackers only), opcode 232 alone
    in its spell. No health threshold (see below).
Files: NY#TACD (the spell learned), NY#TACDE (its effects, casting NY#TACP, as the other
transformations: once, spell state ACD = placeholder 1011 / SPLPROT 2011),
NY#TACH (the splash). Built from Swamp Stride's files.
Usage: build_acidosis_t.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
STATE, PROT = 1011, 2011


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target=1, p1=0, p2=0, timing=9, resist=0, dur=0, res='', dice=(0, 0), special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, resist, dur)
    e[0x12] = 100; w8(e, 0x14, res)
    struct.pack_into('<II', e, 0x1c, *dice)
    struct.pack_into('<I', e, 0x2c, special)
    return bytes(e)


def with_effects(src, fx, icon=None):
    s = bytearray(open(src, 'rb').read())
    ho = struct.unpack_from('<I', s, 0x64)[0]; eo = struct.unpack_from('<I', s, 0x6a)[0]
    if icon:
        w8(s, 0x3a, icon[0]); w8(s, ho + 4, icon[1])
    struct.pack_into('<HH', s, ho + 0x1e, len(fx), 0)
    return bytes(s[:eo]) + b''.join(fx)


# the spell learned: Swamp Stride's, level 4, its own icons
s = bytearray(open(P('spl', 'ny#tsws.spl'), 'rb').read())
struct.pack_into('<I', s, 0x34, 4)
ho = struct.unpack_from('<I', s, 0x64)[0]
w8(s, 0x3a, 'NY#TACDC'); w8(s, ho + 4, 'NY#TACDB')
open(P('spl', 'ny#tacd.spl'), 'wb').write(s)

# its effects
open(P('spl', 'ny#tacde.spl'), 'wb').write(with_effects(P('spl', 'ny#tswse.spl'), [
    eff(324, p2=PROT, timing=0, dur=1, res='NY#TACDE'),    # once
    eff(328, p2=STATE, special=1),                          # special 1: SPLSTATE.IDS
    eff(146, p2=1, timing=1, res='NY#TACP'),                # the health watch
]))
# the shield, permanent: hit by (melee: NY#TACH flies on NY#MELEE) -> NY#TACH
# on the attacker. Opcode 232 alone in its spell. (The 50% health threshold,
# a 1-round shield cast each round by a second opcode 232, made the engine
# spam "You cannot cast multiple instances of the same contingency spell"
# and blocked the casting: removed, 2026-12-01.)
open(P('spl', 'ny#tacp.spl'), 'wb').write(with_effects(P('spl', 'ny#tswse.spl'), [
    eff(232, p1=1, p2=0, res='NY#TACH'),                    # hit by -> splash the attacker
]))
if os.path.exists(P('spl', 'ny#tacs.spl')):
    os.remove(P('spl', 'ny#tacs.spl'))

# the splash: the former Acidosis spell's (level 2, its NY#SACDH kept in
# works/acidosis_bg2ee: Fire Shield's frame, NY#MELEE), without the THAC0
# penalty
open(P('spl', 'ny#tach.spl'), 'wb').write(with_effects(P('works', 'acidosis_bg2ee', 'ny#sacdh.spl'), [
    eff(12, target=2, p2=0x10000, timing=1, dice=(1, 2)),
    eff(215, target=2, timing=1, res='SHACID'),
], icon=('NY#TACDC', 'NY#TACDB')))
print('ok')
