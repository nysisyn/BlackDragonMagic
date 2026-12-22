"""Dream Breath's sleep (2026-12-22): over an enemy put to sleep by the
breath, a small crescent of pale moonlight bobbing above it and a few motes
of dream green rising slowly; a loop of 2 s (30 frames at 15 fps), RGB
light (glowing layer, blended), feet at (CX, CY). The moon: the moonstone
dragon who taught Nysi the Dream."""
import math
import numpy as np, cv2

MOON = np.array([0.80, 0.95, 0.90]); DREAM = np.array([0.40, 1.0, 0.58])


def sleep_frames(nf=30, seed=9, loop=30):
    """nf frames; a loop of `loop` frames; when nf > loop (the VVC: 2 rounds,
    no loop flag), it fades out over its last 12 frames."""
    Wd, Hd, CX, CY = 90, 150, 45, 138
    rng = np.random.default_rng(seed)
    motes = [(rng.uniform(-14, 14), rng.uniform(0, 1), rng.uniform(1.2, 2.0)) for _ in range(6)]
    out = []
    for t in range(nf):
        u = (t % loop) / loop
        fade = 1.0 if nf <= loop else min(1.0, (nf - 1 - t) / 12)
        L = np.zeros((Hd, Wd, 3), np.float32)
        by = CY - 108 + 4 * math.sin(2 * math.pi * u)                 # the crescent, bobbing
        m = np.zeros((Hd, Wd), np.float32)
        cv2.circle(m, (CX, int(by)), 9, 1.0, -1, cv2.LINE_AA)
        cv2.circle(m, (CX + 5, int(by) - 3), 8, 0.0, -1, cv2.LINE_AA)
        L += m[..., None] * MOON * 0.85
        for x, ph, r in motes:                                          # motes rising, slow
            h = ((ph + u) % 1)
            k = math.sin(math.pi * h) * 0.8
            cv2.circle(L, (int(CX + x + 3 * math.sin(6 * h + ph * 6)), int(CY - 70 - 40 * h)), int(round(r)),
                       tuple(float(c) for c in DREAM * k), -1, cv2.LINE_AA)
        L = cv2.GaussianBlur(L, (0, 0), 0.8) + cv2.GaussianBlur(L, (0, 0), 4) * 1.2
        out.append((np.clip(1 - np.exp(-L * 1.5), 0, 1) * fade).astype(np.float32))
    return out, CX, CY
