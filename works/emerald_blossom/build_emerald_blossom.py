"""Emerald Blossom, level 4 (3 at first; 2026-12-22, raised with its heal
to 2d8, so that Dream Breath stays alone at level 3), Conjuration (2026-12-22; WIZARD_NY_EMERALD_BLOSSOM,
NY#SEMB), from World of Warcraft's Evoker (one bloom) and D&D 5e: a seed of
dream light flies to a point within 30 ft., a flower of the Dream grows
there and blooms 2 seconds after the casting: every ally within 20 ft. (170
px, the game's own scale; 10 ft. at first), the caster too, regains 2d8 + 1 per 2 levels of
the caster (+10 at most): never above the priests' Mass Cure (level 5:
1d8 + 1 per level, +9 at least, 256 px round the caster); no save, magic resistance ignored.
  - the spell (target: a point, no projectile; 11 headers, levels 1, 2, 4 ...
    20: bonus +0 to +10): opcode 148 at once, NY#SEMBV: the seed (projectile
    NY#SEMBP, placeholder 41: Wither and Bloom's, its travel animation the
    seed NY#SEMBO, its explosion the flower VVC NY#SEMBF, blooming 1.6 s
    after it lands); opcode 148 delayed 2 s, NY#SEB<bonus>: the bloom
    (projectile NY#SEMBQ, placeholder 42: Wither and Bloom's, 170 px, only
    allies, its explosion the wave VVC NY#SEMBW), on each ally 2d8 + bonus
    and Dream Breath's ring NY#SDBH;
  - casting time 3, icons NY#SEMBB / NY#SEMBC.
The look: eb_render.py. Usage: build_emerald_blossom.py [--no-bam]"""
import os, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import eb_render
from rgba_bam import write_rgba_bam
from iemodel import mk_eff
sys.path.insert(0, os.path.join(MOD, 'works', 'dream_flight'))
from df_render import glow_to_pil


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def bamc(path, W, H, GX, GY, cycles):
    write_rgba_bam(path, W, H, GX, GY, cycles)
    d = open(path, 'rb').read()
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))


# --- the animations ----------------------------------------------------------------
if '--no-bam' not in sys.argv:
    for name, fn in (('ny#sembf', eb_render.flower), ('ny#sembw', eb_render.wave)):
        W, H, GX, GY, fr = fn(); bamc(P('bam', name + '.bam'), W, H, GX, GY, [fr])
    W, H, GX, GY, fr = eb_render.seed_glow()                      # a light (blended projectile)
    bamc(P('bam', 'ny#sembo.bam'), W, H, GX, GY, [[glow_to_pil(x) for x in fr]])
tpl = open(P('vvc', 'ny#bsph.vvc'), 'rb').read()                    # one orientation, no loop, palette alpha
for name in ('NY#SEMBF', 'NY#SEMBW'):
    v = bytearray(tpl); w8(v, 0x08, name); struct.pack_into('<I', v, 0x34, 15)
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)

# --- the projectiles ------------------------------------------------------------------
base = open(P('pro', 'ny#swbdp.pro'), 'rb').read()
p = bytearray(base)                                                 # the seed, then the flower
w8(p, 0x104, 'NY#SEMBO'); p[0x133] = 1
struct.pack_into('<I', p, 0x100, 0x280)                           # translucent, blended (0x01 would recolour it)
struct.pack_into('<HH', p, 0x204, 16, 16)
w8(p, 0x21c, 'NY#SEMBF')
open(P('pro', 'ny#sembp.pro'), 'wb').write(p)
q = bytearray(base)                                                 # the bloom: only allies
struct.pack_into('<I', q, 0x200, struct.unpack_from('<I', q, 0x200)[0] | 0xC0)
struct.pack_into('<HH', q, 0x204, eb_render.R, eb_render.R)      # 20 ft. (170; 2026-12-22, 10 ft. was too little)
w8(q, 0x21c, 'NY#SEMBW')
open(P('pro', 'ny#sembq.pro'), 'wb').write(q)

# --- the spells ---------------------------------------------------------------------
TPL = open(P('spl', 'ny#sdrb.spl'), 'rb').read()                    # Dream Breath's frame
TPL_HO = struct.unpack_from('<I', TPL, 0x64)[0]


def eff(op, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 0; return bytearray(e)         # magic resistance ignored


def spell(path, heads, icon='', target=4, rng=30, proj=1, ct=0):
    hdr = bytearray(TPL[:TPL_HO])
    struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    hdr[0x25] = 2                                                   # Conjuration
    struct.pack_into('<I', hdr, 0x34, 4); w8(hdr, 0x3a, icon)          # level 4 (3 at first)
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


LEVELS = [(1, 0)] + [(2 * k, k) for k in range(1, 11)]
# the seed and the flower: nothing on the creatures (an effect that does nothing,
# so the projectile always flies)
spell(P('spl', 'ny#sembv.spl'), [(1, [eff(318, tg=2, res='NY#SEMBV')])], rng=32767, proj=3041)
for lv, b in LEVELS:                                                # the bloom
    heal = eff(17, tg=2, p1=b, tm=1); struct.pack_into('<II', heal, 0x1c, 2, 8)   # 2d8 (1d8 at level 3)
    spell(P('spl', 'ny#seb%02d.spl' % b), [(1, [heal, eff(215, tg=2, du=3, res='NY#SDBH')])], rng=32767, proj=3042)
heads = [(lv, [eff(148, tg=1, p2=1, tm=1, res='NY#SEMBV'),
               eff(148, tg=1, p2=1, tm=4, du=2, res='NY#SEB%02d' % b)]) for lv, b in LEVELS]
spell(P('spl', 'ny#semb.spl'), heads, icon='NY#SEMBC', ct=3)
print('ok')
