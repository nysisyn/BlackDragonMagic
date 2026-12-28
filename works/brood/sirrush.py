"""The black sirrush (2026-12-27): Babylon's mushussu as a black dragon's kin: the
game's great cat in black scales (semp.py), its head replaced by a serpent's
long neck, a narrow horned head, a forked tongue, a mane down the nape, an
eagle's talons behind, a slender tail; no wings. a1: the claw and the bite,
a2: the leap, a3: the roar. frame(act, d, k) as displacer.py."""
import math, os, sys
THREE = os.environ.get('HEADS', '')                                                          # HEADS=lll (three lions) or sls (a lion between two serpents)
os.environ.setdefault('SC', '1.66' if THREE else '1.42')
import griffe as G
from griffe import Sheet, feather, D, P3, FX, FY, CW, CH, count, over, place, curve3, comp, K8, IV_, IVD_, Z, np, cv2
DK = (.018, .021, .013); LION = os.environ.get('LION') == '1'                              # LION=1: the more feline one


PLATE = os.environ.get('PLATE') == '1'                                                     # PLATE=1: plates of armour instead of the mane, a barbed tail


def plate(sh, a, b, w, shade=1.):
    """a pointed plate of dark horn, one side lit"""
    a, b = np.array(a, float), np.array(b, float); t = b - a; n = np.linalg.norm(t)
    if n < 1.5: return
    t /= n; nr = np.array([-t[1], t[0]]); nr = nr if nr @ np.array([-.5, -.8]) > 0 else -nr; q = lambda u, v: a + t * n * u + nr * w * v / 2
    sh.poly([q(0, .7), q(.35, 1), q(.68, .72), q(1, 0), q(.68, -.72), q(.35, -1), q(0, -.7)], np.array([.092, .104, .074]) * shade, w=1.1)
    sh.poly([q(.02, .55), q(.35, .82), q(.66, .56), q(.93, .02), q(.02, 0)], np.array([.205, .228, .160]) * shade, w=0); sh.stroke([q(.30, .74), q(.64, .52), q(.90, .06)], np.array([.36, .40, .27]) * shade, .6)


def whip(base, d, sway, limp):
    """the tail: long, plated, barbed to its end"""
    C = [(0, .1, .6), (0, .2, -1.2), (0, -.5, -3.0), (0, -.6, -4.8), (0, .4, -6.6), (0, 2.1, -7.7)]; E = [(0, -.2, .6), (0, -.8, -1.), (0, -1.7, -2.6), (.4, -1.9, -4.2), (1.2, -1.9, -5.8), (2.4, -1.9, -7.0)]
    C = np.array(C) * (1 - limp) + np.array(E) * limp
    for i in range(1, 6): C[i, 0] += 1.15 * math.sin(sway - i * .95) * (i / 5) * (1 - limp) + (.5 * i / 5 if d in (0, 8) else 0)
    P = place(curve3(C), base, d); n = len(P); S_ = Sheet(); W = lambda u: (11.5 * (1 - u) ** .9 + 1.5) * K8
    for ps in (0, 1):
        for i in range(n - 1):
            u = i / (n - 1); a, b = P[i], P[i + 1]; t = (b - a) / (np.linalg.norm(b - a) + 1e-9); nr = np.array([-t[1], t[0]]); nr = nr if nr[1] < 0 or abs(nr[1]) < .1 and nr[0] < 0 else -nr
            if ps == 0:
                if u > .52 and i % 3 == 0:                                                      # barbs on both sides
                    for q_ in (-1, 1): e = a + nr * q_ * (W(u) * .5 + 5.2 * Z * (1.15 - .5 * u)) + t * 4.6 * Z; S_.poly([a - t * 1.3 * Z, e, a + t * 1.5 * Z], (.30, .33, .22), w=.9)
                S_.stroke([a, b], DK, W(u) + 1.6)
            else: S_.stroke([a, b], (.088, .098, .066), W(u))
    for i in range(1, n - 3, 3):
        u = i / (n - 1); a = P[i]; t = P[min(n - 1, i + 2)] - P[i - 1]; t = t / (np.linalg.norm(t) + 1e-9); nr = np.array([-t[1], t[0]]); nr = nr if nr[1] < 0 or abs(nr[1]) < .1 and nr[0] < 0 else -nr; w = W(u); plate(S_, a - t * 1.2 * Z + nr * w * .12, a + t * (6.4 - 2.4 * u) * Z + nr * w * .34, w * .86)
    t = P[-1] - P[-4]; t = t / (np.linalg.norm(t) + 1e-9); S_.poly([P[-1] + np.array([-t[1], t[0]]) * 1.2 * Z, P[-1] + t * 9 * Z, P[-1] - np.array([-t[1], t[0]]) * 1.2 * Z], (.30, .33, .22), w=.9); return S_.get()


def neck_curve(strike, roar, limp, sway, run):
    rest = [(0, -.5, -.5), (0, .7, .9), (0, 2.1, 1.9), (0, 3.6, 1.7), (0, 4.9, 1.2), (0, 5.7, 2.0)]
    st = [(0, -.4, -.3), (0, .7, 1.2), (0, 1.5, 2.8), (0, 1.6, 4.5), (0, 1.0, 6.2), (0, .1, 7.6)]; ro = [(0, -.5, -.5), (0, .9, .6), (0, 2.5, .8), (0, 4.2, .2), (0, 5.7, .1), (0, 6.7, 1.0)]
    rn = [(0, -.4, -.3), (0, .9, 1.1), (0, 2.3, 2.5), (0, 3.7, 3.5), (0, 4.8, 4.5), (0, 5.3, 5.8)]; dn = [(0, -.4, -.3), (.3, -.6, 1.3), (1.2, -1.2, 2.6), (2.5, -1.5, 3.2), (3.9, -1.6, 3.1), (5.0, -1.7, 3.6)]
    C = np.array(rest, float); C = C * (1 - run) + np.array(rn) * run; C = C * (1 - strike) + np.array(st) * strike; C = C * (1 - roar) + np.array(ro) * roar; C = C * (1 - limp) + np.array(dn) * limp
    for i in range(1, 6): w = (i / 5) ** 1.3 * (1 - limp) * (1 - .6 * strike); C[i] += np.array([.38 * math.sin(sway - i * .7), .12 * math.sin(sway * 1 + i), .16 * math.cos(sway - i * .6)]) * w
    return C


