"""Dream Flight, level 5 (2026-12-22; WIZARD_NY_DREAM_FLIGHT, NY#SDFL), from
World of Warcraft's Evoker: Nysi takes the form of a dragon of the Dream and
flies in a straight line to a point within 40 ft. (the game's own scale),
healing the allies he passes over; three roles: movement, healing, a brief
protection. In the game, a flight made of a teleport:
  - the spell (target: a point, no projectile; 6 headers, levels 1, 4, 8
    ... 20: bonus +0 to +5), on Nysi: VVC NY#SDFLX (he turns to mist),
    translucent (opcode 66, 255), invisible (20) and paused (165) for 3 s
    (2026-12-22: Sanctuary, at first, showed its look); opcode 148 casts the
    dragon NY#SDF<bonus> at the point at once; he is teleported there 2 s
    later (opcode 124 delayed, as Dimension Door);
    then (2 s, opcode 146 delayed) NY#SDFLR, the mist gathering back into
    him; he is healed 1d8 + bonus (opcode 17 delayed 1 s) and regenerates as
    the allies (5 delayed casts of NY#SDFLT);
  - NY#SDF00 .. NY#SDF05, the dragon: projectile NY#SDFLP (placeholder 40:
    the Line's NY#BLIL, travelling to the point, it passes through the
    creatures on its way, 80 px either side; its travel animation the
    dragon NY#SDFLO, 9 directions, light on black: flags 0x280, translucent
    and blended, as the game's sparkles; speed 18); on each creature passed:
    enemies immune (opcode 324, SPLPROT placeholder 24: EA >= 200), the
    others healed 1d8 + bonus (+1 per 4 levels, +5 at most; 2d6 + 1 per 2
    levels and 2 hit points a round at first, too much for a sorcerer: the
    heal comes as a bonus), the ring NY#SDBH (Dream Breath's), and 1 hit
    point every round for 5 rounds (opcode 146 delayed 6 .. 30 s: NY#SDFLT,
    1 hit point and the motes NY#SDFLM);
  - no save, magic resistance ignored; casting time 2; icons NY#SDFLB / C.
Usage: build_dream_flight.py [--no-bam]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import df_render
from rgba_bam import write_rgba_bam
from iemodel import mk_eff


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def bamc(path, W, H, GX, GY, cycles):
    write_rgba_bam(path, W, H, GX, GY, cycles)
    d = open(path, 'rb').read()
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))


# --- the animations ------------------------------------------------------------
if '--no-bam' not in sys.argv:
    cyc = []
    for d in range(9):
        W, H, GX, GY, fr = df_render.dragon_glow(d); cyc.append([df_render.glow_to_pil(x) for x in fr])
    bamc(P('bam', 'ny#sdflo.bam'), W, H, GX, GY, cyc)
    for name, fn in (('ny#sdflx', df_render.dissolve), ('ny#sdflr', df_render.reform), ('ny#sdflm', df_render.motes)):
        W, H, GX, GY, fr = fn(); bamc(P('bam', name + '.bam'), W, H, GX, GY, [fr])
tpl = open(P('vvc', 'ny#bsph.vvc'), 'rb').read()                  # one orientation, no loop, palette alpha
for name in ('NY#SDFLX', 'NY#SDFLR', 'NY#SDFLM'):
    v = bytearray(tpl); w8(v, 0x08, name); struct.pack_into('<I', v, 0x34, 15)
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)

# --- the projectile --------------------------------------------------------------
p = bytearray(open(P('pro', 'ny#blil.pro'), 'rb').read())
struct.pack_into('<H', p, 0x0a, 18)                               # about 2.3 s over 40 ft. (2026-12-22; 30 was too fast)
struct.pack_into('<I', p, 0x100, 0x280)                           # translucent, blended: a light (0x01 was the BAM colouring: miscoloured)
w8(p, 0x104, 'NY#SDFLO'); p[0x114] = 0
p[0x133] = 9                                                      # 9 directions, mirrored to 16
open(P('pro', 'ny#sdflp.pro'), 'wb').write(p)


# --- the spells ------------------------------------------------------------------
def eff(op, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 0; return bytearray(e)       # magic resistance ignored


def dice(e, n, s):
    struct.pack_into('<II', e, 0x1c, n, s); return e


TPL = open(P('spl', 'ny#sdrb.spl'), 'rb').read()                   # Dream Breath's frame
TPL_HO = struct.unpack_from('<I', TPL, 0x64)[0]


def spell(path, level, heads, icon='', target=1, rng=30, proj=1, ct=0):
    """heads: [(level, [effects])] -> a SPL in Dream Breath's frame."""
    hdr = bytearray(TPL[:TPL_HO])
    struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    hdr[0x25] = 8                                                 # Alteration (2 was Conjuration)
    struct.pack_into('<I', hdr, 0x34, level); w8(hdr, 0x3a, icon)
    struct.pack_into('<H', hdr, 0x68, len(heads))
    struct.pack_into('<IHH', hdr, 0x6a, 0, 0, 0)
    hs, fx = b'', b''; n = 0
    for lv, effs in heads:
        h = bytearray(TPL[TPL_HO:TPL_HO + 0x28])
        w8(h, 0x04, icon[:-1] + 'B' if icon else ''); h[0x0c] = target
        struct.pack_into('<H', h, 0x0e, rng); struct.pack_into('<H', h, 0x10, lv)
        struct.pack_into('<H', h, 0x12, ct)
        struct.pack_into('<HH', h, 0x1e, len(effs), n); struct.pack_into('<H', h, 0x26, proj)
        hs += bytes(h); fx += b''.join(bytes(e) for e in effs); n += len(effs)
    struct.pack_into('<I', hdr, 0x6a, TPL_HO + len(hs))
    open(path, 'wb').write(bytes(hdr) + hs + fx)


