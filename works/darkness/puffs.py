"""Darkness's clouds, remade (2026-12-21): the projectile's spread animation
NY#SDRKS, which the engine plays without a break for the spell's whole
duration, scattering puffs in the area and starting them again (as Stinking
Cloud's and Cloudkill's), drawn as the thick cloud of works/darkness/
cloud_real.py: billows of cold, faintly violet black, lit faintly from the
top left, churning as they grow, then thinning out.
Same layout as Stinking Cloud's SPCLOUDS: cycle 0 one empty frame; cycles 1,
3, 5 small puffs (23, 34, 18 frames), cycles 2, 4 large ones (33 frames);
each puff grows from the ground, billows, fades. Anchor at the puff's foot.
cycles() -> lists of RGBA frames (PIL), all W x H, anchor (GX, GY)."""
import math
import numpy as np, cv2
from PIL import Image

W, H = 300, 260
GX, GY = 150, 215
S = 1


def fbm(hh, ww, seed, oct=5, base=3):
    r = np.random.default_rng(seed); out = np.zeros((hh, ww), np.float32); amp = 1.0; tot = 0
    for o in range(oct):
        n = r.random((base * 2 ** o + 3, base * 2 ** o + 3)).astype(np.float32)
        out += amp * cv2.resize(n, (ww, hh), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.55
    return (out / tot - 0.5) * 2


def puff(nf, size, seed):
    """One puff's life: nf frames; size = its full radius in px."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    NA, NB = fbm(H, W, seed + 1, 6, 4), fbm(H, W, seed + 2, 6, 4)
    WX, WY = fbm(H, W, seed + 3, 4, 3), fbm(H, W, seed + 4, 4, 3)
    blobs = [(rng.normal(0, 0.45), rng.uniform(0.0, 1.0), rng.uniform(0.45, 0.85), rng.uniform(0, 2 * math.pi))
             for _ in range(14)]                                  # x (in radii), height (0..1), size, phase
    out = []
    for t in range(nf):
        u = t / max(1, nf - 1)
        grow = min(1.0, u / 0.35) ** 0.7                          # grows from the ground
        fade = 1.0 if u < 0.6 else max(0.0, 1 - (u - 0.6) / 0.4)  # thins out
        ph = 2 * math.pi * u
        D = np.zeros((H, W), np.float32)
        r = size * (0.55 + 0.45 * grow)
        for bx, bz, bs, bp in blobs:
            cx = GX + bx * r + 0.12 * r * math.sin(ph + bp)
            cy = GY - 0.15 * r - bz * r * 0.95 * grow - 0.08 * r * math.cos(ph * 1.3 + bp)
            rr = bs * r * 0.55
            D += np.exp(-(((xx - cx) / rr) ** 2 + ((yy - cy) / (rr * 0.85)) ** 2))
        D = cv2.remap(D, xx + WX * size * 0.12 * (0.6 + u), yy + WY * size * 0.10 * (0.6 + u), cv2.INTER_LINEAR)
        n = NA * math.cos(ph * 0.5) + NB * math.sin(ph * 0.5)
        D = np.clip(D * (1 + 0.35 * n) - 0.22, 0, None)
        A = (1 - np.exp(-3.0 * D)) * fade * (0.55 + 0.45 * grow)
        Db = cv2.GaussianBlur(D, (0, 0), 3.5)
        gx = cv2.Sobel(Db, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Db, cv2.CV_32F, 0, 1, ksize=3)
        L = np.clip((gx * 0.55 + gy * 0.85) * 3 + 0.04, 0, 1) ** 1.3
        col = 5 + 38 * L * (0.75 + 0.25 * n)
        rgb = np.stack([col * 0.98, col * 0.92, col * 1.12], -1)
        img = np.dstack([np.clip(rgb, 0, 255), np.clip(A * 255, 0, 255)]).astype(np.uint8)
        out.append(Image.fromarray(img, 'RGBA'))
    return out


def cycles():      # sizes 2/3 of before for the 128 area (2026-12-22)
    empty = [Image.new('RGBA', (W, H))]
    return [empty,
            puff(23, 31, 101),     # small
            puff(33, 48, 202),     # large
            puff(34, 35, 303),     # small
            puff(33, 51, 404),     # large
            puff(18, 27, 505)]     # small