def head(sh, c, d, dirv, gape, tongue, dead, lat3=0.):
    """dirv: where it points, in the creature's axes (sideways, up, forward)"""
    R, U, F = P3.facing_axes(d); pr = lambda v: np.array(P3.proj(v)[:2]) / 8; z = 1.02 * Z; dv = np.array(dirv, float); dv /= np.linalg.norm(dv); f = pr(R * dv[0] + U * dv[1] + F * dv[2]); lat = pr(R * (1 if abs(dv[0]) < .6 else .3) - F * dv[0]); up = pr(U * (1 - abs(dv[1]) * .4) - F * dv[1] * .6); up = up / (np.linalg.norm(up) + 1e-6)
    away = (R * dv[0] + U * dv[1] + F * dv[2]); toward = d <= 5; c = np.array(c, float); ln = (9.6 if LION else 15.5) * z; T_ = lambda u, v=0., s=0.: c + f * ln * u + up * v * z + lat * s * z
    def muzzle():
        if gape > .08:                                                                          # the lower jaw, the throat
            a = -gape * 6.5; sh.stroke([T_(.05, -1.6), T_(.80, -1.8 + a)], DK, (6.2 if LION else 4.6) * z); sh.stroke([T_(.05, -1.6), T_(.80, -1.8 + a)], (.115, .128, .085), (4.8 if LION else 3.2) * z); sh.poly([T_(.12, -.2), T_(.86, -.3), T_(.72, -1.3 + a * .85), T_(.12, -1.6)], (.27, .055, .05), w=0)
            for u in (.42, .60, .76): sh.stroke([T_(u, -1.2 + a * u * .95), T_(u, .3 + a * u * .95)], IV_, .8 * z)
        if tongue > .1 and toward:
            t = tongue; q = T_(.9, -1.0 - gape * 2.4); w = f / (np.linalg.norm(f) + 1e-6); e = q + w * 7 * z * t + np.array([0, .8 * z]); sh.stroke([T_(.4, -1. - gape), q, e], (.55, .10, .08), 1.0 * z)
            for s in (-1, 1): sh.stroke([e, e + w * 3 * z * t + np.array([-w[1], w[0]]) * s * 1.6 * z], (.55, .10, .08), .75 * z)
        P = [(0., 9.8), (.35, 9.2), (.7, 8.2), (1., 6.8)] if PLATE else [(0., 9.2), (.35, 8.4), (.7, 7.0), (1., 5.6)] if LION else [(0., 7.4), (.35, 6.0), (.7, 4.4), (1., 3.1)]
        for (u, w), (u2, w2) in zip(P, P[1:]): sh.stroke([T_(u), T_(u2)], DK, (w + 1.5) * z)
        for (u, w), (u2, w2) in zip(P, P[1:]): sh.stroke([T_(u), T_(u2)], (.115, .128, .085), w * z)
        for (u, w), (u2, w2) in zip(P, P[1:]): sh.stroke([T_(u, w * .22), T_(u2, w2 * .22)], (.225, .25, .16), w * .34 * z)
        for s in (-1, 1): sh.disc(T_(.98, .7, s * 1.0), .55 * z, DK)
        if PLATE:
            for u, l in ((.45, 1.9), (.66, 2.2), (.95, 3.4)):
                for s in (-1, 1): sh.stroke([T_(u, -2.2, s * 2.2), T_(u, -2.2 - l, s * 2.2)], DK, 1.7 * z); sh.stroke([T_(u, -2.2, s * 2.2), T_(u, -2.2 - l, s * 2.2)], IV_, 1.0 * z)
            for u in (.25, .55): plate(sh, T_(u + .22, 1.7), T_(u - .16, 3.4), 4.2 * z, 1.1)
            sh.disc(T_(1.10, .9), 1.5 * z, DK)
        elif LION:
            sh.stroke([T_(.88, -1.4), T_(.86, -5.0)], DK, 1.9 * z); sh.stroke([T_(.88, -1.4), T_(.86, -4.6)], IV_, 1.1 * z); sh.disc(T_(1.12, .9), 1.5 * z, DK)       # a fang, the nose
        else:
            for u in (.55, .75, .93): sh.stroke([T_(u, -1.2), T_(u, -2.7)], IV_, .8 * z)
    if not toward: muzzle()
    # the horns: straight and tall; behind them the crest
    for s in ((-1, 1) if d not in (3, 4, 5) else ((1, -1) if lat[1] < 0 else (-1, 1))):
        b, m, e = T_(-.05, 2.4, s * 2.3), T_(-.22, 8.2, s * 3.3), T_(-.62, 14.5, s * 3.0); sh.stroke([b, m, e], DK, 3.4 * z)
        for i in range(8): u = i / 8; g = lambda t: (1 - t) ** 2 * b + 2 * t * (1 - t) * m + t * t * e; sh.stroke([g(u), g(u + .125)], np.array(IV_) * (1 if i % 2 else .82), (2.6 - 1.9 * u) * z)
    if PLATE:
        for j, (u, v, l, w_) in enumerate(((-.12, .0, 11.5, 6.6), (-.10, 2.4, 13.5, 7.2), (-.05, 4.4, 11.0, 6.2))):
            for s in (-1, 1): b_ = T_(u, v, s * (4.6 - 1.1 * j)); plate(sh, b_, b_ - f * l * z * .82 + up * (j * 2.2 + .6) * z + lat * s * (4.6 - 1.4 * j) * z, w_ * z, 1.05)
        plate(sh, T_(.12, 3.6), T_(-.55, 8.2), 5.4 * z, 1.15)
    elif LION:                                                                                   # the mane frames the face; round ears
        for j in (1, 0):
            for i in range(17):
                a = 2 * math.pi * i / 17 + j * .18; q = np.array([math.cos(a), math.sin(a)]); g = 1 if q[1] > 0 else .72
                if toward and d >= 2 and q @ f / (np.linalg.norm(f) + 1e-6) > .80: continue
                b = c - f * 1.5 * z + q * 3.4 * z; feather(sh, b, b + (q - f * .35 + np.array([0, .18])) * (10.5 - 2.5 * j) * g * z, 4.0 * z, .95 + .14 * (i % 2) + .12 * j, .8)
        for s in (-1, 1): e = T_(-.18, 4.6, s * 4.4); sh.disc(e, 2.6 * z, DK); sh.disc(e, 1.8 * z, (.115, .128, .085))
    r0 = 1.25 if LION else 1.
    sh.disc(c, 5.0 * z * r0, DK); sh.disc(c, 4.3 * z * r0, (.115, .128, .085)); sh.disc(T_(-.03, 1.4), 2.4 * z * r0, (.20, .225, .145))
    for i in range(0 if LION else 4): feather(sh, T_(-.02 - .05 * i, 2.6 - i * 1.3), T_(-.45 - .08 * i, 7.2 - i * 2.4), 3.2 * z, 1.4)
    if toward: muzzle()
    if d <= 5:
        for s in ((-1, 1) if d <= 2 and abs(dv[0]) < .6 else (1 if lat[1] > 0 else -1,)):
            p = T_(.18, 1.5, s * 2.9 if d <= 2 else s * 1.6); sh.stroke([p - f * 1.6 * z + up * 1.3 * z, p + f * 1.8 * z + up * .7 * z], DK, 1.3 * z)
            if dead: sh.disc(p, .8 * z, DK)
            else: sh.disc(p, 1.15 * z, (.40, .80, .08)); sh.disc(p, .65 * z, (.72, 1, .25))


