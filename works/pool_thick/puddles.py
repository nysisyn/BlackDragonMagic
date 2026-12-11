"""Meta-Breath: Pool, from scratch (2026-12-11): a natural acid spill on the
ground, built from many small fluid puddles (metaballs) that merge into
pools where they touch, thin and broken at the edges, like the game's
Grease. A thin film, partly transparent (the ground shows through), black
and dark green, soft glints drifting on it, now and then a ripple or a
small bubble. Looping; frames() -> RGBA W x H, centre (CX, CY)."""
import math
import numpy as np

W, H, CX, CY = 440, 340, 220, 170
RX, RY = 192, 144                    # 15 ft.
N = 75                               # one pulse (5 s at 15 fps)


def frames(seed=5):
    rnd = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # the small puddles: many, bigger toward the middle
    blobs = []
    for i in range(190):
        a = rnd.uniform(0, 2 * math.pi)
        r = math.sqrt(rnd.uniform(0, 1)) * 0.88 if i < 120 else rnd.uniform(0.8, 0.95)   # a ring of puddles at the edge
        s = (max(0.45, 1.15 - r) * rnd.uniform(16, 32)) if i < 120 else rnd.uniform(7, 13)
        blobs.append((CX + math.cos(a) * r * RX, CY + math.sin(a) * r * RY, s, rnd.uniform(0.6, 1.4), rnd.uniform(0, 6.3)))
    ph = rnd.uniform(0, 6.3, 8)
    glints = [(rnd.uniform(-0.8, 0.8), rnd.uniform(-0.8, 0.8), rnd.uniform(0, 6.3)) for _ in range(26)]
    ripples = [(rnd.uniform(-0.7, 0.7), rnd.uniform(-0.7, 0.7), int(rnd.integers(0, N)), rnd.uniform(6, 14)) for _ in range(9)]
    out = []
    for t in range(N):
        w = 2 * math.pi * t / N
        f = np.zeros((H, W), np.float32)
        for bx, by, s, el, p in blobs:                       # metaball field, edges breathing a little
            ss = s * (1 + 0.05 * math.sin(w + p))
            f += np.exp(-(((xx - bx) / (ss * el)) ** 2 + ((yy - by) / (ss * 0.75 / el)) ** 2))
        # the spill fills the area: puddles reach its edge, never past it
        uu, vv = (xx - CX) / RX, (yy - CY) / RY
        rr = np.sqrt(uu * uu + vv * vv)
        cover = np.clip((f - 0.45) * 12, 0, 1) * np.clip((1 - rr) * 50, 0, 1)
        depth = np.clip((f - 0.45) / 1.2, 0, 1)             # thicker where puddles merge
        u, v = (xx - CX) / RX, (yy - CY) / RY
        n = 0.5 + 0.5 * (0.6 * np.sin(5 * u + 2 * np.sin(4 * v + w) + ph[0]) + 0.4 * np.sin(7 * v - 2 * np.cos(5 * u - w) + ph[1]))
        dark = np.array([0.012, 0.02, 0.01]); green = np.array([0.09, 0.32, 0.04])
        mix = np.clip((n - 0.35) * 1.6, 0, 1)[..., None] * 0.8
        col = dark * (1 - mix) + green * mix
        alpha = cover * (0.62 + 0.33 * depth)                # thin film at the edges, thicker inside
        # a lit edge where the film ends
        edge = np.clip(1 - np.abs(f - 0.55) * 8, 0, 1) * 0.5
        col = col + np.array([0.15, 0.30, 0.08]) * edge[..., None]
        # soft glints drifting
        for gx, gy, gp in glints:
            x = CX + (gx + 0.03 * math.sin(w + gp)) * RX; y = CY + (gy + 0.03 * math.cos(w + gp)) * RY
            g = np.exp(-(((xx - x) / 6) ** 2 + ((yy - y) / 2.2) ** 2)) * (0.5 + 0.5 * math.sin(w * 2 + gp)) * cover
            col = col + np.array([0.5, 0.75, 0.35]) * (g * 0.8)[..., None]
        # ripples, now and then
        for rx_, ry_, t0, rmax in ripples:
            age = (t - t0) % N
            if age > 14: continue
            k = age / 14; x = CX + rx_ * RX; y = CY + ry_ * RY
            d = np.sqrt((xx - x) ** 2 + ((yy - y) / 0.7) ** 2)
            ring = np.clip(1 - np.abs(d - rmax * k * 1.5) / 1.5, 0, 1) * (1 - k) * cover
            col = col + np.array([0.25, 0.5, 0.15]) * (ring * 0.6)[..., None]
        rgba = np.concatenate([np.clip(col, 0, 1), alpha[..., None]], axis=2)
        out.append((rgba * 255).astype(np.uint8))
    return out


if __name__ == '__main__':
    import sys
    from PIL import Image, ImageDraw
    fr = frames(); imgs = []
    for f in fr:
        g = Image.new('RGBA', (W, H), (82, 70, 52, 255))
        # a little ground texture, to see the film's transparency
        tex = (np.random.default_rng(0).random((H, W, 1)) * 18).astype(np.uint8)
        g = Image.fromarray(np.concatenate([np.clip(np.array(g)[..., :3].astype(int) - tex, 0, 255).astype(np.uint8), np.full((H, W, 1), 255, np.uint8)], axis=2), 'RGBA')
        g.alpha_composite(Image.fromarray(f, 'RGBA'))
        d = ImageDraw.Draw(g); d.rectangle((CX + 90, CY - 50, CX + 102, CY), fill=(120, 110, 140))
        imgs.append(g.convert('RGB').resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS))
    imgs[0].save(sys.argv[1], save_all=True, append_images=imgs[1:], duration=67, loop=0)
    imgs[20].save(sys.argv[1].replace('.gif', '.png')); print('ok')
