"""Meta-Breath: Rain in the Breath Weapon's colours (2026-12-11, validated):
an orb of green and black acid leaves the disciple's mouth, rises (VVC
NY#BRAIU on him), flies high to above the target point (the projectile's
travel animation NY#BRAIO, drawn H_FLY px above its ground track, with its
shadow), bursts there (explosion animation NY#BRAIX) and falls as rain:
green and black drops splashing into puddles (spread animations NY#BRAIR,
glow, and NY#BRAIK, black; doubled frames, as the IWD rain they replace,
whose files stay in works/rain_iwd).
Usage: build_rain.py [mod]"""
import math, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'line_breath', 'source'))
sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
from PIL import Image
from bamlib import Bam
from build_v2 import quantize, to_frame, A_MIN, G_MIN
from compose import to_straight
from rgba_bam import write_rgba_bam
from stream import _stamp, DARK
import rain, orb
from flight import draw_orb, H_FLY

LEAD = 4                                   # blank frames before the rain (after the burst starts)


def layered_bam(frames, with_alpha, path, cx, cy):
    rng = np.random.default_rng(0); smp = []
    for f in frames:
        px = f.reshape(-1, f.shape[2])
        px = px[px[:, 3] >= A_MIN] if with_alpha else px[px.max(axis=1) >= G_MIN]
        if len(px): smp.append(px[rng.choice(len(px), min(len(px), 3000), replace=False)])
    pal, tree = quantize(np.concatenate(smp), with_alpha)
    b = Bam(); b.palette = pal; idx = []
    for f in frames:
        img = to_straight(f) if with_alpha else f
        idx.append(len(b.frames)); b.frames.append(to_frame(img, cx, cy, tree, with_alpha))
    b.cycles.append(idx); b.save(path)


def combine(cb, cg):
    """black (premultiplied RGBA) + glow (RGB) -> one RGBA image"""
    a = cb[..., 3:]
    rgb_b = np.where(a > 1e-4, cb[..., :3] / np.maximum(a, 1e-4), 0)
    ga = np.clip(cg.max(axis=2, keepdims=True) * 1.4, 0, 1)
    rgb = rgb_b * (1 - ga) + np.where(ga > 1e-4, cg / np.maximum(ga, 1e-4), 0).clip(0, 1) * ga
    al = np.clip(a + ga * (1 - a), 0, 1)
    return Image.fromarray((np.concatenate([rgb.clip(0, 1), al], axis=2) * 255).astype(np.uint8), 'RGBA')


# the rain: spread animations
rb, rg = rain.patch()
blank_k = np.zeros_like(rb[0]); blank_g = np.zeros_like(rg[0])
fk = [blank_k] * (LEAD * 2) + [f for f in rb for _ in (0, 1)]
fg = [blank_g] * (LEAD * 2) + [f for f in rg for _ in (0, 1)]
layered_bam(fk, True, P('bam', 'ny#braik.bam'), rain.GX, rain.GY)
layered_bam(fg, False, P('bam', 'ny#brair.bam'), rain.GX, rain.GY)

# the burst: H_FLY above the target point
ob, og = orb.orb(top=H_FLY)
write_rgba_bam(P('bam', 'ny#braix.bam'), orb.W, orb.H, orb.GX, orb.GY,
               [[combine(b, g) for b, g in zip(ob[orb.RISE:], og[orb.RISE:])]])

# 2026-12-11, after the test in game: the rise was too fast to be seen: 15
# frames (1 s) instead of 6, the flight blank as long, the projectile slower
# (speed 20 instead of 40)
RISE_N = 15

# the flight: the orb H_FLY above the projectile, its shadow on the ground; a few
# blank frames first, while the rise is played on the disciple
W, H, GX, GY, SS = 70, 200, 35, 186, 2
fl = []
for t in range(75):
    cb = np.zeros((H * SS, W * SS, 4), np.float32); cg = np.zeros((H * SS, W * SS, 3), np.float32)
    if t >= RISE_N - 1:
        _stamp(cb, GX * SS, GY * SS, 11 * SS, DARK, 0.3, False, flat=2.2)
        draw_orb(cb, cg, GX * SS, (GY - H_FLY) * SS, 12, t, SS, trail=(0, -0.4))
    fl.append(combine(cb.reshape(H, SS, W, SS, 4).mean(axis=(1, 3)), cg.reshape(H, SS, W, SS, 3).mean(axis=(1, 3))))
write_rgba_bam(P('bam', 'ny#braio.bam'), W, H, GX, GY, [fl])

# the rise, on the disciple
ru = []
for t in range(RISE_N):
    cb = np.zeros((H * SS, W * SS, 4), np.float32); cg = np.zeros((H * SS, W * SS, 3), np.float32)
    k = t / (RISE_N - 1); z = 40 + (H_FLY - 40) * (1 - (1 - k) ** 2)
    draw_orb(cb, cg, GX * SS, (GY - z) * SS, 7 + 5 * k, t, SS)
    ru.append(combine(cb.reshape(H, SS, W, SS, 4).mean(axis=(1, 3)), cg.reshape(H, SS, W, SS, 3).mean(axis=(1, 3))))
write_rgba_bam(P('bam', 'ny#braiu.bam'), W, H, GX, GY, [ru])
v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
v[0x08:0x10] = b'NY#BRAIU'
struct.pack_into('<I', v, 0x18, 1)
struct.pack_into('<I', v, 0x20, struct.unpack_from('<I', v, 0x20)[0] & ~0x5)
v[0x78:0x80] = bytes(8)
open(P('vvc', 'ny#braiu.vvc'), 'wb').write(v)

# the projectile: its travel animation
p = bytearray(open(P('pro', 'ny#brai.pro'), 'rb').read())
p[0x104:0x10c] = b'NY#BRAIO'
struct.pack_into('<H', p, 0x0a, 20)                     # slower (2026-12-11)
struct.pack_into('<I', p, 0x100, 1)                     # transparent (palette alpha)
open(P('pro', 'ny#brai.pro'), 'wb').write(p)
print('ok')
