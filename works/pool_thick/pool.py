"""Meta-Breath: Pool, a thick pool of acid (2026-12-11, preview): a viscous
sheet of black and green acid, 15 ft. around the target point, its edge
slowly creeping, dark currents swirling in it, bubbles swelling and
bursting, glossy highlights. Looping. frames() -> RGBA frames W x H, the
centre at (CX, CY)."""
import math
import numpy as np

W, H = 440, 340
CX, CY = 220, 170
RX, RY = 192, 144                     # 15 ft. (the area: 192 px)
N = 75                                # 5 s at 15 fps: one pulse of the lake
GREEN = np.array([0.42, 0.95, 0.12]); DK = np.array([0.03, 0.06, 0.02]); MID = np.array([0.10, 0.30, 0.05])
HOT = np.array([0.85, 1.0, 0.6])


def frames(seed=8, W=W, H=H, CX=CX, CY=CY, RX=RX, RY=RY, nb=40, rb=(8, 20), nf=1.0, gloss=0.18, dark=False):
    global GREEN, DK, MID
    G0, D0, M0 = GREEN, DK, MID
    if dark:                                   # a black puddle: tar-like, a dull green sheen
        GREEN, DK, MID = np.array([0.16, 0.26, 0.10]), np.array([0.015, 0.015, 0.012]), np.array([0.05, 0.06, 0.04])
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    u, v = (xx - CX) / RX, (yy - CY) / RY
    uf, vf = u * nf, v * nf
    rr = np.sqrt(u * u + v * v); th = np.arctan2(v, u)
    ph = rnd.uniform(0, 2 * math.pi, 12)
    bubbles = [dict(x=rnd.uniform(-0.8, 0.8), y=rnd.uniform(-0.8, 0.8), t0=rnd.integers(0, N), r=rnd.uniform(*rb))
               for _ in range(nb)]
    bubbles = [b for b in bubbles if b['x'] ** 2 + b['y'] ** 2 < 0.7]
    out = []
    for t in range(N):
        w = 2 * math.pi * t / N
        # the edge: lobed, creeping
        edge = 0.97 + 0.035 * np.sin(3 * th + ph[0] + w) + 0.025 * np.sin(7 * th + ph[1] - w) + 0.015 * np.sin(13 * th + ph[2] + 2 * w)
        inside = np.clip((edge - rr) * 18, 0, 1)
        rim = np.clip(1 - np.abs(edge - rr - 0.04) * 22, 0, 1)
        # currents: swirling noise, looping in time
        wu = uf + 0.35 * np.sin(3 * vf + w + ph[6]); wv = vf + 0.35 * np.cos(3 * uf - w + ph[7])   # domain warp
        n = (0.5 * np.sin(4 * wu + 2 * np.sin(3 * wv + w) + ph[3]) + 0.3 * np.sin(6 * wv - 2 * np.cos(4 * wu - w) + ph[4])
             + 0.2 * np.sin(10 * (wu - wv) + 2 * w + ph[5]))
        n = 0.5 + 0.5 * n
        col = DK[None, None] * (1 - n[..., None]) + MID[None, None] * n[..., None]
        bright = np.clip((n - 0.74) * 3.5, 0, 1)[..., None]              # glowing green currents
        col = col * (1 - bright) + GREEN[None, None] * bright
        # gloss: a soft light band, top-left
        gl = np.clip(1 - np.abs(u * 0.7 + v - (-0.45 + 0.05 * math.sin(w))) * 6, 0, 1) * np.clip(0.9 - rr, 0, 1)
        col = col + HOT[None, None] * (gl[..., None] * gloss)
        # thick rim: darker, then a thin lit lip
        col = col * (1 - rim[..., None] * 0.3) + GREEN[None, None] * (rim[..., None] * 0.25)
        alpha = inside * 0.92
        # bubbles: swell, then burst into a ring
        for b in bubbles:
            age = (t - b['t0']) % N
            if age > 12:
                continue
            bx, by = CX + b['x'] * RX, CY + b['y'] * RY
            if age < 8:
                r = b['r'] * (0.3 + 0.7 * age / 7)
                d2 = ((xx - bx) ** 2 + ((yy - by) * 1.3) ** 2) / (r * r)
                m = np.clip((1 - d2) * 3, 0, 1)[..., None]
                bc = GREEN * 0.7 + HOT * 0.3 * np.clip(1 - ((xx - bx + r * 0.35) ** 2 + (yy - by + r * 0.35) ** 2) / (r * r * 0.12), 0, 1)[..., None]
                col = col * (1 - m) + (MID * 0.7 + bc * 0.5) * m                  # the dome
                ring = np.clip(1 - np.abs(np.sqrt(d2) - 1.05) * 5, 0, 1)[..., None]
                col = col * (1 - ring * 0.9)                                       # its dark foot
            else:
                k = (age - 8) / 4
                r = b['r'] * (1 + 1.2 * k)
                d = np.sqrt((xx - bx) ** 2 + ((yy - by) * 1.3) ** 2)
                ring = (np.clip(1 - np.abs(d - r) / 2.0, 0, 1) * (1 - k))[..., None]
                col = col * (1 - ring) + GREEN * ring
        rgba = np.concatenate([np.clip(col, 0, 1), alpha[..., None]], axis=2)
        out.append((rgba * 255).astype(np.uint8))
    GREEN, DK, MID = G0, D0, M0
    return out


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    fr = frames(); imgs = []
    for f in fr:
        g = Image.new('RGBA', (W, H), (58, 48, 36, 255))
        g.alpha_composite(Image.fromarray(f, 'RGBA'))
        d = ImageDraw.Draw(g); d.rectangle((CX + 110, CY - 40, CX + 122, CY + 10), fill=(120, 110, 140))
        imgs.append(g.convert('RGB'))
    imgs[0].save(sys.argv[1], save_all=True, append_images=imgs[1:], duration=67, loop=0)
    s = Image.new('RGB', (W * 2, H)); s.paste(imgs[0], (0, 0)); s.paste(imgs[16], (W, 0)); s.save(sys.argv[1].replace('.gif', '.png'))
    print('ok')
