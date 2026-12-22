"""Wither and Bloom, level 2, Necromancy (2026-12-21; WIZARD_NY_WITHER_BLOOM,
NY#SWBL), from D&D 5e: cast on an ally (or the caster) within 30 ft.; every
enemy within 10 ft. of the ally takes 1d6 magic damage per 2 levels of the
caster (3d6 at most at level 6; the game has no
necrotic damage), save vs. Death for half, magic resistance applies; the ally
regains as many d6 hit points (a roll of its own), magic resistance ignored.
  - NY#SWBL, a header per step (levels 1, 4, 6: 1d6 to 3d6): on the
    ally, the heal (opcode 17), the flower (VVCs NY#SWFK black / NY#SWFG
    glowing) and the sub-spell NY#SWD1 .. NY#SWD3 cast on him (opcode 146);
  - NY#SWD1 .. NY#SWD3: projectile NY#SWBDP (placeholder 39; Darkness's NY#SDRKP: 10 ft.
    = 85 px (was 160), one explosion, only enemies; its explosion animation the
    implosion VVC NY#SWIX, area flag 0x400), on each enemy the damage and the
    withering VVCs NY#SWWK / NY#SWWG;
  - icons NY#SWBLB / NY#SWBLC (RSI art works/icons/rsi/ny#swbl_*).
The look: wb_render.py. Usage: build_wither_bloom.py"""
import os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(MOD, 'works', 'line_breath', 'source'))
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import wb_render
from bamlib import Bam
from build_v2 import quantize, to_frame, A_MIN, G_MIN
from build_v3 import crop
from compose import to_straight
from iemodel import mk_eff
r8 = lambda b, o: bytes(b[o:o + 8]).split(b'\0')[0].decode('latin1').upper()


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def save_layer(frames, cx, cy, key, path):
    """One cycle of frames -> BAM: 'k' black layer (premultiplied RGBA, palette
    alpha), 'g' glowing layer (RGB, blended)."""
    with_alpha = key == 'k'
    crops = [crop(to_straight(f) if with_alpha else f, key) for f in frames]
    rng = np.random.default_rng(0); samples = []
    for c in crops:
        if c is None: continue
        img = c[0].astype(np.float32) / 255
        if with_alpha:
            px = img.reshape(-1, 4); px = px[px[:, 3] >= A_MIN]
            px = np.concatenate([px[:, :3] * px[:, 3:], px[:, 3:]], axis=1)
        else:
            px = img.reshape(-1, 3); px = px[px.max(axis=1) >= G_MIN]
        if len(px): samples.append(px[rng.choice(len(px), min(len(px), 3000), replace=False)])
    pal, tree = quantize(np.concatenate(samples), with_alpha)
    bam = Bam(); bam.palette = pal; idx = []
    for c in crops:
        idx.append(len(bam.frames))
        if c is None:
            bam.frames.append(to_frame(np.zeros((1, 1, 4 if with_alpha else 3), np.float32), 0, 0, tree, with_alpha))
        else:
            bam.frames.append(to_frame(c[0].astype(np.float32) / 255, cx - c[1], cy - c[2], tree, with_alpha))
    bam.cycles.append(idx)
    bam.save(path)


def vvc(name, blended):
    v = bytearray(open(P('vvc', 'ny#bsph.vvc'), 'rb').read())      # one orientation, no loop, 15 fps
    w8(v, 0x08, name)
    if blended:
        v[0x18:0x1c] = open(P('vvc', 'ny#bcog.vvc'), 'rb').read()[0x18:0x1c]
    struct.pack_into('<i', v, 0x2c, 1); struct.pack_into('<I', v, 0x34, 15)
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)


# --- the animations ----------------------------------------------------------
if '--no-bam' not in sys.argv:
    k, g, cx, cy = wb_render.implosion()
    save_layer(g, cx, cy, 'g', P('bam', 'ny#swix.bam'))           # the implosion: its light only
    k, g, cx, cy = wb_render.flower()
    save_layer(k, cx, cy, 'k', P('bam', 'ny#swfk.bam')); save_layer(g, cx, cy, 'g', P('bam', 'ny#swfg.bam'))
    k, g, cx, cy = wb_render.wither()
    save_layer(k, cx, cy, 'k', P('bam', 'ny#swwk.bam')); save_layer(g, cx, cy, 'g', P('bam', 'ny#swwg.bam'))
for n, bl in (('NY#SWIX', True), ('NY#SWFK', False), ('NY#SWFG', True), ('NY#SWWK', False), ('NY#SWWG', True)):
    vvc(n, bl)

