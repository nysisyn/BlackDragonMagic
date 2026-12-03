"""Noxious Gas's drawings (2026-12-03), RGBA frames, 160 x 170, the
creature's point (80, 145):
  burst(): a bubble of swamp gas swelling under the target and bursting,
      a spray of yellow-green vapour rising round it (22 frames, 1.5 s);
  cling(): the vapours clinging to the target, wisps slowly circling its
      body, looping without a seam (30 frames, 2 s)."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, GX, GY = 160, 170, 80, 145
DARK = np.array((58, 74, 22)); LIGHT = np.array((176, 190, 70))     # bog yellow-green


def _noise(seed):
    rs = np.random.RandomState(seed)
    n = Image.fromarray((rs.rand(H, W) * 255).astype('uint8')).filter(ImageFilter.GaussianBlur(3))
    n = np.asarray(n, 'float32'); return (n - n.min()) / (n.max() - n.min() + 1e-6)


def _blob(x, y, r, soft=0.45):
    b = Image.new('L', (W, H)); ImageDraw.Draw(b).ellipse([x - r, y - r * 0.85, x + r, y + r * 0.85], fill=255)
    return np.asarray(b.filter(ImageFilter.GaussianBlur(max(1.5, r * soft))), 'float32') / 255


def _image(dens, noise, amax=0.88, gain=1.7):
    a = np.clip(dens * gain, 0, amax)
    col = DARK + (LIGHT - DARK) * np.clip(noise * 1.1 - dens * 0.25, 0, 1)[..., None]
    return Image.fromarray(np.dstack([col, a[..., None] * 255]).clip(0, 255).astype('uint8'), 'RGBA')


def _bubble(r, f, ss=4):
    """A smooth bubble of murky gas, drawn 4x larger then reduced (no jagged
    edge): a ball resting on the ground, murky green inside, darker towards the
    middle, a thin light rim, a soft highlight, a faint swirl."""
    w, h = W * ss, H * ss; cx, cy = GX * ss, (GY + 3 - r * 0.8) * ss; R = r * ss   # resting on the ground
    yy, xx = np.mgrid[0:h, 0:w].astype('float32')
    dx = (xx - cx) / R; dy = (yy - cy) / (R * 0.82)
    d2 = dx * dx + dy * dy
    inside = np.clip((1 - d2) * R * 0.6, 0, 1)                       # antialiased edge
    rim = np.clip(1 - np.abs(np.sqrt(d2) - 0.93) * 9, 0, 1) * inside
    hl = np.exp(-(((dx + 0.38) ** 2) + ((dy + 0.42) ** 2)) / 0.035)
    swirl = 0.5 + 0.5 * np.sin(np.arctan2(dy, dx) * 3 + np.sqrt(d2) * 7 - f * 0.9)
    body = 0.30 + 0.32 * d2 + 0.12 * swirl                          # see-through in the middle, denser at the edge
    a = np.clip(body * inside + rim * 0.55 + hl * 0.6 * inside, 0, 0.92)
    col = DARK * (0.75 + 0.35 * swirl[..., None]) + (LIGHT - DARK) * np.clip(rim * 0.9 + hl, 0, 1)[..., None]
    big = Image.fromarray(np.dstack([col, a[..., None] * 255]).clip(0, 255).astype('uint8'), 'RGBA')
    return big.resize((W, H), Image.LANCZOS)


def burst(seed=3):
    rnd = random.Random(seed); noise = _noise(seed); N = 22
    puffs = [dict(a=rnd.uniform(0, 2 * math.pi), v=rnd.uniform(1.2, 2.6), up=rnd.uniform(0.6, 2.0),
                  r=rnd.uniform(7, 12)) for _ in range(14)]
    out = []
    for f in range(N):
        dens = np.zeros((H, W), 'float32')
        if f < 6:                                   # the bubble swells on the ground
            out.append(_bubble(6 + f * 4.5, f)); continue
        t = f - 6; k = t / (N - 6)
        for p in puffs:
            x = GX + math.cos(p['a']) * p['v'] * t * 2.2
            y = GY - 18 + math.sin(p['a']) * p['v'] * t * 0.9 - p['up'] * t * 2.4
            dens = np.maximum(dens, _blob(x, y, p['r'] * (1 + 1.4 * k)) * (1 - k) ** 1.2)
        dens *= 0.55 + 0.6 * noise
        im = _image(dens, noise)
        if t < 3:                                   # the burst: a ring of droplets (drawn 4x, reduced)
            ss = 4; big = Image.new('RGBA', (W * ss, H * ss)); d = ImageDraw.Draw(big); r = 26 + t * 9
            for j in range(14):
                a = 2 * math.pi * j / 14; x = (GX + math.cos(a) * r) * ss; y = (GY - 16 + math.sin(a) * r * 0.6) * ss
                d.ellipse([x - 1.8 * ss, y - 1.5 * ss, x + 1.8 * ss, y + 1.5 * ss], fill=(190, 204, 86, 210 - t * 60))
            im.alpha_composite(big.resize((W, H), Image.LANCZOS))
        out.append(im)
    return out


def cling(seed=5):
    rnd = random.Random(seed); noise = _noise(seed); N = 30
    wisps = [dict(ph=rnd.uniform(0, 2 * math.pi), rx=rnd.uniform(16, 26), h=rnd.uniform(12, 70),
                  r=rnd.uniform(8, 13), sp=rnd.choice((1, 1, 2))) for _ in range(11)]
    out = []
    for f in range(N):
        dens = np.zeros((H, W), 'float32')
        for w in wisps:
            a = w['ph'] + 2 * math.pi * w['sp'] * f / N
            x = GX + math.cos(a) * w['rx']; y = GY - w['h'] + math.sin(a) * w['rx'] * 0.3
            dens = np.maximum(dens, _blob(x, y, w['r']) * (0.55 + 0.45 * math.sin(a * 2 + w['ph']) ** 2))
        shift = np.roll(noise, int(f * W / N) % W, axis=1)     # the texture drifts round too
        dens *= 0.5 + 0.6 * shift
        out.append(_image(dens, shift, amax=0.75, gain=1.3))
    return out
