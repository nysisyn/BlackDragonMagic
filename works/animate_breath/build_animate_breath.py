"""Meta-Breath: Animation (level 9; 2026-12-24): the liquid dragon's files.
Built from the game's black dragon animation (MDR2, extracted by hand into
game/mdr2/, not in the repository), recoloured as living black dragon acid
(dragon.living: flowing shine, rippling outline, glow and bubbles in its
chest, glowing eyes), a third of its size, dripping; its death a burst into
a pool in the line breath's style (burst.Burst).
  - NY#DG1 / NY#DG1E / NY#DG2 / NY#DG2E: the animation, BG1-style monster
    (monster_old, as the game's slimes MSLI): G1 walk, stand, ready, hit,
    die, twitch (its corpse: nothing); G2 three attacks; directions S, SW,
    W, NW, N in G*, NE, E, SE (mirrored) in G*E;
  - NY#DRIS (BAM + VVC): its rising, a pool and a surging column of acid;
  - icons NY#BANIB / C (provisional).
Usage: build_animate_breath.py"""
import math, os, struct, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, HERE)
from dragon import living
from burst import Burst, YEL
import bamw

SC = 0.33
SRCDIR = {0: (0, False), 1: (2, False), 2: (4, False), 3: (6, False), 4: (8, False),   # S SW W NW N
          5: (6, True), 6: (4, True), 7: (2, True)}                                    # NE E SE: mirrored
G1 = [('walk', 1, lambda s: s, 12), ('stand', 2, lambda s: s, 14), ('ready', 2, lambda s: 9 + s, 20),
      ('hit', 4, lambda s: s, 6)]
G2 = [('attack1', 3, lambda s: s, 13), ('attack2', 3, lambda s: 9 + s, 13), ('attack3', 3, lambda s: 18 + s, 13)]


def dragon_frame(g, s, cyc, k, mirror, t, drip=None):
    f, gx, gy = living(g, s, cyc, k, t, SC, mirror=mirror)
    if mirror is False:
        pass
    if drip is not None:                                          # drops falling from its belly, looping
        n, seed = drip; rng = np.random.default_rng(seed)
        a = f[..., 3] > 0.5; f = f.copy()
        cols = np.nonzero(a.any(0))[0]
        for j in range(3):
            x = int(rng.choice(cols)); ys = np.nonzero(a[:, x])[0]; y0 = ys.max()
            ph = (k / n + j / 3 + rng.uniform(0, 0.3)) % 1
            y = y0 + (gy - y0) * ph
            if 0 <= int(y) < f.shape[0] - 1 and gy - y0 > 4:
                cv2.circle(f, (x, int(y)), 1, (float(YEL[0]), float(YEL[1]), float(YEL[2]), 1.0), -1, cv2.LINE_AA)
    return f, gx, gy


def burst_frames(fr0, n=52, W=320, H=230, FX=160, FY=170):
    """its death, drawn twice (black and grey grounds) to recover the alpha"""
    out = []
    bs = [Burst(fr0[0], fr0[1], fr0[2], FX, FY), Burst(fr0[0], fr0[1], fr0[2], FX, FY)]
    for t in range(n):
        B = bs[0].draw(np.zeros((H, W, 3), np.float32), t)
        Gr = bs[1].draw(np.full((H, W, 3), 0.5, np.float32), t)
        a = np.clip(1 - 2 * (Gr - B).mean(2), 0, 1)
        lum = B.max(2); a = np.maximum(a, np.clip(lum * 1.1, 0, 1) * (a < 0.5))      # its glow: brightness as opacity
        col = np.where(a[..., None] > 1e-3, B / np.maximum(a[..., None], 1e-3), 0)
        out.append((np.dstack([np.clip(col, 0, 1), a]).astype(np.float32), FX, FY))
    return out


def build():
    frames = []; cache = {}

    def add(f): frames.append(f); return len(frames) - 1
    for E in (False, True):
        files = {}
        # G1: walk, stand, ready, hit, die, twitch; 8 cycles each (5 in G1, 3 in G1E)
        cycles = []
        fr_list = []

        def addf(f): fr_list.append(f); return len(fr_list) - 1
        die_shared = None
        for act, g, cfun, n in G1:
            for d in range(8):
                if (d >= 5) != E: cycles.append([]); continue
                s, mir = SRCDIR[d]; idx = []
                for k in range(n):
                    drip = (n, 100 * d + len(cycles)) if act in ('walk', 'stand', 'ready') else None
                    idx.append(addf(dragon_frame(g, s, cfun(s), k, mir, k / 15, drip)))
                cycles.append(idx)
        # die: its burst (the first frames show its body: per direction), then the pool (shared)
        for d in range(8):
            if (d >= 5) != E: cycles.append([]); continue
            s, mir = SRCDIR[d]
            bf = burst_frames(living(2, s, s, 0, 0, SC, mirror=mir))
            if die_shared is None: die_shared = [addf(f) for f in bf[3:]]
            cycles.append([addf(f) for f in bf[:3]] + die_shared)
        empty = addf((np.zeros((1, 1, 4), np.float32), 0, 0))
        for d in range(8):                                        # twitch: its corpse, nothing
            cycles.append([empty] if (d >= 5) == E else [])
        name = 'ny#dg1e' if E else 'ny#dg1'
        sz = bamw.write(P('bam', name + '.bam'), fr_list, cycles); print(name, len(fr_list), 'frames', sz, 'bytes')
        # G2: three attacks
        cycles = []; fr_list = []
        for act, g, cfun, n in G2:
            for d in range(8):
                if (d >= 5) != E: cycles.append([]); continue
                s, mir = SRCDIR[d]
                cycles.append([addf(dragon_frame(g, s, cfun(s), k, mir, k / 15)) for k in range(n)])
        name = 'ny#dg2e' if E else 'ny#dg2'
        sz = bamw.write(P('bam', name + '.bam'), fr_list, cycles); print(name, len(fr_list), 'frames', sz, 'bytes')