def cat(sh, c, d, dirv, gape, tongue, dead):
    """a great cat's head in dark horn: a short square muzzle, wide cheeks, round ears, long canines"""
    R, U, F = P3.facing_axes(d); pr = lambda v: np.array(P3.proj(v)[:2]) / 8; z = 1.16 * Z; dv = np.array(dirv, float); dv /= np.linalg.norm(dv); f = pr(R * dv[0] + U * dv[1] + F * dv[2]); lat = pr(R * (1 if abs(dv[0]) < .6 else .3) - F * dv[0]); up = pr(U * (1 - abs(dv[1]) * .4) - F * dv[1] * .6); up = up / (np.linalg.norm(up) + 1e-6)
    toward = d <= 5; front = d <= 2; c = np.array(c, float); T = lambda u, v=0., s=0.: c + (f * u + up * v + lat * s) * z; B_, M_, H_ = (.118, .132, .090), (.205, .230, .150), (.36, .40, .26); near = 1 if lat[1] > 0 else -1; sides = (-1, 1) if front else (-near, near); g = gape
    def tooth(u, v, s, l, w=1.5): a = T(u, v, s); b = a + up * -l * z + f * .5 * z; sh.stroke([a, b], DK, (w + 1.) * z); sh.stroke([a, a * .45 + b * .55], IV_, w * z); sh.stroke([a, b], IV_, w * .6 * z)
    def muzzle():
        dr = 6.2 * g                                                                            # the jaw drops, square and heavy
        if g > .08:
            sh.stroke([T(.5, -2.6), T(5.4, -3.8 - dr)], DK, 7.2 * z); sh.stroke([T(.5, -2.6), T(5.4, -3.8 - dr)], B_, 5.8 * z); sh.stroke([T(2.5, -4.2 - dr * .5), T(5.4, -4.6 - dr)], M_, 2.0 * z)
            sh.poly([T(1.0, -1., -2.2), T(1.0, -1., 2.2), T(6.6, -1.2, 2.0), T(6.0, -2.4 - dr, 1.8), T(6.0, -2.4 - dr, -1.8), T(6.6, -1.2, -2.0)], (.33, .06, .05), w=0)
            for s in sides: tooth(5.9, -2.6 - dr, s * 1.7, -2.6, 1.0)
        if tongue > .1 and toward: a = T(5.5, -2.2 - dr * .8); w = f / (np.linalg.norm(f) + 1e-6); e = a + w * 4.5 * z * tongue + np.array([0, 1.6 * z]); sh.stroke([T(3.0, -2.0 - dr * .5), a, e], (.62, .13, .11), 1.9 * z)
        for q, k in ((DK, 1.5), (B_, 0)): sh.stroke([T(0, .6), T(5.4, .2)], q, (8.4 + k) * z)                                                # the bridge, square
        for s in sides: p = T(6.0, -.7, s * 1.9); sh.disc(p, 3.1 * z, DK); sh.disc(p, 2.5 * z, M_); sh.disc(p - up * -.7 * z, 1.2 * z, H_)      # the whisker pads
        sh.stroke([T(1.0, 2.6), T(5.8, 2.1)], M_, 3.4 * z); sh.stroke([T(1.4, 3.0), T(5.4, 2.6)], H_, 1.2 * z)
        n = T(8.0, 1.2); sh.poly([n + (lat * 1.8 + up * .9) * z, n - (lat * 1.8 + up * .9 * -1) * z, n - up * 1.5 * z], (.03, .032, .024), w=1.2 * z)      # the nose
        for s in sides: tooth(6.3, -2.0, s * 2.1, 4.2 if g > .08 else 3.0)
    def back():
        for s in sides:                                                                          # a ruff of plates, short; behind it two horns laid back
            b, m, e = T(-1.5, 3.4, s * 2.6), T(-4.4, 5.2, s * 3.0), T(-8.2, 6.2, s * 3.0); sh.stroke([b, m, e], DK, 3.0 * z)
            for i in range(8): u = i / 8; q = lambda t: (1 - t) ** 2 * b + 2 * t * (1 - t) * m + t * t * e; sh.stroke([q(u), q(u + .125)], np.array(IV_) * (.9 if i % 2 else .72), (2.1 - 1.5 * u) * z)
            for v, l, o in ((-4.2, 6.5, 2.6), (-1.2, 8.0, 3.2), (1.8, 7.5, 2.8)): a = T(-1.8, v, s * 3.6); plate(sh, a, a + (-f * l * .85 + lat * s * o + up * v * .55) * z, 5.6 * z, 1.05)
    if not toward: muzzle()
    back()
    sh.disc(c, 6.5 * z, DK); sh.disc(c, 5.8 * z, B_); sh.disc(T(-.4, 2.2), 3.4 * z, M_)
    for s in sides if toward else (): p = T(1.2, -1.8, s * 3.9); sh.disc(p, 3.3 * z, DK); sh.disc(p, 2.7 * z, B_); sh.disc(p + up * .6 * z, 1.4 * z, M_)     # the cheekbones
    for v, w in ((5.2, 4.4), (2.8, 4.8)) if front or not toward else ((6.6, 3.6),): plate(sh, T(1.6, v - .6), T(-3.6, v + 1.6), w * z, 1.1)                                             # the brow's plates
    lat0 = lat
    if d in (1, 2): lat = lat * (1, .30); T = lambda u, v=0., s=0.: c + (f * u + up * v + lat * s) * z
    for s in sides:                                                                              # small round ears
        a, b, e = (T(-.4, 4.6, s * 1.7), T(-1.0 - (1.4 if d == 2 else 0), 2.4, s * 6.2), T(-1.6, 9.6, s * 6.0)) if front else (T(.4, 4.9, s * 1.6), T(-4.4, 3.6, s * 1.6), T(-2.8, 9.8, s * 2.0)); m1, m2 = a * .35 + e * .65 + (up * .8 - lat * s * .5) * z, b * .35 + e * .65 + (lat * s * 1.1 if front else -f * .8) * z; sh.poly([a, m1, e, m2, b], M_, w=1.5); sh.poly([a * .7 + b * .3, m1 * .75 + m2 * .25, e * .85 + a * .15, m2 * .8 + m1 * .2, b * .75 + a * .25], (.045, .05, .036) if toward else M_, w=0)
    lat = lat0; T = lambda u, v=0., s=0.: c + (f * u + up * v + lat * s) * z
    if toward: muzzle()
    if toward:
        for s in (sides if front else (near,)):                                                 # slanted eyes under a heavy brow
            p = T(2.1, 1.7, s * (3.3 if s == near or abs(lat[1]) < .15 else 2.5) if front else s * 2.4); o = (lat * s * (1. if front else 0) - f * (.25 if front else 1.)); o = o / (np.linalg.norm(o) + 1e-6); a, b = p - o * 1.0 * z - up * .35 * z, p + o * 1.2 * z + up * .55 * z
            sh.stroke([a, b], DK, 3.4 * z); sh.stroke([a + up * 1.8 * z, b + up * 1.9 * z], M_, 1.5 * z)
            if not dead: sh.stroke([a, b], (.40, .80, .08), 1.7 * z); sh.disc(p, .7 * z, (.78, 1, .3))