LEVELS = [(1, 0)] + [(4 * k, k) for k in range(1, 6)]           # +1 per 4 levels, +5 at most (2026-12-22; was per 2, +10)
TICKS = (6, 12, 18, 24, 30)

# a regeneration tick: 2 hit points, the motes
spell(P('spl', 'ny#sdflt.spl'), 5, [(1, [eff(17, tg=2, p1=1, tm=1), eff(215, tg=2, du=2, res='NY#SDFLM')])], rng=32767)
# the mist gathering back into Nysi
spell(P('spl', 'ny#sdflr.spl'), 5, [(1, [eff(215, tg=2, du=2, res='NY#SDFLR')])], rng=32767)
# the dragon, one per bonus
for lv, b in LEVELS:
    res = 'NY#SDF%02d' % b
    fx = [eff(324, tg=2, p2=2024, res=res),                       # enemies immune
          dice(eff(17, tg=2, p1=b, tm=1), 1, 8),
          eff(215, tg=2, du=3, res='NY#SDBH')]
    fx += [eff(146, tg=2, p2=1, tm=4, du=t, res='NY#SDFLT') for t in TICKS]
    spell(P('spl', res.lower() + '.spl'), 5, [(1, fx)], target=4, rng=32767, proj=3040)
# the spell
heads = []
for lv, b in LEVELS:
    fx = [eff(215, tg=1, du=3, res='NY#SDFLX'),                   # he turns to mist
          eff(66, tg=1, p1=255, du=3),                            # unseen
          eff(20, tg=1, du=3),                                    # invisible (2026-12-22: Sanctuary showed its look)
          eff(165, tg=1, du=3),                                   # in flight: no order
          eff(148, tg=1, p2=1, tm=1, res='NY#SDF%02d' % b),       # the dragon flies to the point
          eff(124, tg=1, tm=4, du=2),                             # there 2 s later (Dimension Door's)
          eff(146, tg=1, p2=1, tm=4, du=2, res='NY#SDFLR'),       # the mist gathers back into him
          dice(eff(17, tg=1, p1=b, tm=4, du=2), 1, 8)]            # healed too
    fx += [eff(146, tg=1, p2=1, tm=4, du=t + 2, res='NY#SDFLT') for t in TICKS]
    heads.append((lv, fx))
spell(P('spl', 'ny#sdfl.spl'), 5, heads, icon='NY#SDFLC', target=4, rng=40, ct=2)
print('ok')
