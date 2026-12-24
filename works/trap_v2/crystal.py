"""Meta-Breath: Trap, its object (2026-12-24, the user's wish): a glowing
green and yellow acid crystal floating instead of Skull Trap's skull (SKLT).
A rough shard with a small one at its foot, swaying, lit from within, a soft halo
pulsing around it. 9 looping frames as SKLT (BAM NY#BTRPS), and a small
shadow (NY#BTRPH, as SHSKULL)."""
import math
import numpy as np, cv2
from PIL import Image, ImageDraw
W, H, CX, CY = 48, 72, 24, 36           # the crystal's centre on the projectile's point, as SKLT's
NF = 9
SSK = 6
DEEP = np.array([80, 140, 18], np.float32); MID = np.array([185, 215, 35], np.float32)
BRIGHT = np.array([245, 240, 95], np.float32); SPEC = np.array([255, 255, 220], np.float32)
HALO = np.array([215, 235, 70], np.float32)


def _rot(v, phi, tilt):
    x, y, z = v
    x, z = x * math.cos(phi) + z * math.sin(phi), -x * math.sin(phi) + z * math.cos(phi)
    y, z = y * math.cos(tilt) - z * math.sin(tilt), y * math.sin(tilt) + z * math.cos(tilt)
    return np.array([x, y, z])


def _shard(base, axis, length, rad, tip, seed):
    """faces of one shard: an irregular hexagonal prism, a pointed tip, a short broken base"""
    rnd = np.random.default_rng(seed)
    ax = np.array(axis, float); ax /= np.linalg.norm(ax)
    u = np.cross(ax, [0, 0, 1.0]); u = u / np.linalg.norm(u) if np.linalg.norm(u) > 1e-6 else np.array([1.0, 0, 0])
    v = np.cross(ax, u)
    rr = rad * rnd.uniform(0.75, 1.2, 6); ang = np.arange(6) * math.pi / 3 + rnd.uniform(-0.2, 0.2, 6)
    b0 = np.array(base, float)
    lo = [b0 + (u * math.cos(a) + v * math.sin(a)) * r for a, r in zip(ang, rr)]
    hi = [b0 + ax * length * rnd.uniform(0.85, 1.0) + (u * math.cos(a) + v * math.sin(a)) * r * 0.92 for a, r in zip(ang, rr)]
    T = b0 + ax * (length + tip) + u * rnd.uniform(-1, 1) + v * rnd.uniform(-1, 1)
    Bt = b0 - ax * 2.5
    F = []
    for k in range(6):
        j = (k + 1) % 6
        F += [(lo[k], lo[j], hi[j]), (lo[k], hi[j], hi[k]), (hi[k], hi[j], T), (lo[j], lo[k], Bt)]
    return F


SHARDS = [((-0.8, -15, 0), (-0.12, 1, 0.1), 25, 5.4, 8, 1),        # the main shard
          ((3.2, -14, -1), (0.4, 0.9, -0.25), 9, 2.4, 4, 3)]   # a small one at its foot


def frames():
    base_faces = [f for s_ in SHARDS for f in _shard(*s_)]
    L = np.array([-0.55, 0.6, 0.6]); L /= np.linalg.norm(L)
    out = []
    for t in range(NF):
        phi = 0.35 * math.sin(2 * math.pi * t / NF)         # it sways a little as it turns (a loop of 9)
        pulse = 0.5 + 0.5 * math.cos(2 * math.pi * t / NF)
        bob = 1.2 * math.sin(2 * math.pi * t / NF + 1.0)
        faces = [tuple(_rot(v_, phi, 0.22) + np.array([0, bob + 2, 0]) for v_ in f) for f in base_faces]
        img = np.zeros((H * SSK, W * SSK, 3), np.float32); mask = np.zeros((H * SSK, W * SSK), np.float32)
        for f in sorted(faces, key=lambda f: sum(v[2] for v in f)):
            n = np.cross(f[1] - f[0], f[2] - f[0]); n /= np.linalg.norm(n)
            if n[2] < 0: n = -n
            back = bool(np.cross(f[1] - f[0], f[2] - f[0])[2] > 0)   # back faces: seen through the crystal, dim
            dif = max(0.0, float(n @ L)); hv = (L + np.array([0, 0, 1.0])); hv /= np.linalg.norm(hv)
            sp = max(0.0, float(n @ hv)) ** 30
            c = DEEP + (MID - DEEP) * min(1, dif * 1.15) ** 1.4 + (BRIGHT - MID) * min(1, max(0, dif - 0.5) * 2.2)
            c = (c * 0.8 + BRIGHT * 0.18) * (0.6 if back else 1.0) + SPEC * sp * (0.2 if back else 0.9)
            pts = [((CX + v[0]) * SSK, (CY - v[1]) * SSK) for v in f]
            m = Image.new('L', (W * SSK, H * SSK), 0); ImageDraw.Draw(m).polygon(pts, fill=255)
            m = np.array(m, np.float32) / 255
            a = 0.55 if back else 0.92
            img = img * (1 - m[..., None] * a) + c * m[..., None] * a
            mask = np.maximum(mask, m)
        # the glow within: a bright core, pulsing
        yy, xx = np.mgrid[0:H * SSK, 0:W * SSK].astype(np.float32) / SSK
        core = np.exp(-(((xx - CX) / 4.5) ** 2 + ((yy - (CY - 2)) / 10) ** 2)) * (0.35 + 0.35 * pulse)
        img = img * (1 - core[..., None] * mask[..., None]) + BRIGHT * (core * mask)[..., None]
        # edges catching the light
        e = cv2.morphologyEx(mask, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
        img = img + BRIGHT * 0.5 * e[..., None]
        img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA); mask = cv2.resize(mask, (W, H), interpolation=cv2.INTER_AREA)
        # the halo
        halo = cv2.GaussianBlur(mask, (0, 0), 5) * (0.55 + 0.35 * pulse)
        ha = np.clip(halo, 0, 0.6) * (1 - mask)
        rgb = img * mask[..., None] + HALO * ha[..., None]
        a = np.clip(mask + ha, 0, 1)
        rgb = np.where(a[..., None] > 1e-3, rgb / np.maximum(a[..., None], 1e-3), 0)
        out.append(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8))
    return out


def shadow():
    yy, xx = np.mgrid[0:10, 0:16].astype(np.float32)
    a = np.clip(1 - (((xx - 8) / 7) ** 2 + ((yy - 5) / 3.5) ** 2), 0, 1) ** 0.7 * 0.5
    return np.dstack([np.zeros((10, 16, 3)), a * 255]).astype(np.uint8)