def neck(sh, base, d, C, ph):
    P = np.array(place(curve3(C, 40), base, d)); n = len(P); R, U, F = P3.facing_axes(d); fw = np.array(P3.proj(F)[:2]) / 8; lat = np.array(P3.proj(R)[:2]) / 8; W = lambda u: ((17.0 * (1 - u) ** 1.0 + 10.5) if LION else (15.5 * (1 - u) ** 1.1 + 7.4)) * K8
    def mane(k0):
        if PLATE:
            for i in range(3, n - 3, 5):
                u = i / (n - 1); t = P[min(n - 1, i + 2)] - P[i - 2]; t = t / (np.linalg.norm(t) + 1e-6); w = W(u)
                for s in (-1, 1, 0):
                    v = -fw * 1.0 + lat * s * .5 - t * .7; m = np.linalg.norm(v)
                    if m < .15: continue
                    b = P[i] - fw * w * .26 + lat * s * w * .30 + t * 2 * Z; plate(sh, b, b + v / m * (12.5 - 2 * u) * Z * min(1, .4 + m), (7.6 if s == 0 else 6.2) * Z, 1. + .1 * (s == 0))
            return
        for i in range(3, n - 2, 2):
            u = i / (n - 1); t = P[min(n - 1, i + 1)] - P[i - 1]; t = t / (np.linalg.norm(t) + 1e-6); w = W(u)
            for s in (-1, 0, 1):
                v = -fw * 1.0 + lat * s * .55 - t * .45 + np.array([0, .05 * math.sin(ph + i)]); m = np.linalg.norm(v)
                if m < .15: continue
                b = P[i] - fw * w * .30 + lat * s * w * .22; feather(sh, b, b + v / m * ((13.5 if LION else 8.4) - 1.6 * u) * Z * min(1, .35 + m), 3.7 * Z, 1.1 + .12 * ((i // 2 + s) % 2), .75 if LION else 1.)
    if d <= 4: mane(0)
    for i in range(n - 1): sh.stroke([P[i], P[i + 1]], DK, W(i / (n - 1)) + 1.6)
    for i in range(n - 1): sh.stroke([P[i], P[i + 1]], (.088, .098, .066), W(i / (n - 1)))
    for i in range(1, n - 1):                                                                  # rows of scales; the throat's plates
        u = i / (n - 1); w = W(u); t = P[i + 1] - P[i - 1]; t /= np.linalg.norm(t) + 1e-6; nr = np.array([-t[1], t[0]])
        lit = np.array([-.5, -.6]); s = 1 if nr @ lit > 0 else -1; q = P[i] + nr * s * w * .22
        if i % 2: sh.stroke([q - nr * w * .13, q + nr * w * .13], (.20, .222, .142), 1.0 * K8); sh.stroke([P[i] - nr * s * w * .12 - nr * w * .1, P[i] - nr * s * w * .12 + nr * w * .1], (.135, .15, .098), .9 * K8)
        if d <= 5:
            o = fw - t * (fw @ t); k = 1 - .16 * d; c = P[i] + o * w * .36; h = w * (.24 if d <= 1 else .20) * max(.35, k)
            sh.stroke([c - nr * h, c + nr * h], (np.array([.60, .57, .40]) if i % 2 else np.array([.40, .39, .26])) * (.8 + .25 * u), 1.6 * K8)
    if d >= 5: mane(1)
    up = np.array(P3.proj(U)[:2]) / 8                                                          # a lion's mane where the neck comes out of the shoulders
    for j in (() if PLATE else (2, 1, 0)):
        c = P[1 + 2 * j]; t = P[3 + 2 * j] - P[2 * j]; t = t / np.linalg.norm(t) if np.linalg.norm(t) > 1.2 and d > 1 or np.linalg.norm(t) > 9 else np.array([0., -1.]); nr = np.array([-t[1], t[0]]); w = W(j * .05)
        for i in range(13):
            a = -1 + 2 * i / 12; b = c + nr * a * w * .52 + t * (1 - a * a) * w * .10; v = -t * .95 + nr * a * .55 + np.array([0, .30]) + np.array([.05 * math.sin(ph + i), 0]); v /= np.linalg.norm(v); feather(sh, b, b + v * ((14.5 if LION else 10.5) - 2.2 * abs(a) - j) * Z, 3.9 * Z, .95 + .16 * ((i + j) % 2) + .1 * j, .8)
    if PLATE:                                                                                  # a collar of plates on the shoulders
        for j in (1, 0):
            c = P[1 + 4 * j]; w = W(j * .1)
            for i in (0, 6, 1, 5, 2, 4, 3) if d <= 3 else range(7):
                a = -1 + i / 3; nr = np.array([1., 0.]) if d in (0, 1, 7, 8) else np.array([.86, -.5]) if d <= 4 else np.array([.86, .5]); dn = np.array([0., 1.]) if d <= 6 else np.array([0., .8]); b = c + nr * a * w * .50 - dn * 2 * Z; v = dn * .9 + nr * a * .55 + (np.array([.45, 0]) if 2 <= d <= 6 else 0); v = v / np.linalg.norm(v); plate(sh, b, b + v * (13.5 - 2.5 * abs(a)) * Z, 7.4 * Z, .95 + .1 * (i % 2))
    return P


_rng = np.random.default_rng(3); GRAIN = cv2.GaussianBlur(_rng.normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 1.3) * 2.6 + cv2.GaussianBlur(_rng.normal(0, 1, (CH, CW)).astype(np.float32), (0, 0), 3.2) * 4.5


def grain(a, at):
    """the cat's mottled hide on what is drawn"""
    g = np.roll(GRAIN, (int(at[1]) - FY, int(at[0]) - FX), (0, 1)); lum = a[..., :3].max(-1); a[..., :3] *= (1 + np.clip(g * .17, -.30, .42) * (lum < .36))[..., None]; return a


def talons(C, wt, rp, d):
    """the hind feet: an eagle's"""
    yy, xx = np.mgrid[0:CH, 0:CW]; v = rp - np.array(wt); o = np.array(rp) + (0, 7 * Z); q = np.hypot(xx - o[0], yy - o[1]); r = {0: 99, 1: 30, 2: 24, 3: 20, 4: 18, 5: 15, 6: 14, 7: 14, 8: 14}[d] * Z
    if 2 <= d <= 6: rear = (xx > wt[0] + .47 * v[0])
    else: rear = np.abs(xx - rp[0]) < 26 * Z
    m = np.clip((q - r) / (2.5 * Z), 0, 1) * rear * (yy > rp[1] + 9 * Z) * (np.hypot(xx - wt[0], yy - wt[1] - 14 * Z) > q); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; l = C[..., :3] @ np.array([.3, .59, .11], np.float32); band = .86 + .14 * np.sin(yy * 1.9)
    C[..., :3] = C[..., :3] * (1 - m) + (np.array([.92, .84, .50]) * (np.clip(l * 3.6 + .08, 0, .84) * band)[..., None]) * m; return C


def beheaded(C, hd, mz, wt, rp, d, act, k):
    """the cat's head off; a fore leg cut by it is sewn back to the shoulder"""
    yy, xx = np.mgrid[0:CH, 0:CW]; v = np.array(mz) - hd; n = np.linalg.norm(v) + 1e-6; e = v / n; free = act in ('stand', 'idle', 'a3', 'hit') or act == 'walk' and k < 4
    t = np.clip(((xx - hd[0]) * e[0] + (yy - hd[1]) * e[1]), 0, n + 2 * Z); q = np.hypot(xx - hd[0] - e[0] * t, yy - hd[1] - e[1] * t); w = np.array(hd) - wt; m = np.linalg.norm(w) + 1e-6; beyond = ((xx - wt[0]) * w[0] + (yy - wt[1]) * w[1]) / m > (.72 * m if d >= 2 else -99)
    if d == 0 or (d == 1 and free): C[..., :3][q < 9 * Z] *= .55; h = (q < 11 * Z) & (yy > hd[1] + 6 * Z) & (np.abs(xx - hd[0]) < 9 * Z) & (act not in ('stand', 'idle', 'walk', 'a3')) & (yy > mz[1] - 2 * Z); C[..., 3][h] = 0; return C
    air = act == 'walk' and k >= 4 and 2 <= d <= 6
    C[..., 3][(q < (11.5 if free else 8.6 if air else 9.2) * Z) & beyond & ((not air) | (yy < hd[1] + (4.5 if d >= 3 else 7) * Z))] = 0
    n_, lab, st, ce = cv2.connectedComponentsWithStats((C[..., 3] > .5).astype(np.uint8), connectivity=8)
    if n_ < 3: return C
    big = 1 + st[1:, 4].argmax(); sh = np.array(wt) * .8 + np.array(hd) * .2 + (0, 7 * Z)
    for i in range(1, n_):
        if i == big: continue
        k_ = lab == i
        if st[i, 4] < 60 * Z or act in ('die', 'dead'): C[..., 3][k_] = 0; continue
        ys, xs = np.nonzero(k_); r = np.hypot(xs - sh[0], ys - sh[1]); near = r < np.percentile(r, 12); p = np.array([xs[near].mean(), ys[near].mean()]); S_ = Sheet(); S_.stroke([sh, p], DK, 7.4 * Z); S_.stroke([sh, p], (.085, .094, .064), 5.8 * Z); S_.stroke([sh + (0, -1.2 * Z), p + (0, -1.2 * Z)], (.15, .165, .11), 1.8 * Z); C = over(grain(S_.get(), sh), C)
    return C


BULK = float(os.environ.get('BULK', '1' if THREE else '0'))                                  # a bull's frame instead of the cat's


LOCK = {}


def planted(act, d):
    """at rest the paws do not move: (the picture that shows the most claws, where they are), its paws kept on all"""
    if (act, d) not in LOCK:
        N = count(act, d); LOCK[act, d] = max((robust(C_, S_, (h_, m_, w_, r_), d, 0., act, True) for C_, S_, h_, m_, w_, r_, _ in (D.get(act, d, k) for k in (0, N // 3, 2 * N // 3))), key=lambda t: len(t[1]))
    return LOCK[act, d]


def robust(C, Sh, pts, d, q, act, probe=False):
    """taller, the limbs thick, the chest and the haunches swollen. Returns the picture, the shadow and the points moved with it"""
    hd, mz, wt, rp = [np.array(p, float) for p in pts]; yy, xx = np.mgrid[0:CH, 0:CW].astype(np.float32); ky = 1 + .13 * BULK * (1 - q); kx = 1 + BULK * {0: .26, 1: .16, 2: .07, 6: .07, 7: .16, 8: .26}.get(d, .03)
    fwd = lambda p: np.array([FX + (p[0] - FX) * kx, FY + (p[1] - FY) * ky]); hd, mz, wt, rp = map(fwd, (hd, mz, wt, rp))
    P = C.copy().astype(np.float32); P[..., :3] *= P[..., 3:]; wrap = lambda a, x, y: cv2.remap(a, x.astype(np.float32), y.astype(np.float32), cv2.INTER_LINEAR, borderValue=0)
    P = wrap(P, FX + (xx - FX) / kx, FY + (yy - FY) / ky); S = wrap(Sh.astype(np.float32), FX + (xx - FX) / kx, yy)
    m = (P[..., 3] > .5).astype(np.uint8); el = lambda r_: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * r_ * Z) | 1,) * 2)
    o = cv2.morphologyEx(m, cv2.MORPH_OPEN, el(5.5)); up_ = (yy < rp[1] + (3 if d >= 2 else 10) * Z) & (np.hypot(xx - rp[0], yy - rp[1]) < 40 * Z); m[up_ & (o == 0) & (act not in ('walk', 'a2'))] = 0      # what is left of the cat's tail
    o = cv2.morphologyEx(m, cv2.MORPH_OPEN, el(1.9)); low = yy > (wt[1] if d >= 2 else FY - 40 * Z); n_, lab, st, ce = cv2.connectedComponentsWithStats(((m > o) & low).astype(np.uint8), connectivity=8); claws = []; bd = cv2.distanceTransform(1 - o, cv2.DIST_L2, 5)
    for i in range(1, n_):                                                                      # the claws: kept thin, drawn again on the swollen paws
        if st[i, 4] < 2.2 * Z * Z: continue
        ys, xs = np.nonzero(lab == i); b = bd[ys, xs]
        if b.max() < 1.6 * Z: continue
        p0, p1 = np.array([xs[b.argmin()], ys[b.argmin()]], float), np.array([xs[b.argmax()], ys[b.argmax()]], float); w = (p1 - p0) / (np.linalg.norm(p1 - p0) + 1e-6)
        w = w + (0, .25); w /= np.linalg.norm(w); x_, y_ = p0.astype(int); z_ = lambda v: max(1, int(v * Z)); under = o[y_ + z_(5):y_ + z_(15), max(0, x_ - z_(4)):x_ + z_(4)]
        if w[1] > .05 and act not in ('die', 'dead') and (under.size == 0 or under.mean() < .22) and all(np.hypot(*(p0 - p_)) > 3.4 * Z for p_, _ in claws): claws.append((p0, w))
    n2, l2, s2_, c2 = cv2.connectedComponentsWithStats(o, connectivity=8)
    if n2 > 2:                                                                                 # a foot whose leg was too thin is tied back
        big = 1 + s2_[1:, 4].argmax(); by, bx = np.nonzero(l2 == big)
        for i in range(1, n2):
            if i == big: continue
            if s2_[i, 4] < 12 * Z * Z: o[l2 == i] = 0; continue
            ys, xs = np.nonzero(l2 == i); j = np.hypot(bx - xs.mean(), by - ys.mean()).argmin(); q_ = np.hypot(xs - bx[j], ys - by[j]).argmin()
            if act in ('die', 'dead') or np.hypot(xs[q_] - bx[j], ys[q_] - by[j]) > 26 * Z: continue
            tie = np.zeros_like(o); cv2.line(tie, (int(bx[j]), int(by[j])), (int(.6 * xs[q_] + .4 * xs.mean()), int(.6 * ys[q_] + .4 * ys.mean())), 1, max(2, int(4.4 * Z))); new = (tie > 0) & (o == 0); P[new] = (.075, .084, .058, 1); o[tie > 0] = 1
    m = o; P[m == 0] = 0
    # every limb grows outwards by r, more in front
    ph = cv2.distanceTransform(1 - m, cv2.DIST_L2, 5) - cv2.distanceTransform(m, cv2.DIST_L2, 5); g = cv2.GaussianBlur(ph, (0, 0), 1.3 * Z); gx, gy = cv2.Sobel(g, cv2.CV_32F, 1, 0, scale=1 / 8), cv2.Sobel(g, cv2.CV_32F, 0, 1, scale=1 / 8); n = np.maximum(1., np.hypot(gx, gy))
    v = rp - wt; a = np.clip(((xx - wt[0]) * v[0] + (yy - wt[1]) * v[1]) / (v @ v + 1e-6), 0, 1) if d >= 2 else 0.; r = (3.3 - .9 * a) * Z * BULK; D_ = 7 * Z; t = np.clip(ph + D_, 0, None) * r / (D_ + r); P = wrap(P, xx - gx / n * t, yy - gy / n * t); P[ph > r + .5] = 0
    e_ = np.clip((ph - r + 2.2 * Z) / (2.2 * Z), 0, 1); P[..., :3] *= (1 - .62 * e_)[..., None]                                                    # a dark rim
    if claws and (probe or act not in ('stand', 'idle')):
        S_ = Sheet(); r_ = lambda p: float(r[int(p[1]), int(p[0])]) if np.ndim(r) else float(r)
        for p0, w in claws: a0 = p0 + w * (r_(p0) - 2.6 * Z); a1 = a0 + w * 2.8 * Z + (0, .3 * Z); a2 = a0 + w * 4.9 * Z + (0, 1.2 * Z); S_.stroke([a0, a1, a2], DK, 3.3 * Z); S_.stroke([a0, a1], np.array(IV_) * .66, 2.0 * Z); S_.stroke([a1, a2], np.array(IV_) * .82, 1.2 * Z)
        c_ = S_.get().astype(np.float32); al = c_[..., 3:]; P[..., :3] = P[..., :3] * (1 - al) + c_[..., :3] * al; P[..., 3:] = np.maximum(P[..., 3:], al)
    S = cv2.dilate(S, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(5 * Z) | 1, int(3 * Z) | 1)))
    X, Y = xx.copy(), yy.copy()
    for c, R_, s in ((wt * .72 + hd * .28 + (0, 9 * Z), 31 * Z, .30), (rp + (wt - rp) * .10 + (0, 7 * Z), 24 * Z, .20)):
        w = np.clip(1 - ((X - c[0]) ** 2 + (Y - c[1]) ** 2) / R_ ** 2, 0, 1) ** 1.5 * s * BULK; X, Y = X - (X - c[0]) * w, Y - (Y - c[1]) * w
    P = wrap(P, X, Y); al = P[..., 3:]; P[..., :3] /= np.maximum(al, 1e-3)
    P[..., :3] = np.clip(P[..., :3] + 1.1 * (P[..., :3] - cv2.GaussianBlur(P[..., :3], (0, 0), 1.6)), 0, 1)                                     # crisp again; rows of scales
    p_ = (4.6 if PLATE else 3.4) * Z; Yr = (yy - wt[1] + .35 * (xx - wt[0])) / p_; Xr = (xx - wt[0] - .35 * (yy - wt[1])) / (1.25 * p_) + .5 * (np.floor(Yr) % 2); q_ = np.hypot((Xr % 1 - .5) * 1.25, (Yr % 1) - .15); sc = np.where(q_ > .62, .55, 1.22 - .45 * q_); lum = P[..., :3].max(-1); P[..., :3] *= np.where(lum < .42, 1 + (sc - 1) * .75, 1)[..., None]
    P[..., 3] = (al[..., 0] > .45) * 1.
    if probe:
        k_ = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(7 * Z) | 1,) * 2); f = cv2.morphologyEx(((S > .5) | (P[..., 3] > .5)).astype(np.uint8), cv2.MORPH_OPEN, k_); return P, claws, (S > .5) & (f > 0)      # its shadow without what is left of the cat's tail
    if act in ('stand', 'idle'):                                                                 # at rest neither the paws nor the shadow move
        P0, cl, S = planted(act, d); S = S.astype(np.float32); P[cv2.dilate((P0[..., 3] > .5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(7 * Z) | 1,) * 2)) == 0] = 0; near = np.full((CH, CW), 99., np.float32)
        for p, w in cl: q_ = p + w * 2.5 * Z; near = np.minimum(near, np.hypot((xx - q_[0]) / 1.15, yy - q_[1] + 1.5 * Z))
        k_ = near < 11.5 * Z; P[k_] = P0[k_]
    return P, S > .5, hd, mz, wt, rp


