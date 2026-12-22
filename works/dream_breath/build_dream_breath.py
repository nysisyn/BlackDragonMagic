"""Dream Breath, level 3 (2026-12-21; WIZARD_NY_DREAM_BREATH, NY#SDRB): the
black dragon's breath turned to dreams, learned from Miirym and a moonstone
dragon met in dreams. Since 2026-12-22 (a sorcerer's heal comes as a bonus:
2d6 + 1 per 2 levels to the allies, a 480-px cone at first, as much as the
priests' Mass Cure) a breath of sleep that heals a little:
  - a 30-ft. cone (60 degrees) by the game's own scale: 256 px (480 at first);
  - enemies in it: save vs. breath or asleep 2 rounds (opcode 39, waking when
    hurt: parameter 2 = 0, the game's Sleep has 1), elves resisting 90 %
    and half-elves 30 % (SPLPROT 15, 19, as Sleep), a crescent of moonlight and dream motes over them (VVC
    NY#SDRZ, 2 rounds); magic resistance applies: sub-spell NY#SDRS, cast on
    each creature in the cone (opcode 146), the others immune (opcode 324,
    SPLPROT placeholder 20: EA < 200);
  - allies in it, and the caster (a cone leaves him out: healed apart),
    1d6 + 1 per 4 levels (+5 at most), Dream Breath's ring NY#SDBH; no save,
    magic resistance ignored: sub-spells NY#SDH0 .. NY#SDH5, enemies immune
    (opcode 324, SPLPROT placeholder 24: EA >= 200);
  - projectile NY#SDRBP (placeholder 38): the Breath Cone's (NY#BCON), 256 px,
    60 degrees, every creature (the sub-spells choose);
  - on the caster, facing the target: VVCs NY#SDBK (the mist, alpha) and
    NY#SDBG (the light, blended), 9 orientations mirrored to 16, 15 fps
    (dream_cone.py at 16 ft., built as the breaths: build_v3.build);
  - the spell: the Breath Cone's frame (ny#bcon.spl), level 3, casting time 3,
    6 headers (levels 1, 4, 8 ... 20: +0 to +5), icons NY#SDRBB / NY#SDRBC
    (works/restructure/rsi_icons.py and art_icons.py ny#sdrb).
Usage: build_dream_breath.py"""
import os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..'); P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(MOD, 'works', 'line_breath', 'source'))
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
import build_v3, dream_cone, sleep_render
dream_cone.LEN = 16.0                     # 256 px at 16 px a foot (2026-12-22; 30 at first)
from bamlib import Bam
from build_v2 import quantize, to_frame, G_MIN
from iemodel import mk_eff
r8 = lambda b, o: bytes(b[o:o + 8]).split(b'\0')[0].decode('latin1').upper()


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


# --- the cone's VVCs ---------------------------------------------------------
if '--no-bam' not in sys.argv:
    build_v3.render_layers = dream_cone.render_layers
    os.makedirs('/tmp/dream_bam', exist_ok=True)
    build_v3.build('/tmp/dream_bam', 1)
    os.replace('/tmp/dream_bam/ny#blik.bam', P('bam', 'ny#sdbk.bam'))
    os.replace('/tmp/dream_bam/ny#blig.bam', P('bam', 'ny#sdbg.bam'))
    def glow_bam(fr, cx, cy, out):
      crops = [build_v3.crop(f, 'g') for f in fr]
      rng = np.random.default_rng(0); samples = []
      for c in crops:
          if c is None: continue
          px = (c[0].astype(np.float32) / 255).reshape(-1, 3); px = px[px.max(axis=1) >= G_MIN]
          if len(px): samples.append(px[rng.choice(len(px), min(len(px), 3000), replace=False)])
      pal, tree = quantize(np.concatenate(samples), False)
      bam = Bam(); bam.palette = pal; idx = []
      for c in crops:
          idx.append(len(bam.frames))
          if c is None:
              bam.frames.append(to_frame(np.zeros((1, 1, 3), np.float32), 0, 0, tree, False))
          else:
              bam.frames.append(to_frame(c[0].astype(np.float32) / 255, cx - c[1], cy - c[2], tree, False))
      bam.cycles.append(idx)
      bam.save(out)
    glow_bam(*dream_cone.heal_frames(), out=P('bam', 'ny#sdbh.bam'))   # the healed ally's light
    glow_bam(*sleep_render.sleep_frames(180), out=P('bam', 'ny#sdrz.bam'))   # the sleeper's moon, 2 rounds
for a, c in (('ny#bcok', 'NY#SDBK'), ('ny#bcog', 'NY#SDBG')):
    v = bytearray(open(P('vvc', a + '.vvc'), 'rb').read())
    for o in (0x08, 0x60):
        if r8(v, o) == a.upper(): w8(v, o, c)
    struct.pack_into('<I', v, 0x34, 15)
    open(P('vvc', c.lower() + '.vvc'), 'wb').write(v)
v = bytearray(open(P('vvc', 'ny#bsph.vvc'), 'rb').read())        # one orientation, no loop
g = open(P('vvc', 'ny#bcog.vvc'), 'rb').read()
w8(v, 0x08, 'NY#SDBH')
v[0x18:0x1c] = g[0x18:0x1c]                                          # blended, as the glowing layers
struct.pack_into('<i', v, 0x2c, 1); struct.pack_into('<I', v, 0x34, 15)
open(P('vvc', 'ny#sdbh.vvc'), 'wb').write(v)
w8(v, 0x08, 'NY#SDRZ'); open(P('vvc', 'ny#sdrz.vvc'), 'wb').write(v)   # the sleeper's moon, as the ring