def rise(n=24, W=220, H=220, FX=110, FY=170, lead=15):
    """its rising: a pool spreads, a column of acid surges up and falls back
    as the dragon appears (it is invisible its first second: opcode 66)"""
    out = []
    for t in range(n):
        B = np.zeros((H, W, 3), np.float32); A = np.zeros((H, W), np.float32)
        u = min(1, t / 7); rx, ry = int(70 * u) + 1, int(24 * u) + 1
        fade = 1 - max(0, (t - 16) / 8)
        m = np.zeros((H, W), np.float32)
        cv2.ellipse(m, (FX, FY), (rx, ry), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        h = 130 * math.sin(math.pi * min(1, max(0, (t - 3) / 16)))                 # the column
        if h > 2:
            w = 22 + 8 * math.sin(t * 0.9)
            pts = []
            for i in range(30):
                v = i / 29; yy = FY - h * v
                ww = w * (1 - 0.55 * v) * (1 + 0.15 * math.sin(v * 9 + t))
                pts.append((FX - ww + 3 * math.sin(v * 6 + t * 0.7), yy))
            for i in range(29, -1, -1):
                v = i / 29; yy = FY - h * v
                ww = w * (1 - 0.55 * v) * (1 + 0.15 * math.sin(v * 9 + t + 1))
                pts.append((FX + ww + 3 * math.sin(v * 6 + t * 0.7), yy))
            cv2.fillPoly(m, [np.array(pts, np.int32)], 1.0, cv2.LINE_AA)
            cv2.circle(m, (int(FX + 3 * math.sin(6 + t * 0.7)), int(FY - h)), int(w * 0.55), 1.0, -1, cv2.LINE_AA)
        m = cv2.GaussianBlur(m, (0, 0), 1.0)
        d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
        edge = np.exp(-d / 4.5)[..., None] * 0.95
        col = np.array([0.012, 0.015, 0.006], np.float32) * (1 - edge) + YEL * edge
        out.append((np.dstack([col, m * 0.97 * fade]).astype(np.float32), FX, FY))
    blank = (np.zeros((1, 1, 4), np.float32), 0, 0)                 # its first second: the breath still flows
    return [blank] * lead + out


def icon():
    saved = sys.argv[:]; sys.argv = ['x', MOD, MOD]
    sys.path.insert(0, P('works', 'restructure'))
    from breath_icons import finish, plate, S, Y
    from build_heritage import write_icon
    sys.argv = saved
    from PIL import Image
    f, gx, gy = living(2, 4, 4, 0, 0, 0.5, mirror=True)
    m = (f[..., 3] > 0.5).astype(np.uint8) * 255
    ys, xs = np.nonzero(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    sil = Image.fromarray(m, 'L'); sil.thumbnail((S - 16, S - 16), Image.LANCZOS)
    im = Image.new('RGBA', (S, S)); glyph = Image.new('RGBA', sil.size, Y)
    im.paste(glyph, ((S - sil.width) // 2, (S - sil.height) // 2), sil)
    c = finish(im, Image.new('RGBA', (S, S))); c.save(P('works', 'icons', 'ny#banic.png'))
    b = plate(); g = c.copy(); g.thumbnail((25, 25), Image.NEAREST)
    b.alpha_composite(g, ((b.width - g.width) // 2, (b.height - g.height) // 2)); b.save(P('works', 'icons', 'ny#banib.png'))
    write_icon(P('bam', 'ny#banic.bam'), c); write_icon(P('bam', 'ny#banib.bam'), b)


if __name__ == '__main__':
    if 'rise' in sys.argv or 'all' in sys.argv:
        r = rise(); bamw.write(P('bam', 'ny#dris.bam'), r, [list(range(len(r)))])
        v = bytearray(open(P('vvc', 'ny#bsph.vvc'), 'rb').read()); v[0x08:0x10] = b'NY#DRIS\0'
        struct.pack_into('<I', v, 0x34, 15); open(P('vvc', 'ny#dris.vvc'), 'wb').write(v)
    if 'icon' in sys.argv or 'all' in sys.argv: icon()
    if 'anim' in sys.argv or 'all' in sys.argv: build()
    print('ok')
