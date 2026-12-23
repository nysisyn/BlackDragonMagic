"""The game's black dragon animation (MDR2: 9 quadrant BAMs per group and
direction), composed, recoloured as living black dragon acid (liquid: smoothed,
black, acid-yellow shine and rim) and scaled down."""
import os, sys, math
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bamread import read
from ooze import RAMP
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'game', 'mdr2')   # extracted from the game, not in the repository
_cache = {}


def bam(g, q, s):
    k = (g, q, s)
    if k not in _cache: _cache[k] = read(os.path.join(SRC, 'mdr2%d%d%02d.bam' % (g, q, s)))
    return _cache[k]


def composed(g, s, cyc, k):
    """RGB + mask of the whole dragon, and its centre"""
    parts = []
    for q in range(1, 10):
        frames, pal, cycles, tr = bam(g, q, s)
        c = cycles[cyc]; idx, gx, gy = frames[c[k % len(c)]]
        parts.append((idx, gx, gy, pal, tr))
    x0 = min(-p[1] for p in parts); y0 = min(-p[2] for p in parts)
    x1 = max(-p[1] + p[0].shape[1] for p in parts); y1 = max(-p[2] + p[0].shape[0] for p in parts)
    rgb = np.zeros((y1 - y0, x1 - x0, 3), np.float32); m = np.zeros((y1 - y0, x1 - x0), np.float32)
    for idx, gx, gy, pal, tr in parts:
        ox, oy = -gx - x0, -gy - y0; h, w = idx.shape
        sel = (idx != tr) & (idx != 1)                           # not its shadow (index 1)
        rgb[oy:oy + h, ox:ox + w][sel] = pal[idx[sel], :3] / 255.0; m[oy:oy + h, ox:ox + w][sel] = 1
    return rgb, m, -x0, -y0


def liquid(g, s, cyc, k, scale=0.33, mirror=False):
    rgb, m, gx, gy = composed(g, s, cyc, k)
    lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    nw, nh = max(1, int(rgb.shape[1] * scale)), max(1, int(rgb.shape[0] * scale))
    lum = cv2.resize(lum * m, (nw, nh), interpolation=cv2.INTER_AREA); mm = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
    lum = np.where(mm > 0.02, lum / np.maximum(mm, 1e-3), 0)
    lum = cv2.GaussianBlur(lum, (0, 0), 0.8)                       # scales melt into liquid
    v = lum[mm > 0.5]
    if len(v):                                                   # by percentiles: mostly black, the brightest shines
        lo, hi = np.percentile(v, 30), np.percentile(v, 99.5)
        lum = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1) * 0.45 + 0.55 * (lum > lo)
    col = RAMP[np.clip(lum * 255, 0, 255).astype(int)]
    a = np.clip((mm - 0.3) / 0.4, 0, 1)
    dist = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    e = np.clip(1 - dist / 3.0, 0, 1)[..., None] * 0.85
    col = col * (1 - e) + np.array([0.93, 0.8, 0.16]) * e
    out = np.dstack([col, a * 0.92]).astype(np.float32)
    gx, gy = gx * scale, gy * scale
    if mirror: out = out[:, ::-1]; gx = out.shape[1] - gx
    return out, gx, gy


YEL = np.array([0.93, 0.8, 0.16], np.float32)