# --- the projectile ------------------------------------------------------------
p = bytearray(open(P('pro', 'ny#bcon.pro'), 'rb').read())
struct.pack_into('<HH', p, 0x204, 256, 256)                    # 30 ft. by the game's scale (480 at first)
struct.pack_into('<H', p, 0x224, 60)
struct.pack_into('<I', p, 0x200, struct.unpack_from('<I', p, 0x200)[0] & ~0xC0)  # every creature: the sub-spells choose
w8(p, 0x21c, ''); w8(p, 0x228, '')
open(P('pro', 'ny#sdrbp.pro'), 'wb').write(p)

# --- the spell -------------------------------------------------------------------
s = bytearray(open(P('spl', 'ny#bcon.spl'), 'rb').read())
ho = struct.unpack_from('<I', s, 0x64)[0]
eo = struct.unpack_from('<I', s, 0x6a)[0]
h0 = bytearray(s[ho:ho + 0x28])
n0, i0 = struct.unpack_from('<HH', h0, 0x1e)
tfx = {(struct.unpack_from('<H', s, eo + k * 0x30)[0], r8(s, eo + k * 0x30 + 0x14)): bytes(s[eo + k * 0x30:eo + (k + 1) * 0x30])
       for k in range(i0, i0 + n0)}
vk = bytearray(tfx[(215, 'NY#BCOK')]); w8(vk, 0x14, 'NY#SDBK')
vg = bytearray(tfx[(215, 'NY#BCOG')]); w8(vg, 0x14, 'NY#SDBG')
pause = tfx[(165, '')]


def eff(op, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 0; return bytes(e)          # magic resistance ignored


TPL_HO = ho


def sub(path, effs):
    """A sub-spell cast on each creature in the cone (opcode 146): one header,
    on a creature, no projectile; the Breath Cone's frame."""
    hdr = bytearray(s[:ho]); struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    struct.pack_into('<H', hdr, 0x68, 1); struct.pack_into('<IHH', hdr, 0x6a, ho + 0x28, 0, 0)
    struct.pack_into('<I', hdr, 0x34, 3); w8(hdr, 0x3a, '')
    h = bytearray(h0); h[0x0c] = 1; w8(h, 0x04, '')
    struct.pack_into('<H', h, 0x0e, 32767); struct.pack_into('<H', h, 0x10, 1); struct.pack_into('<H', h, 0x12, 0)
    struct.pack_into('<HH', h, 0x1e, len(effs), 0); struct.pack_into('<H', h, 0x26, 1)
    open(path, 'wb').write(bytes(hdr) + bytes(h) + b''.join(effs))


def dice(e, n, d):
    e = bytearray(e); struct.pack_into('<II', e, 0x1c, n, d); return bytes(e)


# the sleep: enemies only (2020: EA < 200 immune), elves and half-elves immune (as Sleep)
sl = bytearray(mk_eff(39, tg=2, p2=0, du=12, sv=2, sp=14)); sl[0x0d] = 1  # save vs. breath, magic resistance;
# parameter 2 = 0: wakes when hurt (1, the game's Sleep, does not); special 14: the Sleep icon, lying, still targeted
zz = bytearray(mk_eff(215, tg=2, du=12, res='NY#SDRZ', sv=2)); zz[0x0d] = 1
elf = bytearray(eff(324, tg=2, p2=15, res='NY#SDRS')); elf[0x12] = 90     # elves resist 90 %, as Sleep
helf = bytearray(eff(324, tg=2, p2=19, res='NY#SDRS')); helf[0x12] = 30   # half-elves 30 %
sub(P('spl', 'ny#sdrs.spl'), [eff(324, tg=2, p2=2020, res='NY#SDRS'), bytes(elf), bytes(helf), bytes(sl), bytes(zz)])
LEVELS = [(1, 0)] + [(4 * k, k) for k in range(1, 6)]
for lvl, bonus in LEVELS:                                         # the heal: all but enemies (2024: EA >= 200)
    sub(P('spl', 'ny#sdh%d.spl' % bonus), [eff(324, tg=2, p2=2024, res='NY#SDH%d' % bonus),
                                          dice(eff(17, tg=2, p1=bonus, tm=1), 1, 6),
                                          eff(215, tg=2, du=3, res='NY#SDBH')])
heads, fx = [], []
for lvl, bonus in LEVELS:
    mine = [bytes(vk), bytes(vg), pause,
            eff(146, tg=2, p2=1, tm=1, res='NY#SDRS'),             # the sleep
            eff(146, tg=2, p2=1, tm=1, res='NY#SDH%d' % bonus),    # the heal
            dice(eff(17, tg=1, p1=bonus, tm=1), 1, 6),             # the caster too: a cone leaves him out
            eff(215, tg=1, du=3, res='NY#SDBH')]
    h = bytearray(h0)
    struct.pack_into('<H', h, 0x0e, 30)                          # range: the cone's length
    struct.pack_into('<H', h, 0x10, lvl)
    struct.pack_into('<H', h, 0x12, 3)                           # casting time 3
    struct.pack_into('<H', h, 0x26, 3038)                        # NY#SDRBP (placeholder 38)
    w8(h, 0x04, 'NY#SDRBB')
    struct.pack_into('<HH', h, 0x1e, len(mine), len(fx))
    heads.append(bytes(h)); fx += mine
out = bytearray(s[:ho])
struct.pack_into('<I', out, 0x34, 3)                             # spell level 3
w8(out, 0x3a, 'NY#SDRBC')
struct.pack_into('<H', out, 0x68, len(heads))
out += b''.join(heads)
struct.pack_into('<I', out, 0x6a, len(out))
out += b''.join(fx)
open(P('spl', 'ny#sdrb.spl'), 'wb').write(out)
print('ok', len(heads), 'headers')
