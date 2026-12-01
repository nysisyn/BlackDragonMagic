"""Draconic Tail, Draconic Transformation of level 3 (code TAL), from the
former transformation on branch draconic-transformations, same rules:
once per round, the tail strikes the nearest enemy in melee reach: 2d6
crushing damage, save vs. Breath or knocked prone (unconscious) for 1 second.
A permanent opcode 232 on the disciple (NY#TTLP: condition 20
HPPercentLT(Myself,102), always true, checked once per round; target 2
NearestEnemyOf) fires NY#TTLS on the range-limited projectile NY#MELEE: no
enemy in reach, no strike that round. Opcode 232 alone in its spell.
Files: NY#TTAL (the spell learned), NY#TTALE (its effects: once, spell state
TAL = placeholder 1013 / SPLPROT 2013, casts NY#TTLP), NY#TTLP, NY#TTLS
(combat log string set at install). Icons NY#TTALB / C (works/icons/rsi/
ny#ttal_*).
Usage: build_tail.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
STATE, PROT, MELEE = 1013, 2013, 3020


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target=1, p1=0, p2=0, timing=1, dur=0, res='', dice=(0, 0), save=0, special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, 0, dur)
    e[0x12] = 100; w8(e, 0x14, res)
    struct.pack_into('<III', e, 0x1c, dice[0], dice[1], save)
    struct.pack_into('<I', e, 0x2c, special)
    return bytes(e)


def from_frame(src, fx, head=None):
    s = open(P('spl', src), 'rb').read()
    ho = struct.unpack_from('<I', s, 0x64)[0]; eo = struct.unpack_from('<I', s, 0x6a)[0]
    t = bytearray(s[:eo]); struct.pack_into('<HH', t, ho + 0x1e, len(fx), 0)
    if head:
        head(t, ho)
    return bytes(t) + b''.join(fx)


# the transformation: Swamp Stride's frame, level 3
s = bytearray(open(P('spl', 'ny#tsws.spl'), 'rb').read())
struct.pack_into('<I', s, 0x34, 3)
ho = struct.unpack_from('<I', s, 0x64)[0]
w8(s, 0x3a, 'NY#TTALC'); w8(s, ho + 4, 'NY#TTALB')
open(P('spl', 'ny#ttal.spl'), 'wb').write(s)
open(P('spl', 'ny#ttale.spl'), 'wb').write(from_frame('ny#tswse.spl', [
    eff(324, timing=0, dur=1, p2=PROT, res='NY#TTALE'), eff(328, timing=9, p2=STATE, special=1),
    eff(146, p2=1, res='NY#TTLP')]))
open(P('spl', 'ny#ttlp.spl'), 'wb').write(from_frame('ny#tswse.spl', [
    eff(232, timing=9, p1=2, p2=20, special=102, res='NY#TTLS')]))


def strike_head(t, ho):
    t[ho + 0x0c] = 1                                     # target: creature
    struct.pack_into('<H', t, ho + 0x0e, 1000)           # range: always cast, NY#MELEE limits it
    struct.pack_into('<H', t, ho + 0x26, MELEE)


open(P('spl', 'ny#ttls.spl'), 'wb').write(from_frame('ny#tswse.spl', [
    eff(12, target=2, timing=0, dice=(2, 6)),                     # 2d6 crushing
    eff(39, target=2, timing=0, dur=1, save=2),                   # prone 1 second, save vs. Breath
    eff(215, target=2, timing=0, dur=1, p2=1, res='SPSDIMPA'),
    eff(139, target=2, p1=-1)], strike_head))                     # combat log
print('ok')
