"""Meta-Breath: Orb, level 1 (2026-12-23; WIZARD_NY_BREATH_ORB, NY#BORB), as
Chain Lightning, no stronger than Magic Missile: a small liquid ball of black
dragon acid flies at one creature and bursts on it; drops of it jump to as
many other enemies within 10 ft. as the Magic Missiles the caster would have,
less one (level 1: none, 3: 1, 5: 2, 7: 3, 9+: 4). Every creature hit takes
1d4 acid damage, save vs. Breath for half; no acid eating on the next round
(the user's choice); magic resistance ignored, as every Meta-Breath.
  - NY#BORB, the spell: headers at levels 1, 3, 5, 7, 9; projectile NY#BORBP
    (placeholder 44: the ball NY#BORBO, 9 directions, palette alpha); on the
    target: 1d4, the burst NY#BORBX; from 3rd level, opcode 146 (cast by the
    disciple, instantly) NY#BORB<jumps>; on the disciple the acid at his
    mouth (Spit's NY#BSPM);
  - NY#BORB1 .. 4, the jumps: projectile NY#BORC1 .. 4 (placeholders 46-49),
    an area projectile hitting at once on the first target, 85 px (10 ft. by
    the game's scale), only enemies, not its direct target (0x0C bit 4), at
    most 1 .. 4 creatures (area flag "single target", 0x244/0x246 = Nd1);
    its explosion projectile (0x21A, written at install: tpa/kit.tpa) the
    drop NY#BORBH (placeholder 45: NY#BORBD) at each; on each: 1d4, the
    small burst NY#BORBY.
  - icons NY#BORBB / C (provisional: the breath glyph style).
Usage: build_orb.py [--no-bam]"""
import math, os, struct, sys, zlib
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import orb_preview as O
from rgba_bam import write_rgba_bam
from iemodel import mk_eff


def w8(b, o, s): b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def bamc(path, W, H, GX, GY, cycles):
    write_rgba_bam(path, W, H, GX, GY, cycles)
    d = open(path, 'rb').read()
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))


def heading(d):                                         # IE direction -> screen unit vector
    a = math.radians(d * 22.5)
    v = np.array([-math.sin(a) * 16, math.cos(a) * 12]); return v / np.linalg.norm(v)


def pil(s, W, H):
    a = O.to_f(s, W, H)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')


def ball_cycle(d, R, nf=12, ndrops=7, seed=5):
    """the ball flying in direction d: wobbling, its drops left behind"""
    W = H = int(R * 9) // 2 * 2; GX, GY = W // 2, H // 2
    hv = heading(d); ang = math.atan2(hv[1], hv[0]); rng = np.random.default_rng(seed + d)
    drops = [(rng.uniform(0, 1), rng.normal(0, 0.35), rng.uniform(0.22, 0.4)) for _ in range(ndrops)]
    out = []
    for f in range(nf):
        s, c = O.surface(W, H)
        c.arc(GX, GY, R * 1.6, 0, 2 * math.pi)                    # a faint green halo
        g = O.cairo.RadialGradient(GX, GY, R * 0.8, GX, GY, R * 1.6)
        g.add_color_stop_rgba(0, *O.RIM, 0.35); g.add_color_stop_rgba(1, *O.RIM, 0); c.set_source(g); c.fill()
        for ph, off, r in drops:                                  # drops behind it, falling a little
            u = (ph + f / nf) % 1
            p = np.array([GX, GY]) - hv * R * (1.3 + 2.4 * u) + np.array([-hv[1], hv[0]]) * off * R + np.array([0, 1.2 * R * u * u])
            c.arc(p[0], p[1], R * r * (1 - 0.6 * u), 0, 2 * math.pi); c.set_source_rgba(*O.RIM, 0.9 * (1 - u)); c.fill()
        O.orb(c, GX, GY, R, ang, f / nf * 1.6)
        out.append(pil(s, W, H))
    return W, H, GX, GY, out


def burst(R, W=128, H=112, GX=64, GY=88):
    """the burst on the creature hit, at its chest, the drops to its feet"""
    fl = O.Flight((GX - 40, GY - 30), (GX, GY - 30), 0, 1, R, GY)
    fl.splash = fl.make_splash(np.array([GX, GY - 30.0]))
    out = []
    for f in range(27):
        s, c = O.surface(W, H); glow = []
        fl.draw_splash(f, c, glow)
        out.append(pil(s, W, H))
    return W, H, GX, GY, out


