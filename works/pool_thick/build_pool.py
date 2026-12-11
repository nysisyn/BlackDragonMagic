"""Meta-Breath: Pool, thick acid (2026-12-11, validated): the disciple
breathes a gush of acid (the projectile's travel animation NY#BPLT, 16
directions) that becomes, where it lands, a thick pool of black and green
acid (pool.py; the lake projectile NY#BPOLP's explosion animation NY#BPLV,
75 frames = one pulse of 5 s, replayed each pulse: continuous) instead of
Grease's surface. Roots and insects unchanged.
Usage: build_pool.py [mod]"""
import math, os, struct, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'line_breath', 'source'))
sys.path.insert(0, os.path.join(HERE, '..', 'restructure'))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
from PIL import Image
from rgba_bam import write_rgba_bam
from compose import direction_vector, PX_FT_X, PX_FT_Y
from stream import _stamp, GREEN, YEL, HOT, DARK, DKGREEN
import pool

# the pool: many small puddles scattered by the engine, as Grease's (2026-12-11:
# one big pool looked coarse in game); NY#BPLV (the big one) no more used
# the pool (2026-12-11, validated): many small fluid puddles merging into one
# natural spill, filling the 15-ft. area (puddles.py); a looping VVC at the
# target point, lasting exactly as long as the lake (its pulses x frequency)
import puddles
write_rgba_bam(P('bam', 'ny#bplv.bam'), puddles.W, puddles.H, puddles.CX, puddles.CY,
               [[Image.fromarray(f, 'RGBA') for f in puddles.frames()]])
vv = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
vv[0x08:0x10] = b'NY#BPLV\0'
struct.pack_into('<I', vv, 0x18, 1)                                     # transparent (palette alpha)
struct.pack_into('<I', vv, 0x20, (struct.unpack_from('<I', vv, 0x20)[0] & ~0x4) | 0x1)   # looping, on the ground
vv[0x78:0x80] = bytes(8)
# 2026-12-11, after the test in game: laid at a point, the looping VVC outlived
# the spell: its own duration (0x5c, in frames at 15 a second) = the lake's
# 50 s; and drawn behind the creatures (0x2c = -1, as the game's SPAURAFB),
# they walked under it
struct.pack_into('<i', vv, 0x5c, 750)
struct.pack_into('<i', vv, 0x2c, -1)
open(P('vvc', 'ny#bplv.vvc'), 'wb').write(vv)


def combine(cb, cg):
    a = cb[..., 3:]
    rgb_b = np.where(a > 1e-4, cb[..., :3] / np.maximum(a, 1e-4), 0)
    ga = np.clip(cg.max(axis=2, keepdims=True) * 1.4, 0, 1)
    rgb = rgb_b * (1 - ga) + np.where(ga > 1e-4, cg / np.maximum(ga, 1e-4), 0).clip(0, 1) * ga
    al = np.clip(a + ga * (1 - a), 0, 1)
    return Image.fromarray((np.concatenate([rgb.clip(0, 1), al], axis=2) * 255).astype(np.uint8), 'RGBA')


