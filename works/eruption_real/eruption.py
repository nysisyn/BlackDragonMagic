"""Eruption (NY#BERU), its look (2026-12-11): acid bursts from the ground
around the disciple and rolls out as a circular wave to 20 ft. (the
projectile's area), throwing geysers and spray as it goes; the drops rain
down, puddles stay behind the wave, fumes rise. In the style of the other
breaths (works/spit_real/spit.py shading).
Two RGBA layers, as the game's Blade Barrier: the back (behind the
disciple's line: the far half of the wave, and the ground) drawn under the
creatures, the front over them. NE frames, centred on the disciple."""
import math, os, sys
import numpy as np
import cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'spit_real'))
from spit import shade, _field, _over, _finish, _noise, SS, FUME

RX, RY = 256, 192                       # 20 ft.
PXF, PYF, PZF = RX / 20.0, RY / 20.0, 12.0
G = 32.0 / 15 ** 2
W, H = 2 * RX + 60, 2 * RY + 170
CX, CY = W // 2, RY + 130               # the disciple's feet
NE = 36
TW = 13.0                               # frames for the wave to reach 20 ft.


def proj(x, y, z):
    return CX + x * PXF, CY + y * PYF - z * PZF


def _radius(t):
    u = min(1.0, t / TW)
    return 1.2 + 18.8 * (1 - (1 - u) ** 1.6)


def eruption(seed=51):
    rnd = np.random.default_rng(seed)
    shape = (H * SS, W * SS)
    noise = _noise(shape, rnd, 40 * SS); noise2 = _noise(shape, rnd, 14 * SS)
    NA = 160
    ang = [k / NA * 2 * math.pi for k in range(NA)]
    ph1, ph2, ph3 = rnd.uniform(0, 6.3, 3)
    amp = [0.75 + 0.3 * math.sin(3 * a + ph1) + 0.2 * math.sin(7 * a + ph2) + 0.15 * math.sin(13 * a + ph3) for a in ang]
    roff = [0.6 * math.sin(5 * a + ph2) + 0.4 * math.sin(11 * a + ph1) for a in ang]
    wet = [(20 * math.sqrt(rnd.random()), rnd.uniform(0, 2 * math.pi), rnd.uniform(0.4, 1.0)) for _ in range(420)]
    # ballistic spray: thrown from the crest when it passes, more geysers
    spray = []
    for _ in range(170):                                # spray off the crest
        a = rnd.uniform(0, 2 * math.pi); t0 = rnd.uniform(0.3, TW * 0.9)
        spray.append(dict(a=a, t0=t0, r0=_radius(t0), z0=1.2, vz=rnd.uniform(0.15, 0.45),
                          vr=rnd.uniform(0.3, 0.9), w=rnd.uniform(0.5, 1.1)))
    for _ in range(12):                                 # geysers: columns where the wave passes
        a = rnd.uniform(0, 2 * math.pi); r = rnd.uniform(4, 17)
        t0 = TW * (1 - (1 - (r - 1.2) / 18.8) ** (1 / 1.6))
        for q in range(18):
            spray.append(dict(a=a + rnd.normal(0, 0.02), t0=t0 + rnd.uniform(0, 1.5), r0=r, z0=0.3,
                              vz=rnd.uniform(0.35, 0.85), vr=rnd.normal(0, 0.06), w=rnd.uniform(0.7, 1.3)))
    for s in spray:
        s['T'] = (s['vz'] + math.sqrt(s['vz'] ** 2 + 2 * G * s['z0'])) / G
    out_b, out_f = [], []
    for t in range(NE):
        fade = 1.0 if t < NE - 6 else (NE - t) / 6
        L = {0: [], 1: []}; gnd = []; fum = []
        if t < TW + 3:                                  # the wave: a thick rolling wall
            R = _radius(t)
            hgt = 3.4 * (1 - min(1.0, t / (TW + 3))) ** 0.7 + 0.4
            thick = 1.8 - 0.9 * min(1.0, t / TW)
            for k, a in enumerate(ang):
                side = 0 if math.sin(a) < 0 else 1
                for j in range(7):
                    dr = -thick * j / 6
                    rr = R + roff[k] * min(1.0, t / 4) + dr
                    if rr <= 0.3:
                        continue
                    prof = math.sin(math.pi * min(1.0, (j + 0.6) / 5.5)) ** 0.8   # crest a little behind the front
                    z = hgt * amp[k] * prof * (0.85 + 0.15 * math.sin(a * 9 + t * 0.7))
                    x, y = proj(math.cos(a) * rr, math.sin(a) * rr, z)
                    L[side].append((x, y, 0.75 * (1.15 - 0.45 * t / TW)))
            Rw = R - thick
        else:
            Rw = 21
        for (r, a, w) in wet:                           # wet ground behind the wave
            if r < Rw:
                gnd.append((*proj(math.cos(a) * r, math.sin(a) * r, 0), w * 0.6))
        if t < 4:                                       # the eruption at his feet
            k = (t + 1) / 4
            for j in range(14):
                a = j / 14 * 2 * math.pi
                x, y = proj(math.cos(a) * 1.5 * k, math.sin(a) * 1.5 * k, 1.5 + 2.5 * math.sin(math.pi * k))
                L[0 if math.sin(a) < 0 else 1].append((x, y, 1.0))
        for i, s in enumerate(spray):
            age = t - s['t0']
            if age < 0:
                continue
            side = 0 if math.sin(s['a']) < 0 else 1
            if age < s['T']:
                for q in range(3):
                    aa = max(0.0, age - q * 0.15)
                    r = s['r0'] + s['vr'] * aa
                    z = s['z0'] + s['vz'] * aa - 0.5 * G * aa * aa
                    L[side].append((*proj(math.cos(s['a']) * r, math.sin(s['a']) * r, max(0.0, z)), s['w'] / 3))
            else:
                r = s['r0'] + s['vr'] * s['T']
                gx, gy = proj(math.cos(s['a']) * r, math.sin(s['a']) * r, 0)
                gnd.append((gx, gy, s['w'] * 0.6))
                if i % 3 == 0 and age - s['T'] > 1:
                    fum.append((*proj(math.cos(s['a']) * r, math.sin(s['a']) * r, 0.35 * (age - s['T'])), 1.0))
        layers = []
        for side in (0, 1):
            cb = np.zeros(shape + (4,), np.float32)
            if side == 0:                               # the ground, under everything
                Gf = _field(gnd, shape, 6.0, 0.75) * (0.6 + 0.8 * noise2)
                cov, col = shade(Gf, 0.36, 5 * SS, 0.5, 0.6, noise)
                cb = _over(cb, col, cov * 0.96 * fade)
            F = _field(L[side], shape, 3.6)
            cov, col = shade(F, 0.3, 3.6 * SS, 1.0, 0.3, noise)
            cb = _over(cb, col, cov * fade)
            if side == 1:                               # fumes, over everything
                Fu = _field(fum, shape, 9.0) * (0.5 + noise)
                a_f = np.clip(Fu * 0.18, 0, 0.4) * fade
                cb = _over(cb, np.broadcast_to(FUME, shape + (3,)).astype(np.float32), a_f)
            layers.append(_finish(cb, W, H))
        out_b.append(layers[0]); out_f.append(layers[1])
    return out_b, out_f