def frame(act, d, k):
    N = count(act, d); u = k / max(1, N); C, Sh, hd, mz, wt, rp, rear = D.get(*(('stand', d, k % count('stand', d)) if act == 'a3' else (act, d, k))); at = math.sin(math.pi * u); s2 = 2 * math.pi * u; q = 0.
    if act == 'die': q = min(1, 1.1 * u); q = q * q * (3 - 2 * q)
    if act == 'dead': q = 1.
    yy, xx = np.mgrid[0:CH, 0:CW]; C = C if PLATE else talons(C, wt, rp, d); C = beheaded(C, hd, mz, wt, rp, d, act, k)
    if BULK: C, Sh, hd, mz, wt, rp = robust(C, Sh, (hd, mz, wt, rp), d, q, act)
    strike = {'a1': min(1, 1.25 * at ** 1.6), 'a2': .55 * at}.get(act, 0.); roar = {'a3': min(1, 1.4 * at), 'hit': .7 * at}.get(act, 0.); run = .75 if act == 'walk' else 0.; gape = {'a1': at, 'a2': .7 * at, 'a3': min(1, 1.5 * at), 'hit': .5 * at}.get(act, .0); tg = max(0, math.sin(s2 * 2)) * .9 if act in ('stand', 'idle') else 0.
    if PLATE and act in ('stand', 'idle', 'walk'): gape = .34 + .16 * math.sin(s2)
    if act == 'die': gape = .5 * math.sin(math.pi * q); 
    B = np.array(hd) * .52 + np.array(wt) * .48 + (0, 1.0 * Z); S1 = Sheet()
    if PLATE and not (d == 0 or rear):
        R, U, F = P3.facing_axes(d); pj = lambda v: np.array(P3.proj(v)[:2]) / 8; ax = rp - np.array(wt); bk = pj(U) * .42 - pj(F) * .9; lt = pj(R)
        for i in (range(8) if d <= 4 else range(7, -1, -1)):
            for s in ((-1, 1, 0) if d not in (3, 4, 5) else (0, 1 if lt[1] > 0 else -1)):
                p = np.array(wt) + ax * ((i + (.5 if s else 0)) / 8.2) + pj(U) * (1.8 if s == 0 else .2) * Z + lt * s * 6.4 * Z; plate(S1, p - bk * 2 * Z, p + bk * (9.5 - .5 * i) * Z, ((8.2 if s == 0 else 7.) - .3 * i) * Z, 1.08 if s == 0 else .92)
    for i in range(0 if PLATE else 9):                                                                          # low spines down the back
        if d == 0 or rear: break
        p = np.array(wt) + (rp - np.array(wt)) * (i / 8.6); R, U, F = P3.facing_axes(d); bk = (np.array(P3.proj(U)[:2]) * .75 - np.array(P3.proj(F)[:2])) / 8; p = p + (np.array(P3.proj(U)[:2]) / 8 * 2.2 * Z * BULK if 2 <= d <= 6 else 0); feather(S1, p, p + bk * (6.2 - .3 * i) * (1 + .45 * BULK) * Z, 3.4 * (1 + .25 * BULK) * Z, 1.2)
    def one(kind, side, sk, sr, ph, gp, tg_):
        """a neck and its head: side -1, 0, 1"""
        global LION
        keep, LION = LION, kind == 'l'; K = neck_curve(sk, sr, q, s2 + ph, run) * (.86 if d >= 6 else .93 if d == 5 else 1) * (.66 if LION else 1)
        if side:
            for i in range(6): t = i / 5; K[i] = K[i] * (1, 1 - .20 * t if kind == 'l' else .92 - .12 * t, 1 - .06 * t) + np.array([side * (.75 + (2.6 if kind == 'l' else 2.9) * t ** .8), -.35, -.25 * (1 - t)]) * (1 - .35 * q)
        if PLATE and side and 3 <= d <= 5:
            nr_ = 1 if P3.facing_axes(d)[0][1] < 0 else -1; o_ = np.array([0, -.75, .5]) if side == nr_ else np.array([0, 1.25, -.35])
            for i in range(6): K[i] += o_ * (i / 5) * (1 - q) * (1 - .5 * sk)
        elif THREE and not side:
            for i in range(6): K[i] += np.array([0, .25, 1.15]) * (i / 5) ** 1.2 * (1 - q)
        A, H_ = Sheet(), Sheet(); P = neck(A, B, d, K, s2 + ph); y_ = side * .42 * (1 - .8 * sk); dv = np.array([y_, -.30, 1.]) * (1 - q) + np.array([.9, -.05, .45]) * q
        if sr: dv = dv * (1 - sr) + np.array([y_, .35, 1.]) * sr
        if sk: dv = dv * (1 - sk) + np.array([y_, -.42, 1.]) * sk
        (cat if PLATE else head)(H_, P[-1], d, dv, gp, tg_, q > .9); r = (grain(H_.get(), P[-1]), grain(A.get(), B)) if d >= 6 else (grain(A.get(), B), grain(H_.get(), P[-1])); LION = keep; return r
    if not THREE: parts_ = [one('l' if LION else 's', 0, strike, roar, 0, gape, tg)]
    else:
        lag = lambda o: math.sin(math.pi * min(1, max(0, (u - o) / (1 - .22)))) if act in ('a1', 'a2') else 0.; near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; parts_ = []
        for s_ in ((-1, 1, 0) if d <= 1 else (0, -1, 1) if d >= 7 else (-near, 0, near)):         # the farthest first
            if act == 'a1': w = lag({0: .10, -1: .0, 1: .22}[s_]); a_ = min(1, 1.25 * w ** 1.6) * (1 if s_ == 0 else .85); g_ = w
            else: a_, g_ = strike, gape
            parts_.append(one(THREE[s_ + 1], s_, a_, roar * (1 if s_ == 0 else .85), 1.9 * s_, g_, tg if s_ == 0 else max(0, math.sin(s2 * 2 + 2 * s_)) * .9 if act in ('stand', 'idle') else 0.))
    L = P3.Layers(CW, CH); D.tail(L, np.array(rp) + (0, 2.), d, s2, q, -24 if d <= 4 else 30); F1 = P3.Layers(CW, CH); F1.items = [i for i in L.items if i[0] >= 0]
    if PLATE:
        W_ = whip(np.array(rp) + (0, 2.), d, s2, q); img = over(W_, C) if d <= 4 else over(C, W_); F1.items = []
    else: img = over(L.render('back'), C)
    if LION and not PLATE and act not in ('die', 'dead'):
        T0 = [it for it in L.items if it[1] == 'line']; e = np.array(max(T0, key=lambda it: it[0])[2][1]); b0 = np.array(max(T0, key=lambda it: it[0])[2][0]); t = e - b0; t /= np.linalg.norm(t) + 1e-6; nr = np.array([-t[1], t[0]]); S3 = Sheet(); a0 = e - t * 11 * K8
        for i in range(11): a = -1 + 2 * i / 10; v = t + nr * a * .55 + np.array([0, .12]); v /= np.linalg.norm(v); feather(S3, a0 + nr * a * 1.6, a0 + nr * a * 1.6 + v * (15 - 4 * abs(a)) * K8, 3.6 * K8, 1. + .14 * (i % 2), .9)
        tuft = S3.get()
    else: tuft = None
    if F1.items: img = over(img, F1.render('front'))
    if tuft is not None: img = over(img, tuft)
    img = over(img, S1.get())
    for x_, y_ in parts_: img = over(over(img, x_), y_)
    return img, Sh & (img[..., 3] < .5)


