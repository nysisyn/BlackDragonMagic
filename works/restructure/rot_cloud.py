"""Rot of Ages' visual (2026-12-03): a small cloud of rot bursting round the
target's head, then dispersing in a few seconds: puffs of necrotic green
drifting outward and up, thinning out, a few motes of dust; 40 RGBA frames
(15 fps: 2.7 s) of 150 x 150, the creature's point (75, 130)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, GX, GY = 150, 150, 75, 130
N = 40
HEAD = (GX, GY - 58)
CORE = np.array((44, 60, 30)); RIM = np.array((140, 172, 80))


def frames(seed=7):
    rnd = random.Random(seed)
    puffs = []
    for _ in range(12):
        a = rnd.uniform(0, 2 * math.pi)
        puffs.append(dict(x=HEAD[0] + math.cos(a) * rnd.uniform(0, 12), y=HEAD[1] + math.sin(a) * rnd.uniform(0, 9),
                          vx=math.cos(a) * rnd.uniform(0.5, 1.3), vy=math.sin(a) * rnd.uniform(0.2, 0.7) - rnd.uniform(0.15, 0.45),
                          r=rnd.uniform(7, 12), g=rnd.uniform(1.6, 2.6), d=rnd.randint(0, 3)))
    motes = [dict(x=HEAD[0] + rnd.uniform(-8, 8), y=HEAD[1] + rnd.uniform(-6, 6), vx=rnd.uniform(-1.8, 1.8),
                  vy=rnd.uniform(-1.6, 0.6)) for _ in range(18)]
    noise = np.asarray(Image.effect_noise((W, H), 80).filter(ImageFilter.GaussianBlur(3)), 'float32')
    noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-6)
    out = []
    for f in range(N):
        dens = np.zeros((H, W), 'float32')
        for p in puffs:
            t = f - p['d']
            if t < 0: continue
            k = t / (N - p['d'])
            burst = min(1, (t + 1) / 4)
            r = p['r'] * burst * (1 + (p['g'] - 1) * k)
            x = p['x'] + p['vx'] * t; y = p['y'] + p['vy'] * t
            blob = Image.new('L', (W, H)); ImageDraw.Draw(blob).ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=255)
            blob = np.asarray(blob.filter(ImageFilter.GaussianBlur(max(1.5, r * 0.45))), 'float32') / 255
            dens = np.maximum(dens, blob * (1 - k) ** 1.4)
        dens *= 0.55 + 0.6 * noise                         # ragged, wispy
        a = np.clip(dens * 1.8, 0, 0.92)
        col = CORE + (RIM - CORE) * np.clip(noise * 1.2 - dens * 0.3, 0, 1)[..., None]
        im = Image.fromarray(np.dstack([col, a[..., None] * 255]).clip(0, 255).astype('uint8'), 'RGBA')
        d = ImageDraw.Draw(im)
        for m in motes:
            if f < 3: continue
            al = int(230 * max(0, 1 - f / N))
            d.point((m['x'] + m['vx'] * f, m['y'] + m['vy'] * f + 0.03 * f * f), fill=(150, 160, 100, al))
        out.append(im)
    return out
