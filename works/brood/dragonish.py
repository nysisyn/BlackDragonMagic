"""What the felines of the first circles take from the dragon (2026-12-28): small
wings, folded along the body, that only glide (they open in a leap); a crest of
tall hooked spines with a lime web between them."""
import math
from griffe import Sheet, D, P3, IV_, np
K8 = D.K8; DK = (.018, .021, .013)
FOLD = np.array([(.40, .10, -.1), (1.20, 1.45, -1.5), (1.55, 2.85, .30), (1.85, 2.25, -4.7), (2.00, .65, -4.5), (1.95, -.65, -3.2), (.80, -.1, -1.9)]); OPEN = np.array([(.40, .10, -.1), (1.9, 1.7, -1.0), (3.2, 2.7, .3), (5.4, 2.3, -1.4), (4.8, 1.1, -2.9), (3.2, .5, -3.5), (.70, .1, -2.9)])


def small_wing(sh, base, d, side, spread=0., g=1., lit=1.):
    P = (FOLD * (1 - spread) + OPEN * spread) * g; P[:, 0] *= side; root, elb, wri, t1, t2, t3, hip = D.place([tuple(p) for p in P], base, d); w = K8 * g
    sc = lambda a, b, q=.30: (a + b) / 2 + (wri - (a + b) / 2) * q
    sh.poly([root, elb, wri, t1, sc(t1, t2), t2, sc(t2, t3), t3, sc(t3, hip, .2), hip], np.array([.115, .160, .038]) * lit, w=1.5 * w)
    for a, b, k in ((t1, t2, 1.35), (t2, t3, 1.1), (t3, hip, .85)): sh.poly([wri + (a - wri) * .12, a * .94 + wri * .06, sc(a, b, .36), b * .92 + wri * .08], np.array([.185, .265, .052]) * lit * k, w=0)
    for t in (t1, t2, t3): sh.stroke([wri, t], DK, 2.1 * w); sh.stroke([wri, t], (.58, .60, .40), 1.1 * w)
    for a, b, q in ((root, elb, 4.6), (elb, wri, 3.6)): sh.stroke([a, b], DK, (q + 1.5) * w); sh.stroke([a, b], (.085, .094, .064), q * w); sh.stroke([a + (0, -q * .2 * w), b + (0, -q * .2 * w)], (.33, .37, .22), q * .36 * w)
    c = D.place([tuple(P[2] + np.array([.15 * side, .75, .55]) * g)], base, d)[0]; sh.stroke([wri, c], DK, 2.6 * w); sh.stroke([wri, c], IV_, 1.4 * w)


def small_wings(base, d, spread=0., g=1., apart=False):
    """(behind the body, before it); with apart, the far one seen from behind, before the body but behind the crest, comes third"""
    B, F, M = Sheet(), Sheet(), Sheet(); near = 1 if P3.facing_axes(d)[0][1] < 0 else -1
    for s in (-near, near): small_wing(M if apart and d >= 6 and s != near else F if d >= 6 or (s == near and d >= 2) else B, base, d, s, spread, g, 1. if s == near else .82)
    return (B.get(), F.get(), M.get()) if apart else (B.get(), F.get())


def crest(sh, pts, d, h, z):
    """tall spines along pts (from the nape back), hooked backwards; h: their height"""
    R, U, F = P3.facing_axes(d); up, fw = np.array(P3.proj(U)[:2]) / 8, np.array(P3.proj(F)[:2]) / 8; n = len(pts); Q = []
    for i, p in enumerate(pts):
        u = i / max(1, n - 1); k = h * (.62 + .38 * math.sin(math.pi * min(1, .25 + u * .9))) * (1 - .30 * u); a = np.array(p, float); c1, c2, e = a + up * k * .45 - fw * k * .10, a + up * k * .85 - fw * k * .28, a + up * k * .98 - fw * k * .66; Q.append((a, c1, c2, e))
    for q, r in zip(Q, Q[1:]): sh.poly([q[0], q[1] * .55 + q[2] * .45, (q[1] + r[1]) / 2 + (r[0] - r[1]) * .25, r[1] * .55 + r[2] * .45, r[0]], (.30, .46, .07), w=0); sh.poly([q[0], q[1], (q[1] * .5 + r[1] * .5) + (r[0] - r[1]) * .5, r[1], r[0]], (.16, .25, .045), w=0)
    for a, c1, c2, e in Q: sh.stroke([a, c1, c2, e], DK, 2.9 * z); sh.stroke([a, c1, c2], (.46, .66, .12), 1.0 * z)