def preview(rows, out, z=2, box=(150, 140, 175, 80)):
    from PIL import Image
    im = np.vstack([np.hstack([comp(*frame(a, d, k))[FY - box[2]:FY + box[3], FX - box[0]:FX + box[1]] for k in ks]) for a, d, ks in rows]); Image.fromarray(np.repeat(np.repeat(im, z, 0), z, 1)).save(out)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        import multiprocessing as mp
        jobs = [(a, d, k) for a in ('walk', 'idle', 'stand', 'hit', 'die', 'dead', 'a1', 'a2', 'a3') for d in range(9) for k in range(count(a, d))]
        with mp.get_context('fork').Pool(2) as pool: F_ = dict(zip(jobs, pool.starmap(frame, jobs, chunksize=12)))
        D.frame = lambda *a: F_[a]; D.build(sys.argv[1], 'nysp' if PLATE else {'lll': 'nys3', 'sls': 'nys4'}.get(THREE, 'nysl' if LION else 'nysr'))
    else:
        preview([('stand', d, (0, 4)) for d in (0, 2, 4, 6, 8)], '/home/claude/icons/s1.png', 2)
        preview([('walk', d, (0, 3, 6, 9)) for d in (2, 4, 6)] + [('a1', d, (3, 6, 8, 11)) for d in (0, 2, 4)] + [('a2', 4, (4, 6, 8, 10)), ('a3', 2, (3, 6, 9, 12)), ('die', 3, (4, 8, 12, 19))], '/home/claude/icons/s2.png', 2)