# --- the projectile ------------------------------------------------------------
p = bytearray(open(P('pro', 'ny#sdrkp.pro'), 'rb').read())
struct.pack_into('<HH', p, 0x204, 85, 85); struct.pack_into('<H', p, 0x210, 1); p[0x216] = 1
struct.pack_into('<I', p, 0x200, (struct.unpack_from('<I', p, 0x200)[0] | 0x400 | 0x40) & ~0x80)   # VVC explosion, only enemies
w8(p, 0x21c, 'NY#SWIX'); w8(p, 0x228, '')
open(P('pro', 'ny#swbdp.pro'), 'wb').write(p)


# --- the spells ------------------------------------------------------------------
def eff(op, mr=False, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 1 if mr else 0; return e


def spell(path, level, school, header_target, rng_, cast, proj, fx, icon_b, icon_c):
    s = bytearray(open(P('spl', 'ny#sdrk.spl'), 'rb').read())
    ho = struct.unpack_from('<I', s, 0x64)[0]
    h = bytearray(s[ho:ho + 0x28])
    h[0x0c] = header_target
    struct.pack_into('<HHH', h, 0x0e, rng_, 1, cast)
    struct.pack_into('<H', h, 0x26, proj)
    struct.pack_into('<HH', h, 0x1e, len(fx), 0)
    w8(h, 0x04, icon_b)
    out = bytearray(s[:ho])
    out[0x25] = school
    struct.pack_into('<I', out, 0x34, level)
    w8(out, 0x3a, icon_c)
    struct.pack_into('<H', out, 0x68, 1)
    out += h
    struct.pack_into('<I', out, 0x6a, len(out))
    out += b''.join(bytes(e) for e in fx)
    open(P('spl', path), 'wb').write(out)


# growing with the caster (2026-12-21), as Snilloc's Snowball Swarm (1d3 a level,
# 8d3 at most at level 8): 1d6 per 2 levels of the caster, 3d6 at most at level
# 6 (5d6 at level 10 at first: its heal was a 4th-level priest spell's), the
# damage and the heal alike. One sub-spell per step (NY#SWD1 .. NY#SWD3), the
# main spell's header choosing it, as its heal.
STEPS = [(1, 1), (4, 2), (6, 3)]                                 # caster level, d6 (3d6 at most, 2026-12-21)


def spell_h(path, level, school, target, rng_, cast, proj, heads, icon_b, icon_c):
    s = bytearray(open(P('spl', 'ny#sdrk.spl'), 'rb').read())
    ho = struct.unpack_from('<I', s, 0x64)[0]
    h0 = bytearray(s[ho:ho + 0x28])
    hs, fx = [], []
    for lvl, effs in heads:
        h = bytearray(h0); h[0x0c] = target
        struct.pack_into('<HHH', h, 0x0e, rng_, lvl, cast)
        struct.pack_into('<H', h, 0x26, proj)
        struct.pack_into('<HH', h, 0x1e, len(effs), len(fx))
        w8(h, 0x04, icon_b)
        hs.append(bytes(h)); fx += [bytes(e) for e in effs]
    out = bytearray(s[:ho])
    out[0x25] = school
    struct.pack_into('<I', out, 0x34, level)
    w8(out, 0x3a, icon_c)
    struct.pack_into('<H', out, 0x68, len(hs))
    out += b''.join(hs)
    struct.pack_into('<I', out, 0x6a, len(out))
    out += b''.join(fx)
    open(P('spl', path), 'wb').write(out)


heads = []
for lvl, n in STEPS:
    heal = eff(17, tg=2, tm=1); struct.pack_into('<II', heal, 0x1c, 1, 6)   # 1d6 always (2026-12-22: the damage alone grows)
    heads.append((lvl, [eff(146, tg=2, p2=1, tm=1, res='NY#SWD%d' % n), heal,
                        eff(215, tg=2, du=6, res='NY#SWFK'), eff(215, tg=2, du=6, res='NY#SWFG')]))
    dmg = eff(12, mr=True, tg=2, p2=0x400000, dn=n, ds=6, sv=4, sp=0x100)   # magic, save vs. Death for half
    spell_h('ny#swd%d.spl' % n, 2, 7, 1, 30, 0, 3039,
            [(1, [dmg, eff(215, tg=2, du=2, res='NY#SWWK'), eff(215, tg=2, du=2, res='NY#SWWG')])],
            'NY#SWBLB', 'NY#SWBLC')
spell_h('ny#swbl.spl', 2, 7, 1, 30, 5, 1, heads, 'NY#SWBLB', 'NY#SWBLC')   # casting time 5: a heal at range, paid for (2 at first)
for old in ('ny#swbd.spl', 'ny#swd4.spl', 'ny#swd5.spl'):        # sub-spells no longer used
    if os.path.exists(P('spl', old)):
        os.remove(P('spl', old))
print('ok')
