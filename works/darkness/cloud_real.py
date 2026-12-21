"""SUPERSEDED the same day by puffs.py / build_darkness_puffs.py: played once as
an explosion VVC, the cloud stood still after a few seconds in the game.
Darkness's cloud (2026-12-21, from the preview works/darkness_preview): a
thick cloud of darkness, 15 ft. radius, billowing and rolling on itself. A
density field (many soft puffs turning slowly round the centre) warped by an
animated turbulence, eroded by a detail noise, lit faintly from the top left;
cold, faintly violet black; its shadow darkening the ground round it.
One loop is 90 frames, 6 s at 15 fps: the projectile's pulse (one a round),
so the clouds of successive pulses follow one another seamlessly.
frames() -> RGBA frames (PIL), the explosion point at (GX, GY)."""
import math
import numpy as np, cv2
from PIL import Image

R = 192                                   # 15 ft. (192 px wide, 144 deep)
W, H = 480, 460                           # frame
GX, GY = 240, 290                         # the point the cloud stands on
NF = 90
S = 2                                     # the field at half size
w, h = W // S, H // S


def fbm(hh, ww, seed, oct=5, base=4):
    r = np.random.default_rng(seed); out = np.zeros((hh, ww), np.float32); amp = 1.0; tot = 0
    for o in range(oct):
        n = r.random((base * 2 ** o + 3, base * 2 ** o + 3)).astype(np.float32)
        out += amp * cv2.resize(n, (ww, hh), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.55
    return (out / tot - 0.5) * 2


def loop(a, b, ph):                       # looping noise: two fields by cos / sin of the phase
    return a * math.cos(ph) + b * math.sin(ph)


def frames(seed=5):
    rng = np.random.default_rng(seed)
    NA, NB = fbm(h, w, 11, 6, 6), fbm(h, w, 12, 6, 6)
    WXA, WXB, WYA, WYB = (fbm(h, w, s, 4, 3) for s in (21, 22, 23, 24))
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    eb = np.sqrt(((xx * S - GX) / (R * 0.98)) ** 2 + ((yy * S - (GY - 30)) / (R * 0.78)) ** 2)
    BASE = np.clip((1 - eb) * 1.4, 0, 1) ** 1.5 * 0.32            # a thick blanket over the ground
    sh = np.clip(1.1 - np.sqrt(((xx * S - GX) / (R * 1.05)) ** 2 + ((yy * S - GY) / (R * 0.76)) ** 2), 0, 1)
    SH = cv2.resize(np.clip(sh * 2.5, 0, 1) * 0.55, (W, H))      # its shadow on the ground
    P = [dict(a=rng.uniform(0, 2 * math.pi), d=math.sqrt(rng.random()) * 0.92, z=rng.random() ** 1.4,
              w=rng.uniform(0.35, 0.65), bob=rng.uniform(0, 2 * math.pi), sw=rng.uniform(0, 2 * math.pi)) for _ in range(420)]
    out = []
    for t in range(NF):
        ph = 2 * math.pi * t / NF
        D = np.zeros((h, w), np.float32)
        for p in P:
            a = p['a'] + 0.35 * math.sin(ph + p['sw']) * (1.0 - 0.4 * p['z'])   # churning back and forth: the loop closes
            x = (GX + math.cos(a) * p['d'] * R) / S
            y = (GY + math.sin(a) * p['d'] * R * 0.72 - p['z'] * 105 - 6 * math.sin(ph * 2 + p['bob'])) / S
            xi, yi = int(x), int(y)
            if 0 <= xi < w and 0 <= yi < h:
                D[yi, xi] += p['w'] * (1.15 - 0.4 * p['z'])
        D = cv2.GaussianBlur(D, (0, 0), 7.5) * 38 + BASE
        wx = loop(WXA, WXB, ph) * 14; wy = loop(WYA, WYB, ph) * 11
        D = cv2.remap(D, xx + wx, yy + wy, cv2.INTER_LINEAR)
        n = loop(NA, NB, ph)
        D = np.clip(D * (1 + 0.75 * n) - 0.22, 0, None)
        A = 1 - np.exp(-4.5 * D)                                   # thick: opaque at the core
        Db = cv2.GaussianBlur(D, (0, 0), 3)
        gx = cv2.Sobel(Db, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Db, cv2.CV_32F, 0, 1, ksize=3)
        L = np.clip((gx * 0.55 + gy * 0.85) * 5 + 0.04, 0, 1) ** 1.3   # the billows' faint lit side
        col = 4 + 40 * L * (0.75 + 0.25 * n)
        C = np.stack([col * 0.98, col * 0.92, col * 1.12], -1)    # RGB, cold and faintly violet
        A = cv2.resize(A, (W, H)); C = cv2.resize(C, (W, H))
        a = A + (1 - A) * SH                                       # the cloud over its shadow
        rgb = C * (A / np.maximum(a, 1e-4))[..., None]
        img = np.dstack([np.clip(rgb, 0, 255), np.clip(a * 255, 0, 255)]).astype(np.uint8)
        out.append(Image.fromarray(img, 'RGBA'))
    return out