# the gush: a head of liquid acid low over the ground, a tapering tail and drops behind
W, H, GX, GY, SS, Z = 180, 140, 90, 90, 3, 20
cycles = []
rnd = np.random.default_rng(2)
for d in range(16):
    vx, vy = direction_vector(d)
    fr = []
    for t in range(6):
        cb = np.zeros((H * SS, W * SS, 4), np.float32); cg = np.zeros((H * SS, W * SS, 3), np.float32)
        rb = np.zeros_like(cb); rg = np.zeros_like(cg)
        _stamp(cb, GX * SS, GY * SS, 16 * SS, DARK, 0.3, False, flat=2.2)              # shadow
        for j in range(60):                                                            # the body, head to tail
            f = j / 59
            back = f * 4.0                                                             # ft behind the head
            wob = 0.25 * math.sin(f * 7 + t * 1.05)
            x = GX + (-vx * back - vy * wob) * PX_FT_X
            y = GY + (-vy * back + vx * wob) * PX_FT_Y - (Z + 6 * f)
            r = (9 * (1 - f) ** 0.7 + 2) * SS
            _stamp(rb, x * SS, y * SS, r * 1.3, DKGREEN, 0.95, False, hard=True, union=True)
            col = GREEN if (math.sin(f * 9 - t * 1.05) > -0.3) else GREEN * 0.3
            _stamp(rg, x * SS, y * SS, r * 0.75, col, 0.85, True, hard=True, union=True)
        hx, hy = GX * SS, (GY - Z) * SS
        _stamp(rg, hx - 3 * SS, hy - 3 * SS, 3 * SS, HOT, 0.8, True, hard=True, union=True)
        a = rb[..., 3:]; cb = rb + cb * (1 - a); cg += rg
        for k in range(7):                                                              # drops
            f = (k / 7 + t / 6) % 1
            back = 0.5 + f * 4
            side = (k - 3) * 0.22
            x = GX + (-vx * back - vy * side) * PX_FT_X
            y = GY + (-vy * back + vx * side) * PX_FT_Y - (Z - 10 * f)
            _stamp(cb, x * SS, y * SS, 2.6 * SS, DARK, 0.9, False, hard=True)
            _stamp(cg, x * SS, y * SS, 1.6 * SS, GREEN if k % 3 else YEL * 0.0 + GREEN * 0.5, 0.9, True, hard=True)
        fr.append(combine(cb.reshape(H, SS, W, SS, 4).mean(axis=(1, 3)), cg.reshape(H, SS, W, SS, 3).mean(axis=(1, 3))))
    cycles.append(fr)
write_rgba_bam(P('bam', 'ny#bplt.bam'), W, H, GX, GY, cycles)

# the lake projectile: the gush as its travel, the pool as its explosion animation
p = bytearray(open(P('pro', 'ny#bpolp.pro'), 'rb').read())
p[0x104:0x10c] = b'NY#BPLT'.ljust(8, b'\0')
struct.pack_into('<I', p, 0x100, 1)                                       # transparent (palette alpha)
p[0x217] = 0xFE; p[0x218] = 0xBF; p[0x21a] = 0x4F                         # no explosion drawn (as Plant Growth's)
p[0x21c:0x224] = bytes(8)
p[0x228:0x230] = b'NY#BPLW'.ljust(8, b'\0')                               # the puddles, scattered (CLOUD.PRO's puffs)
open(P('pro', 'ny#bpolp.pro'), 'wb').write(p)
# NY#BPOL plays the pool once, at the target point, for the lake's whole life
# (opcode 215 on the disciple, parameter 2 = at the target point; given with
# the roots and the insects, before his immunity to NY#BPOL)
LIFE = p[0x216] * struct.unpack_from('<H', p, 0x210)[0] // 15          # pulses x frequency (ticks) -> s
s = bytearray(open(P('spl', 'ny#bpol.spl'), 'rb').read())
ho, hc, eo = struct.unpack_from('<IHI', s, 0x64)
heads = []; fx = []
for h in range(hc):
    hb = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28]); n, i = struct.unpack_from('<HH', hb, 0x1e)
    el = [bytearray(s[eo + k_ * 0x30: eo + (k_ + 1) * 0x30]) for k_ in range(i, i + n)]
    out = []
    for e in el:
        op = struct.unpack_from('<H', e, 0)[0]; res = bytes(e[0x14:0x1c]).split(b'\0')[0]
        if (op == 148 and res == b'NY#BPLK') or (op == 215 and res == b'NY#BPLV'):
            continue                                                         # the former black zone; idempotent
        out.append(e)
        if op == 148 and res == b'NY#BPLS':
            e2 = bytearray(e); struct.pack_into('<HBBiIBBI', e2, 0, 215, 1, 0, 0, 2, 0, 0, LIFE)
            e2[0x14:0x1c] = b'NY#BPLV\0'; out.append(e2)
    struct.pack_into('<HH', hb, 0x1e, len(out), len(fx)); heads.append(bytes(hb)); fx += out
base = bytearray(s[:ho]); struct.pack_into('<I', base, 0x6a, ho + hc * 0x28)
open(P('spl', 'ny#bpol.spl'), 'wb').write(bytes(base) + b''.join(heads) + b''.join(bytes(e) for e in fx))
print('pool life', LIFE, 's')
print('ok')
