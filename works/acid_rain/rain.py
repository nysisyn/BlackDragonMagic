"""Meta-Breath: Rain in the Breath Weapon's colours (2026-12-11): liquid
drops of green and yellow acid edged with black, falling slanted and
splashing into small black-and-green puddles. One patch of rain, as the
engine scatters it over the area (spread animation): black layer (alpha)
and glow layer (blended), 25 frames, to be doubled (slow_bam) like the
IWD rain it replaces. patch() -> (black frames, glow frames), W x H, the
ground point at (GX, GY)."""
import math, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'line_breath', 'source'))
from stream import _stamp, GREEN, YEL, HOT, DARK, DKGREEN

W, H, GX, GY = 150, 170, 75, 140
SS = 3
N = 25
FALL = 5                       # frames from the top to the ground


def patch(seed=11):
    rnd = np.random.default_rng(seed)
    drops = []
    for i in range(16):
        drops.append(dict(t0=rnd.uniform(-4, N - FALL - 6), x=rnd.uniform(-55, 55), y=rnd.uniform(-22, 22),
                          h=rnd.uniform(110, 135), col=GREEN if rnd.random() < 0.7 else GREEN * 0.55, r=rnd.uniform(1.2, 1.8),
                          black=rnd.random() < 0.35))
    blacks, glows = [], []
    for t in range(N):
        cb = np.zeros((H * SS, W * SS, 4), np.float32)
        cg = np.zeros((H * SS, W * SS, 3), np.float32)
        for d in drops:
            age = t - d['t0']
            gx, gy = (GX + d['x']) * SS, (GY + d['y']) * SS
            if 0 <= age < FALL:                                  # falling: a slanted streak
                z = d['h'] * (1 - age / FALL)
                hx, hy = gx + z * 0.18 * SS, gy - z * SS
                for j in range(20):
                    f = j / 19
                    x, y = hx + f * 4 * SS, hy - f * 24 * SS
                    rr = d['r'] * (1 - 0.45 * f) * SS
                    _stamp(cb, x, y, rr * 1.6, DARK, 0.85 * (1 - f * 0.5), False, hard=True, union=True)
                    if not d['black']:
                        _stamp(cg, x, y, rr, d['col'], 0.8 * (1 - f * 0.6), True, hard=True, union=True)
                if not d['black']:
                    _stamp(cg, hx - rr * 0.3, hy - rr * 0.3, d['r'] * 0.45 * SS, HOT, 0.6, True, hard=True)
            elif FALL <= age < FALL + 10:                        # the splash, then a puddle
                k = (age - FALL) / 9
                if k < 0.5:                                      # a crown of drops
                    for j in range(6):
                        a = j * math.pi / 3 + 0.3
                        rr = (3 + 9 * k) * SS
                        x, y = gx + math.cos(a) * rr, gy + math.sin(a) * rr * 0.5 - math.sin(k * math.pi * 2) * 6 * SS
                        _stamp(cb, x, y, 1.6 * SS, DARK, 0.85, False, hard=True)
                        if not d['black']:
                            _stamp(cg, x, y, 1.0 * SS, d['col'], 0.8, True, hard=True)
                pr = (3 + 4 * min(1, k * 2)) * SS
                fade = 1 - max(0, k - 0.4) / 0.6
                _stamp(cb, gx, gy, pr * 1.4, DARK, 0.8 * fade, False, hard=True, flat=2.0)
                if not d['black']:
                    _stamp(cg, gx, gy, pr * 0.9, GREEN, 0.45 * fade, True, hard=True, flat=2.0)
        cb = cb.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
        cg = np.clip(cg.reshape(H, SS, W, SS, 3).mean(axis=(1, 3)), 0, 1)
        blacks.append(cb); glows.append(cg)
    return blacks, glows


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    blacks, glows = patch()
    # preview: the engine scatters patches over 20 ft. (ellipse 200 x 150 px), random starts
    rnd = np.random.default_rng(1)
    CW, CH = 520, 420; cx0, cy0 = 260, 250
    inst = []
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.uniform(0, 1))
        inst.append((int(cx0 + math.cos(a) * r * 190), int(cy0 + math.sin(a) * r * 140), int(rnd.integers(0, N))))
    imgs = []
    for t in range(2 * N):
        can = np.zeros((CH, CW, 3), np.float32); can[:] = (0.24, 0.20, 0.15)
        gl = np.zeros_like(can)
        for x0, y0, s0 in sorted(inst, key=lambda v: v[1]):
            f = (t // 2 + s0) % N
            b, g = blacks[f], glows[f]
            x, y = x0 - GX, y0 - GY
            ys, xs = slice(max(0, y), min(CH, y + H)), slice(max(0, x), min(CW, x + W))
            bb = b[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]
            can[ys, xs] = can[ys, xs] * (1 - bb[..., 3:]) + bb[..., :3]
            gl[ys, xs] += g[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]
        im = Image.fromarray((np.clip(can + gl, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im); d.ellipse((cx0 - 200, cy0 - 150, cx0 + 200, cy0 + 150), outline=(120, 100, 80))
        d.rectangle((cx0 - 6, cy0 - 50, cx0 + 6, cy0), fill=(120, 110, 140))
        imgs.append(im.resize((CW * 2, CH * 2), Image.LANCZOS))
    imgs[0].save(sys.argv[1], save_all=True, append_images=imgs[1:], duration=67, loop=0)
    sh = Image.new('RGB', (CW * 2 * 2, CH * 2)); sh.paste(imgs[10], (0, 0)); sh.paste(imgs[30], (CW * 2, 0))
    sh.thumbnail((1400, 700)); sh.save(sys.argv[1].replace('.gif', '.png')); print('ok')