def icon():
    saved = sys.argv[:]; sys.argv = ['x', MOD, MOD]                  # build_heritage reads its arguments on import
    from breath_icons import finish, plate, S, Y
    from build_heritage import write_icon
    sys.argv = saved
    from PIL import ImageDraw
    im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im)
    inner = Image.new('RGBA', (S, S)); di = ImageDraw.Draw(inner)
    d.ellipse((50, 18, 112, 80), fill=Y)                              # the ball
    d.polygon([(56, 34), (14, 76), (60, 72)], fill=Y)                 # its tail
    for x, y, r in ((22, 96, 9), (44, 104, 7), (66, 112, 6), (92, 104, 8), (112, 112, 6)):
        d.ellipse((x - r, y - r, x + r, y + r), fill=Y)               # the drops
    di.arc((60, 28, 102, 70), 200, 300, fill=Y, width=7)              # its shine
    c = finish(im, inner); c.save(P('works', 'icons', 'ny#borbc.png'))
    b = plate(); g = c.copy(); g.thumbnail((25, 25), Image.NEAREST)
    b.alpha_composite(g, ((b.width - g.width) // 2, (b.height - g.height) // 2)); b.save(P('works', 'icons', 'ny#borbb.png'))
    write_icon(P('bam', 'ny#borbc.bam'), c); write_icon(P('bam', 'ny#borbb.bam'), b)


# --- the animations --------------------------------------------------------------
if '--no-bam' not in sys.argv:
    for name, R in (('ny#borbo', 8), ('ny#borbd', 5)):
        cyc = []
        for d in range(9):
            W, H, GX, GY, fr = ball_cycle(d, R); cyc.append(fr)
        bamc(P('bam', name + '.bam'), W, H, GX, GY, cyc)
    for name, R in (('ny#borbx', 8), ('ny#borby', 5)):
        W, H, GX, GY, fr = burst(R); bamc(P('bam', name + '.bam'), W, H, GX, GY, [fr])
    icon()
tpl = open(P('vvc', 'ny#bsph.vvc'), 'rb').read()                    # one orientation, no loop, palette alpha
for name in ('NY#BORBX', 'NY#BORBY'):
    v = bytearray(tpl); w8(v, 0x08, name); struct.pack_into('<I', v, 0x34, 15)
    open(P('vvc', name.lower() + '.vvc'), 'wb').write(v)

# --- the projectiles -----------------------------------------------------------------
for name, bam, speed in (('ny#borbp', 'NY#BORBO', 20), ('ny#borbh', 'NY#BORBD', 25)):
    p = bytearray(open(P('pro', 'ny#bspt.pro'), 'rb').read())          # Spit's glob: single target, 9 directions
    struct.pack_into('<H', p, 0x0a, speed); w8(p, 0x104, bam); p[0x133] = 9
    if name == 'ny#borbh': w8(p, 0x10, '')                             # the drops: no throwing sound
    open(P('pro', name + '.pro'), 'wb').write(p)
for n in range(1, 5):
    p = bytearray(open(P('pro', 'ny#swbdp.pro'), 'rb').read())         # Wither and Bloom's: area, 10 ft., one explosion
    struct.pack_into('<H', p, 0x0c, 0x2 | 0x10)                        # not its direct target
    struct.pack_into('<I', p, 0x2c, 0x8)                               # hits at once (it starts from the target)
    w8(p, 0x10, ''); w8(p, 0x18, '')                                   # silent: the drops have the sound
    struct.pack_into('<I', p, 0x100, 0); w8(p, 0x104, ''); p[0x11c] = 0 # nothing seen
    struct.pack_into('<H', p, 0x200, 0x8040)                           # only enemies, at most Nd1 of them
    struct.pack_into('<HH', p, 0x204, 85, 85)
    w8(p, 0x208, ''); p[0x217] = 255; p[0x218] = 0
    struct.pack_into('<H', p, 0x21a, 0)                                # the drop: written at install (tpa/kit.tpa)
    w8(p, 0x21c, ''); struct.pack_into('<I', p, 0x240, 0)
    struct.pack_into('<HH', p, 0x244, n, 1)
    open(P('pro', 'ny#borc%d.pro' % n), 'wb').write(p)


# --- the spells ------------------------------------------------------------------
def eff(op, **kw):
    e = bytearray(mk_eff(op, **kw)); e[0x0d] = 0; return e            # magic resistance ignored


def acid():
    e = eff(12, tg=2, p2=0x10000, tm=1, sv=2); e[3] = 1               # 1d4 acid, save vs. Breath for half
    struct.pack_into('<II', e, 0x1c, 1, 4); struct.pack_into('<I', e, 0x2c, 0x100); return e


TPL = open(P('spl', 'ny#sdrb.spl'), 'rb').read(); TPL_HO = struct.unpack_from('<I', TPL, 0x64)[0]


def spell(path, heads, icon='', rng=40, ct=1):
    hdr = bytearray(TPL[:TPL_HO])
    struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    struct.pack_into('<I', hdr, 0x18, 0x400); hdr[0x25] = 6           # hostile; Evocation
    struct.pack_into('<I', hdr, 0x34, 1); w8(hdr, 0x3a, icon)
    struct.pack_into('<H', hdr, 0x68, len(heads))
    hs, fx = b'', b''; n = 0
    for lv, proj, effs in heads:
        h = bytearray(TPL[TPL_HO:TPL_HO + 0x28])
        w8(h, 0x04, icon[:-1] + 'B' if icon else ''); h[0x0c] = 1
        struct.pack_into('<H', h, 0x0e, rng); struct.pack_into('<H', h, 0x10, lv); struct.pack_into('<H', h, 0x12, ct)
        struct.pack_into('<HH', h, 0x1e, len(effs), n); struct.pack_into('<H', h, 0x26, proj)
        hs += bytes(h); fx += b''.join(bytes(e) for e in effs); n += len(effs)
    struct.pack_into('<IHH', hdr, 0x6a, TPL_HO + len(hs), 0, 0)
    open(path, 'wb').write(bytes(hdr) + hs + fx)


for j in range(1, 5):                                                  # the jumps
    spell(P('spl', 'ny#borb%d.spl' % j), [(1, 3045 + j, [acid(), eff(215, tg=2, tm=1, res='NY#BORBY')])], rng=32767, ct=0)
heads = []
for k, lv in enumerate((1, 3, 5, 7, 9)):
    fx = [eff(215, tg=1, du=5, res='NY#BSPM'), acid(), eff(215, tg=2, tm=1, res='NY#BORBX')]
    if k: fx.append(eff(146, tg=2, p2=1, tm=1, res='NY#BORB%d' % k))
    heads.append((lv, 3044, fx))
spell(P('spl', 'ny#borb.spl'), heads, icon='NY#BORBC')
print('ok')
