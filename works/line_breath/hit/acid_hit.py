"""Acid splash on a creature hit by the Breath Weapon (2026-12-11): the
stream's colours (green, yellow, black), a burst of acid against the body,
drops flying off and falling, runs of acid down the body, a little smoke.
frames() -> RGBA frames W x H, the feet at (GX, GY)."""
import math, sys, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'source'))
from stream import _stamp, GREEN, YEL, HOT, DARK, DKGREEN

W, H, GX, GY = 110, 120, 55, 105
SS = 3
N = 14                      # 15 fps: ~1 s
CH = 42                     # impact height above the feet (px)


def frames(seed=5):
    rnd = np.random.default_rng(seed)
    drops = [dict(a=rnd.uniform(0, 2 * math.pi), v=rnd.uniform(2.0, 4.5), up=rnd.uniform(-1.0, 2.6),
                  r=rnd.uniform(1.2, 2.6), col=(GREEN, YEL, None)[rnd.integers(0, 3)]) for _ in range(26)]
    runs = [dict(x=rnd.uniform(-8, 8), y=rnd.normal(0, 3), v=rnd.uniform(1.8, 3.2), r=rnd.uniform(1.1, 1.8),
                 col=GREEN if rnd.random() < 0.6 else YEL) for _ in range(7)]
    out = []
    for t in range(N):
        k = t / (N - 1)
        cb = np.zeros((H * SS, W * SS, 4), np.float32)
        cg = np.zeros((H * SS, W * SS, 3), np.float32)
        cx, cy = GX * SS, (GY - CH) * SS
        # smoke, rising
        if t >= 3:
            ks = (t - 3) / (N - 3)
            for j in range(3):
                _stamp(cb, cx + (j - 1) * 8 * SS, cy - (6 + 18 * ks) * SS, (7 + 8 * ks) * SS, DKGREEN, 0.35 * (1 - ks), False)
        # the burst: a splat that opens then shrinks
        if t < 6:
            kb = t / 5
            rb = (7 + 12 * math.sin(kb * math.pi * 0.8)) * SS
            _stamp(cb, cx, cy, rb * 1.2, DARK, 0.9 * (1 - kb * 0.7), False, hard=True)
            _stamp(cg, cx, cy, rb * 0.85, GREEN * 0.6 + YEL * 0.4, 0.8 * (1 - kb * 0.8), True, hard=True)
            _stamp(cg, cx - rb * 0.25, cy - rb * 0.25, rb * 0.3, HOT, 0.6 * (1 - kb), True, hard=True)
            for j in range(6):                           # its jagged rim
                aa = j * 1.05 + 0.4
                _stamp(cb, cx + math.cos(aa) * rb * 0.9, cy + math.sin(aa) * rb * 0.7, rb * 0.35, DARK, 0.85 * (1 - kb * 0.7), False, hard=True)
                _stamp(cg, cx + math.cos(aa) * rb * 0.9, cy + math.sin(aa) * rb * 0.7, rb * 0.22, GREEN, 0.7 * (1 - kb * 0.8), True, hard=True)
        # runs of acid down the body
        for rn in runs:
            if t < 2:
                continue
            ty = rn['y'] + rn['v'] * (t - 2)
            fade = 1 if t < N - 4 else (N - 1 - t) / 3
            L = min(ty - rn['y'], 14)
            for j in range(int(L / 0.7) + 1):
                yy = ty - j * 0.7
                _stamp(cb, cx + rn['x'] * SS, cy + yy * SS, rn['r'] * 1.5 * SS, DARK, 0.8 * fade, False, hard=True, union=True)
                _stamp(cg, cx + rn['x'] * SS, cy + yy * SS, rn['r'] * 0.8 * SS, rn['col'], 0.7 * fade, True, hard=True, union=True)
        # drops thrown off, falling
        for d in drops:
            x = math.cos(d['a']) * d['v'] * t * 2.2
            y = -d['up'] * t * 2.2 + 0.55 * t * t + math.sin(d['a']) * d['v'] * t * 0.9
            if cy / SS + y > GY + 4:
                continue
            fade = 1 if t < N - 4 else (N - 1 - t) / 3
            px, py = cx + x * SS, cy + y * SS
            _stamp(cb, px, py, d['r'] * (1.3 if d['col'] is not None else 0.9) * SS, DARK, 0.9 * fade, False, hard=True)
            if d['col'] is not None:
                _stamp(cg, px, py, d['r'] * SS, d['col'], 0.9 * fade, True, hard=True)
        # combine: one RGBA layer (the glow over the black)
        cb = cb.reshape(H, SS, W, SS, 4).mean(axis=(1, 3))
        cg = np.clip(cg.reshape(H, SS, W, SS, 3).mean(axis=(1, 3)), 0, 1)
        a = cb[..., 3:]
        rgb_b = np.where(a > 1e-4, cb[..., :3] / np.maximum(a, 1e-4), 0)
        ga = np.clip(cg.max(axis=2, keepdims=True) * 1.4, 0, 1)
        rgb = rgb_b * (1 - ga) + np.where(ga > 1e-4, cg / np.maximum(ga, 1e-4), 0).clip(0, 1) * ga
        alpha = np.clip(a + ga * (1 - a), 0, 1)
        out.append((np.concatenate([rgb, alpha], axis=2) * 255).astype(np.uint8))
    return out


if __name__ == '__main__':
    from PIL import Image, ImageDraw
    fr = frames(); imgs = []
    for f in fr:
        g = Image.new('RGBA', (W, H), (58, 48, 36, 255)); d = ImageDraw.Draw(g)
        d.ellipse((GX - 16, GY - 7, GX + 16, GY + 7), outline=(200, 60, 60, 255), width=1)
        d.rectangle((GX - 7, GY - 60, GX + 7, GY), fill=(120, 110, 140, 255))
        g.alpha_composite(Image.fromarray(f, 'RGBA'))
        imgs.append(g.convert('RGB').resize((W * 4, H * 4), Image.LANCZOS))
    imgs[0].save(sys.argv[1], save_all=True, append_images=imgs[1:], duration=67, loop=0)
    s = Image.new('RGB', (W * 4 * 4, H * 4))
    for j, i in enumerate((1, 3, 6, 10)): s.paste(imgs[i], (j * W * 4, 0))
    s.thumbnail((1400, 500)); s.save(sys.argv[1].replace('.gif', '.png')); print('ok')
