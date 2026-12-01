"""Acid Mastery, Draconic Transformation of level 5 (code AMS): acid damage
dealt +30% (opcode 332, type 4 = acid), permanent.
Files: NY#TAMS (the spell learned), NY#TAMSE (its effects: once, spell state
AMS = placeholder 1014 / SPLPROT 2014). Icons NY#TAMSB / C (works/icons/rsi/
ny#tams_*).
Usage: build_acid_mastery.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
STATE, PROT = 1014, 2014


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, p1=0, p2=0, timing=9, dur=0, res='', special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, 1, 0, p1, p2, timing, 0, dur)
    e[0x12] = 100; w8(e, 0x14, res)
    struct.pack_into('<I', e, 0x2c, special)
    return bytes(e)


s = bytearray(open(P('spl', 'ny#tsws.spl'), 'rb').read())
struct.pack_into('<I', s, 0x34, 5)
ho = struct.unpack_from('<I', s, 0x64)[0]
w8(s, 0x3a, 'NY#TAMSC'); w8(s, ho + 4, 'NY#TAMSB')
open(P('spl', 'ny#tams.spl'), 'wb').write(s)
sw = open(P('spl', 'ny#tswse.spl'), 'rb').read()
eo = struct.unpack_from('<I', sw, 0x6a)[0]; hoe = struct.unpack_from('<I', sw, 0x64)[0]
fx = [eff(324, p2=PROT, timing=0, dur=1, res='NY#TAMSE'), eff(328, p2=STATE, special=1),
      eff(332, p1=30, p2=4)]                                   # acid damage +30%
t = bytearray(sw[:eo]); struct.pack_into('<HH', t, hoe + 0x1e, len(fx), 0)
open(P('spl', 'ny#tamse.spl'), 'wb').write(bytes(t) + b''.join(fx))
print('ok')
