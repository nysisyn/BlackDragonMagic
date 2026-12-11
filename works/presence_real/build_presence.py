"""Dissolving Presence (NY#BCLD, the former Meta-Breath: Cloud), 2026-12-11,
validated: an aura of acid following the disciple, as Frightful Presence's
(works/restructure/build_frightful.py):
  - NY#BCLD (wizard, level 6), on the caster (header target 5, no
    projectile): removes a former casting (opcode 321), then for 1 turn:
    every round (opcode 272, EFF NY#BDPE -> opcode 146 at his level) he casts
    NY#BDPU; the vapour, back and front layers (VVC NY#BDPB / NY#BDPF,
    looping, attached: opcode 215 p2=1);
  - NY#BDPU: 10 ft. around him, enemies only (projectile NY#BCLD, slot 11:
    Frightful Presence's NY#TFPP at 128 = 10 ft.), 2d4 acid, save vs. Breath
    for half, ignores magic resistance (damage to set with the Meta-Breaths'
    rule); it goes on while he is invisible (acid eats whether he is seen or
    not; whether it breaks his invisibility is the engine's);
  - visuals (presence.py): NY#BDPB = the puffs behind him (VVC drawn as the
    game's SPAURAFB: 0x2c = -1), NY#BDPF = the puffs in front of
    him and the acid dripping from him into a puddle at his feet (as
    SPAURAFF: 0x2c = 1); VVC headers from NY#BPLV (looping).
Usage: build_presence.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
import numpy as np
from PIL import Image
from rgba_bam import write_rgba_bam
import presence as PR
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
ROUND, TURN = 6, 60


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target=1, p1=0, p2=0, timing=0, resist=0, dur=0, res='', dice=(0, 0), save=0, special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, resist, dur)
    e[0x12] = 100; w8(e, 0x14, res)
    struct.pack_into('<II', e, 0x1c, *dice)
    struct.pack_into('<I', e, 0x24, save); struct.pack_into('<I', e, 0x2c, special)
    return bytes(e)


def rebuild(path, heads):
    """keep the spell's frame, replace its headers: [(header bytes, effects)]"""
    s = bytearray(open(path, 'rb').read())
    ho = struct.unpack_from('<I', s, 0x64)[0]
    hs, fx = [], []
    for h, mine in heads:
        h = bytearray(h); struct.pack_into('<HH', h, 0x1e, len(mine), len(fx))
        hs.append(bytes(h)); fx += mine
    out = bytearray(s[:ho]) + b''.join(hs)
    struct.pack_into('<H', out, 0x68, len(hs)); struct.pack_into('<I', out, 0x6a, len(out))
    struct.pack_into('<HH', out, 0x6e, 0, 0)
    open(path, 'wb').write(bytes(out) + b''.join(fx))


# visuals
back, front = PR.vapour()
liquid = PR.aura(mist=False)
fr = []
for f, l in zip(front, liquid):                     # the liquid under the front puffs
    a = Image.fromarray(l); a.alpha_composite(Image.fromarray(f)); fr.append(a)
write_rgba_bam(P('bam', 'ny#bdpb.bam'), PR.W, PR.H, PR.CX, PR.CY, [[Image.fromarray(b) for b in back]])
write_rgba_bam(P('bam', 'ny#bdpf.bam'), PR.W, PR.H, PR.CX, PR.CY, [fr])
for name, bg in (('NY#BDPB', -1), ('NY#BDPF', 1)):   # 0x2c: -1 behind the creatures, 1 in front (SPAURAFB / SPAURAFF)
    v = bytearray(open(P('vvc', 'ny#bplv.vvc'), 'rb').read())
    w8(v, 0x08, name); struct.pack_into('<i', v, 0x2c, bg)
    struct.pack_into('<i', v, 0x5c, -1)       # no own duration (NY#BPLV's 750): it lasts as the effect
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)

# the aura's area: Frightful Presence's, 10 ft., enemies only (slot 11)
p = bytearray(open(P('pro', 'ny#tfpp.pro'), 'rb').read())
struct.pack_into('<HH', p, 0x204, 128, 128)
open(P('pro', 'ny#bcld.pro'), 'wb').write(p)

# the pulse, every round
s = open(P('spl', 'ny#bcld.spl'), 'rb').read()
ho = struct.unpack_from('<I', s, 0x64)[0]; h0 = bytearray(s[ho:ho + 0x28])
open(P('spl', 'ny#bdpu.spl'), 'wb').write(s)
hp = bytearray(h0); hp[0x0c] = 4; struct.pack_into('<H', hp, 0x0e, 0); struct.pack_into('<H', hp, 0x12, 0)
struct.pack_into('<H', hp, 0x26, 3011)
rebuild(P('spl', 'ny#bdpu.spl'), [(hp, [
    eff(12, target=2, p2=0x10000, dice=(2, 4), save=2, special=0x100)])])   # 2d4 acid, save vs. Breath: half
u = bytearray(open(P('spl', 'ny#bdpu.spl'), 'rb').read())
struct.pack_into('<I', u, 0x08, 0xffffffff); struct.pack_into('<I', u, 0x50, 0xffffffff)   # no name
struct.pack_into('<H', u, 0x1c, 4)                                                       # innate
open(P('spl', 'ny#bdpu.spl'), 'wb').write(u)

e = bytearray(open(P('works', 'acidosis_bg2ee', 'spwi403d.eff'), 'rb').read())
struct.pack_into('<IIIiIII', e, 0x10, 146, 1, 0, 0, 1, 1, 0)
w8(e, 0x30, 'NY#BDPU')
open(P('eff', 'ny#bdpe.eff'), 'wb').write(e)

# the spell, on the caster
hc = bytearray(h0); hc[0x0c] = 5; struct.pack_into('<H', hc, 0x0e, 0); struct.pack_into('<H', hc, 0x26, 1)
rebuild(P('spl', 'ny#bcld.spl'), [(hc, [
    eff(321, timing=1, res='NY#BCLD'),                                  # a former casting off
    eff(272, p1=ROUND, p2=3, dur=TURN, res='NY#BDPE'),                  # every round: the pulse
    eff(215, p2=1, dur=TURN, res='NY#BDPB'),                            # the vapour behind him
    eff(215, p2=1, dur=TURN, res='NY#BDPF'),                            # in front of him, the drips
])])
print('ok')
