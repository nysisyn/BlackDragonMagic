"""Emerald Blossom, level 4, Conjuration (2026-12-22; WIZARD_NY_EMERALD_BLOSSOM,
NY#SEMB), from World of Warcraft's Evoker and D&D 5e. Since 2026-12-22 (a
sorcerer's heal comes as a bonus) a zone of regeneration, for after the
fights rather than in them (at first: one bloom 2 s after the casting,
1d8 then 2d8 + 1 per 2 levels at once): a seed of dream light flies to a
point within 30 ft., a flower of the Dream grows there, the area's rim lit
and motes spiralling into its bud, and opens 2 s after the casting; it stays
1 turn, a wave of light every round: every ally within 20 ft. (170 px, the
game's own scale), the caster too, regains 2 hit points a round (20 at most);
then its petals drift away and it fades. No save, magic resistance ignored.
  - the spell (target: a point, no projectile, one header), three casts at
    the point (opcode 148): at once NY#SEMBV, the seed (projectile NY#SEMBP,
    placeholder 41: Wither and Bloom's, its travel animation the seed
    NY#SEMBO, a light; its explosion the growing flower VVC NY#SEMBF, 2 s);
    2 s later NY#SEBP, the rounds (projectile NY#SEMBQ, placeholder 42:
    Wither and Bloom's, 170 px, only allies, 10 explosions 1 round apart
    (0x210 90, 0x216 10, as Darkness's clouds), each the VVC NY#SEMBI, the
    open flower breathing a round, its wave at the start; 2 hit points);
    62 s later NY#SEMBZ, its end (projectile NY#SEMBD, placeholder 43, its
    explosion the fading VVC NY#SEMBE);
  - casting time 3, icons NY#SEMBB / NY#SEMBC.
The look: eb_render.py (grow, idle, fade). Usage: build_emerald_blossom.py [--no-bam]"""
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
    for name, fn in (('ny#sembf', eb_render.grow), ('ny#sembi', eb_render.idle), ('ny#sembe', eb_render.fade)):
        W, H, GX, GY, fr = fn(); bamc(P('bam', name + '.bam'), W, H, GX, GY, [fr])
    W, H, GX, GY, fr = eb_render.seed_glow()                      # a light (blended projectile)
    bamc(P('bam', 'ny#sembo.bam'), W, H, GX, GY, [[glow_to_pil(x) for x in fr]])
tpl = open(P('vvc', 'ny#bsph.vvc'), 'rb').read()                    # one orientation, no loop, palette alpha
for name in ('NY#SEMBF', 'NY#SEMBI', 'NY#SEMBE'):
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
w8(q, 0x21c, 'NY#SEMBI')
struct.pack_into('<H', q, 0x210, 90); q[0x216] = 10                # 10 explosions, 1 round apart
open(P('pro', 'ny#sembq.pro'), 'wb').write(q)
d = bytearray(base)                                                 # its end: the fading flower
struct.pack_into('<HH', d, 0x204, 16, 16); w8(d, 0x21c, 'NY#SEMBE')
open(P('pro', 'ny#sembd.pro'), 'wb').write(d)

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


spell(P('spl', 'ny#sembv.spl'), [(1, [eff(318, tg=2, res='NY#SEMBV')])], rng=32767, proj=3041)  # the seed
spell(P('spl', 'ny#sembz.spl'), [(1, [eff(318, tg=2, res='NY#SEMBZ')])], rng=32767, proj=3043)  # its end
spell(P('spl', 'ny#sebp.spl'), [(1, [eff(17, tg=2, p1=2, tm=1)])], rng=32767, proj=3042)       # a round: +2
spell(P('spl', 'ny#semb.spl'), [(1, [eff(148, tg=1, p2=1, tm=1, res='NY#SEMBV'),
                                     eff(148, tg=1, p2=1, tm=4, du=2, res='NY#SEBP'),
                                     eff(148, tg=1, p2=1, tm=4, du=62, res='NY#SEMBZ')])], icon='NY#SEMBC', ct=3)
print('ok')
