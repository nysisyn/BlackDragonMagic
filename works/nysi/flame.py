"""The acid flame in Nysi's hand while he casts (as in the user's picture):
hands found as the skin-coloured pixels away from the head; a small green
flame flickering above each, brighter at its core, a few sparks."""
import math
import numpy as np, cv2
import charpal

SSF = 4
CORE = np.array([0.92, 1.0, 0.55]); MID = np.array([0.40, 0.92, 0.18]); EDGE = np.array([0.05, 0.35, 0.04])


def skin_lut(pal):
    lut = np.zeros(256, bool)
    for i in range(2, 256):
        lut[i] = charpal.classify(*pal[i, :3])[0] == 'skin'
    return lut


def hands(f, lut, head, H=52):
    """centres of the skin blobs other than the head's (frame pixels)"""
    m = lut[f].astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    out = []
    hx, hy = head
    for k in range(1, n):
        x, y, w, h, a = st[k]
        cx, cy = cen[k]
        if a < 2: continue
        if math.hypot(cx - hx, cy - (hy + 5)) < 7.5: continue    # the face
        if cy > hy + 0.62 * H: continue                          # the feet (boots share the colours)
        out.append((cx, cy, a))
    out.sort(key=lambda e: -e[2])
    return [(x, y) for x, y, a in out[:2]]


def draw(img, pts, t, size=1.0):
    """flames over the RGBA canvas img (float, straight alpha) at pts"""
    H, W = img.shape[:2]
    for j, (x, y) in enumerate(pts):
        r = int(16 * size) + 4
        x0, y0 = int(x) - r, int(y) - 2 * r
        if x0 < 0 or y0 < 0 or x0 + 2 * r > W or y0 + 3 * r > H: continue
        yy, xx = np.mgrid[0:3 * r * SSF, 0:2 * r * SSF].astype(np.float32) / SSF
        F = np.zeros_like(xx)
        for k in range(4):                                       # flickering tongues
            ph = t * 2 * math.pi + k * 1.7 + j
            hgt = (8.5 + 2.5 * math.sin(ph * 1.3)) * size
            bx = x - x0 + (k - 1.5) * 1.1 * size + 0.8 * math.sin(ph)
            by = y - y0
            u = np.clip((by - yy) / hgt, -0.2, 1.2)
            wdt = (2.8 - 0.6 * abs(k - 1.5)) * size * np.clip(1 - u, 0, 1) ** 0.7 * (0.6 + 0.4 * np.clip(u * 3, 0, 1))
            sway = 1.2 * size * np.sin(ph * 0.9 + u * 3) * u
            F = np.maximum(F, np.clip(1 - np.abs(xx - bx - sway) / np.maximum(wdt, 0.05), 0, 1) * (u > -0.15) * (u < 1))
        F = cv2.GaussianBlur(F, (0, 0), 0.6 * SSF)
        a = np.clip(F * 1.6, 0, 1)
        c = np.where(F[..., None] > 0.75, CORE, np.where(F[..., None] > 0.4, MID, EDGE))
        rgb = cv2.resize(c * a[..., None], (2 * r, 3 * r), interpolation=cv2.INTER_AREA)
        al = cv2.resize(a, (2 * r, 3 * r), interpolation=cv2.INTER_AREA)
        for s in range(3):                                       # sparks
            q = (t * 1.5 + s / 3 + j * 0.3) % 1
            sx = int(x - x0 + math.sin(s * 2.4 + t * 6) * 3 * size); sy = int(y - y0 - (3 + 10 * q) * size)
            if 0 <= sx < 2 * r and 0 <= sy < 3 * r and q < 0.8:
                rgb[sy, sx] = MID; al[sy, sx] = 1
        sub = img[y0:y0 + 3 * r, x0:x0 + 2 * r]
        sa = al[..., None]
        out_rgb = rgb + sub[..., :3] * sub[..., 3:] * (1 - sa)
        out_a = sa + sub[..., 3:] * (1 - sa)
        sub[..., :3] = np.where(out_a > 1e-4, out_rgb / np.maximum(out_a, 1e-4), 0); sub[..., 3:] = out_a
    return img


def hand_blobs(f, lut, head, H=52):
    """the hands' pixels: (mask, [(cx, cy, area)]) of the skin blobs that are
    neither the face nor the feet"""
    m = lut[f].astype(np.uint8)
    n, lab, st, cen = cv2.connectedComponentsWithStats(m, 8)
    hx, hy = head
    mask = np.zeros(f.shape, bool); out = []
    for k in range(1, n):
        cx, cy = cen[k]
        if math.hypot(cx - hx, cy - (hy + 5)) < 7.5 or cy > hy + 0.62 * H:
            continue
        mask |= lab == k; out.append((cx, cy, st[k][4]))
    return mask, out