def living(g, s, cyc, k, t, scale=0.33, mirror=True, seed=0, eyes=None):
    """the liquid dragon, improved (2026-12-23): shine flowing over it head to
    tail, a rippling outline, a pulsing glow and bubbles in its chest, glowing
    eyes. t in seconds. Facing east when mirrored (the west cycles)."""
    rgb, m, gx, gy = composed(g, s, cyc, k)
    lum = rgb @ np.array([0.3, 0.59, 0.11], np.float32)
    nw, nh = max(1, int(rgb.shape[1] * scale)), max(1, int(rgb.shape[0] * scale))
    lum = cv2.resize(lum * m, (nw, nh), interpolation=cv2.INTER_AREA); mm = cv2.resize(m, (nw, nh), interpolation=cv2.INTER_AREA)
    lum = np.where(mm > 0.02, lum / np.maximum(mm, 1e-3), 0)
    lum = cv2.GaussianBlur(lum, (0, 0), 1.2)
    gx, gy = gx * scale, gy * scale
    if mirror: lum, mm = lum[:, ::-1].copy(), mm[:, ::-1].copy(); gx = nw - gx
    pad = 6                                                      # room for the ripple
    lum = cv2.copyMakeBorder(lum, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0)
    mm = cv2.copyMakeBorder(mm, pad, pad, pad, pad, cv2.BORDER_CONSTANT, value=0); gx += pad; gy += pad
    H, W = mm.shape
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx = 1.1 * np.sin(yy * 0.21 + t * 7.0) + 0.6 * np.sin(yy * 0.07 - t * 3.0)   # 2. the outline ripples
    dy = 0.9 * np.sin(xx * 0.17 + t * 6.0)
    lum = cv2.remap(lum, xx + dx, yy + dy, cv2.INTER_LINEAR); mm = cv2.remap(mm, xx + dx, yy + dy, cv2.INTER_LINEAR)
    a = np.clip((mm - 0.3) / 0.4, 0, 1)
    inside = cv2.distanceTransform((a > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
    v = lum[a > 0.5]
    lo, hi = (np.percentile(v, 30), np.percentile(v, 99.5)) if len(v) else (0, 1)
    form = np.clip((lum - lo) / max(hi - lo, 1e-3), 0, 1)
    base = np.clip(form * 0.45 + 0.55 * (lum > lo), 0, 1)                         # its shape: black, the brightest shines
    col = RAMP[np.clip(base * 255, 0, 255).astype(int)].astype(np.float32) * 0.85
    # 1. shine flowing from head (east) to tail, on the upper faces
    up = np.clip(cv2.Sobel(cv2.GaussianBlur(a, (0, 0), 2), cv2.CV_32F, 0, 1, ksize=3) * 4, 0, 1)   # faces turned up
    band = np.clip(np.sin(xx * 0.13 + yy * 0.06 + t * 4.0) * 2.2 - 1.6, 0, 1) ** 1.5
    shine = band * (0.15 + 0.85 * up) * np.clip(inside / 3, 0, 1) * (0.3 + 0.7 * form) * 0.8
    col = col * (1 - shine[..., None]) + np.array([1.0, 0.9, 0.45], np.float32) * shine[..., None] * 0.95
    # 4. a glow pulsing in its chest, bubbles rising in it
    ys, xs = np.nonzero(a > 0.5)
    if len(xs):
        cx = np.percentile(xs, 62); cy = np.percentile(ys, 58)
        r = 0.075 * (xs.max() - xs.min())
        pulse = 0.55 + 0.45 * math.sin(t * 3.2)
        gl = np.exp(-((xx - cx) ** 2 + (yy - cy) ** 2) / (2 * r * r)) * pulse * np.clip(inside / 4, 0, 1)
        col += gl[..., None] * YEL * 0.6
        rng = np.random.default_rng(seed)
        for b in range(9):
            ph = (rng.uniform() + t * rng.uniform(0.25, 0.5)) % 1
            bx = cx + rng.normal(0, r * 1.6); by = cy + r * 2.0 - ph * r * 6
            br = max(0.8, rng.uniform(0.8, 1.8) * scale * 3)
            d2 = (xx - bx) ** 2 + (yy - by) ** 2
            col += (np.clip(1 - d2 / (br * br), 0, 1) * math.sin(math.pi * ph) * 0.8 * (inside > 1))[..., None] * YEL
        # 5. eyes: near the top of its head (its easternmost part, upper half)
        top = ys < np.percentile(ys, 45)
        if eyes is None: eyes = s in (2, 4, 6)                 # seen side on only
        if eyes and top.any():
            hx = xs[top].max(); sel = top & (xs > hx - 0.07 * (xs.max() - xs.min()))
            ex = xs[sel].mean() - 0.03 * (xs.max() - xs.min()); ey = ys[sel].min() + 0.35 * (ys[sel].max() - ys[sel].min() + 1)
            d2 = ((xx - ex) / 1.6) ** 2 + (yy - ey) ** 2
            eye = np.clip(1.5 - d2 / 1.2, 0, 1)
            col = col * (1 - eye[..., None]) + np.array([1, 0.95, 0.5], np.float32) * eye[..., None]
            glow_eye = (ex, ey)
    e = np.clip(1 - inside / 2.5, 0, 1)[..., None] * 0.85                         # its rim, lit from inside
    col = col * (1 - e) + YEL * e
    out = np.dstack([np.clip(col, 0, 1), a * 0.93]).astype(np.float32)
    return out, gx, gy


def melt(fr, gx, gy, u):
    """8. it collapses and melts into a pool: u 0..1"""
    H, W = fr.shape[:2]
    sy = max(0.06, 1 - 0.94 * u ** 0.8); sx = 1 + 0.45 * u
    nh, nw = max(1, int(H * sy)), int(W * sx)
    out = cv2.resize(fr, (nw, nh), interpolation=cv2.INTER_AREA)
    yy = np.arange(nh)[:, None] / max(nh - 1, 1)
    out[..., 3] *= np.clip(1.4 - u * 0.9 + (yy - 0.5) * 0.6, 0, 1)
    return out, gx * sx, gy * sy
