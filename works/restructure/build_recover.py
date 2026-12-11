"""Recover Breath (2026-12-11): three wizard spells, levels 1, 2 and 3
(NY#BRCV1..3, WIZARD_NY_RECOVER_BREATH_1..3), the same at every level, so
that the disciple can spend whichever slot he has left on his breath (after
the Draconic Breath feats of D&D 3.5, a sorcerer's slot spent on a breath):
on himself, instantaneous, casting time 1: his Breath Weapon, if spent, is
recharged at once: opcode 321 removes the spent breath's effects (NY#BLIN,
NY#BLI2: the spell state LINECD of the recharge and its delayed message), so
the global script gives it back (tpa/global.tpa); "Breath Weapon Recharged"
over him (opcode 139, the string set by tpa/breath.tpa). No effect if his
breath is ready. Frame: Acid Reflux's spell (NY#BSPT); icons the Breath
Weapon's (NY#BLINB / NY#BLINC).
Usage: build_recover.py"""
import os, struct
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, p1=0, res=''):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, 1, 0, p1, 0, 1, 0, 0)   # on himself, instantaneous
    e[0x12] = 100; w8(e, 0x14, res)
    return bytes(e)


src = open(P('spl', 'ny#bspt.spl'), 'rb').read()
ho = struct.unpack_from('<I', src, 0x64)[0]
for lv in (1, 2, 3):
    s = bytearray(src[:ho])
    struct.pack_into('<I', s, 0x34, lv)                    # spell level
    w8(s, 0x3a, 'NY#BLINC')
    h = bytearray(src[ho:ho + 0x28])
    w8(h, 0x04, 'NY#BLINB')
    h[0x0c] = 5; struct.pack_into('<H', h, 0x0e, 0)          # the caster
    struct.pack_into('<H', h, 0x10, 1); struct.pack_into('<H', h, 0x12, 1)   # from level 1, casting time 1
    struct.pack_into('<H', h, 0x26, 1)                     # no projectile
    fx = [eff(321, res='NY#BLIN'), eff(321, res='NY#BLI2'), eff(139, p1=-1)]
    struct.pack_into('<HH', h, 0x1e, len(fx), 0)
    struct.pack_into('<H', s, 0x68, 1); struct.pack_into('<I', s, 0x6a, ho + 0x28)
    struct.pack_into('<HH', s, 0x6e, 0, 0)                 # no casting effects
    open(P('spl', 'ny#brcv%d.spl' % lv), 'wb').write(bytes(s) + bytes(h) + b''.join(fx))
print('ok')
