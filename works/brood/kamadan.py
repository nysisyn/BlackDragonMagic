"""The draconic kamadan (2026-12-27): a leopard with six serpents on its shoulders,
here six young black dragons' heads on long necks; for the third circle. Black
coat, olive rosettes, a dragon's tail. frame(act, d, k) as tressym.py."""
import math, os, sys
os.environ.setdefault('SC', '1.30'); os.environ.setdefault('TS', '.70')
import sirrush as S
import tressym as Y
from tressym import Sheet, D, P3, FX, FY, CW, CH, count, over, comp, IV_, Z, np, cv2, DK, face
from dragonish import small_wings
S.BULK = .42; K8 = D.K8
_r = np.random.default_rng(4); ROS = [(i * .27 + _r.uniform(-.02, .02) + (.135 if j % 2 else 0), j * 10.4 + _r.uniform(-1, 1), _r.uniform(3.3, 4.0), _r.uniform(0, 6.28)) for i in range(-2, 6) for j in range(-1, 4)]


def coat(C, wt, rp, d):
    """rosettes: broken rings, olive on the black"""
    yy, xx = np.mgrid[0:CH, 0:CW]; v = np.array(rp) - wt; n = np.linalg.norm(v) + 1e-6; ax = v / n; ln = max(n, 30 * Z); a = C[..., 3] > .5; lum = C[..., :3].max(-1); C[..., :3] *= .80
    for u, w, r, o in ROS:
        p = np.array(wt) + ax * u * ln + (np.array([0, w]) if 2 <= d <= 6 else np.array([w - 12, 6 + 10 * u])) * Z; dx, dy = (xx - p[0]) / 1.2, yy - p[1]; q = np.hypot(dx, dy) / (r * Z); g = np.cos(3 * np.arctan2(dy, dx) + o) > -.75; m = (q < 1) & (q > .52) & g & a
        C[..., :3][m] = np.clip(np.array([.40, .45, .16]) * (.45 + 1.7 * lum[m])[..., None], 0, 1); C[..., :3][(q <= .52) & a] *= .8
    return C


REST = [[(.4, .2, .2), (.9, 1.5, .5), (1.5, 2.6, 1.6), (1.7, 2.8, 2.9), (1.6, 2.5, 4.1)], [(.5, .3, -.2), (1.4, 2.0, -.6), (2.0, 3.8, -.5), (2.7, 5.0, .4), (3.1, 4.9, 1.7)], [(.5, .2, -.6), (1.5, 1.5, -1.6), (2.8, 2.6, -1.7), (3.9, 3.7, -1.1), (4.5, 3.8, .1)]]
WHIP = [[(.4, .2, .2), (.8, 1.4, 1.2), (1.1, 1.8, 3.0), (1.0, 1.3, 4.9), (.8, .4, 6.4)], [(.5, .3, -.2), (1.3, 2.2, .4), (1.9, 3.0, 2.3), (1.9, 2.6, 4.4), (1.6, 1.6, 6.2)], [(.5, .2, -.6), (1.7, 1.6, -.4), (2.8, 2.2, 1.2), (3.2, 1.8, 3.3), (2.7, .9, 5.3)]]
LIMP = [[(.4, .2, .2), (1.1, .1, .9), (1.7, -.9, 1.9), (2.0, -1.4, 3.0), (2.4, -1.5, 4.0)], [(.5, .3, -.2), (1.6, 0, .1), (2.6, -1.1, .3), (3.5, -1.4, .9), (4.2, -1.5, 1.8)], [(.5, .2, -.6), (1.6, 0, -1.1), (2.6, -1.1, -1.4), (3.6, -1.4, -1.3), (4.5, -1.5, -.8)]]


def serpent(sh, base, d, side, j, ph, st, q, dead, tongue, near):
    C = np.array(REST[j], float) * (1 - st) + np.array(WHIP[j]) * st; C = C * (1 - q) + np.array(LIMP[j]) * q
    for i in range(1, 5): w = (i / 4) * (1 - q) * (1 - .6 * st); C[i] += np.array([.42 * math.sin(ph - i * 1.1), .30 * math.sin(ph * 1. - i * 1.3 + 1), .32 * math.cos(ph - i)]) * w
    if near and 2 <= d <= 5: C[:, 1] *= 1 + .42 * (1 - q); C[:, 0] *= .72; C[:, 2] += (.9 - .55 * j) * np.linspace(0, 1, 5) * (1 - q)          # the near ones higher, off the flank
    if d >= 6: C[:, 0] *= 1 + .35 * np.linspace(0, 1, 5); C[:, 2] -= (1.3 if j else 0) * np.linspace(0, 1, 5) * (1 - q)                 # seen from behind: spread, off the head
    C[:, 0] *= side; P = np.array(D.place(D.curve3(C, 26), base, d)); n = len(P); W = lambda u: (6.0 - 1.9 * u) * K8
    for i in range(n - 1): sh.stroke([P[i], P[i + 1]], DK, W(i / n) + 1.9 * K8)
    for i in range(n - 1): sh.stroke([P[i], P[i + 1]], (.115, .150, .050), W(i / n))
    for i in range(1, n - 1):
        t = P[i + 1] - P[i - 1]; t = t / (np.linalg.norm(t) + 1e-6); nr = np.array([-t[1], t[0]]); nr = nr if nr @ np.array([-.4, -.9]) > 0 else -nr; w = W(i / n); sh.stroke([P[i] + nr * w * .20 - t * .5, P[i] + nr * w * .20 + t * .5], (.27, .34, .11) if i % 4 < 2 else (.17, .215, .07), w * .36)
        if i % 4 == 0: sh.stroke([P[i] - nr * w * .42, P[i] - nr * w * .1], (.42, .44, .26), 1.1 * K8)
    R, U, F = P3.facing_axes(d); fw = np.array(P3.proj(F * 1. + R * side * .25 - U * (.15 + .3 * st))[:2]) / 8; t = P[-1] - P[-4]; t = t / (np.linalg.norm(t) + 1e-6); f = t * .45 + fw * 1.0; m = np.linalg.norm(f); f = f / max(m, .45); up = np.array([0., -1.]) if abs(f[0]) > .35 else np.array([-1. * side, 0.]); up = up - f * (up @ f); up = up / (np.linalg.norm(up) + 1e-6); c = P[-1]; z = K8 * 1.62
    T = lambda u, v=0.: c + f * u * z + up * v * z
    fr_ = abs(f[0]) <= .35; B0, B1, B2 = (.47, .47, .35), (.69, .68, .54), (.92, .91, .78); g = st if not dead else .5                       # a bare skull, as the dracimera's
    def horn(s):
        C_ = [np.array(q, float) for q in (((-.6, 1.9), (-4.2, 3.8), (-2.2, 6.4), (3.8, 4.6)) if not fr_ else ((-.6, 2.0 * s), (-3.8, 5.0 * s), (.4, 7.4 * s), (5.0, 4.8 * s)))]; H_ = [T(*sum(math.comb(3, j) * (1 - t) ** (3 - j) * t ** j * C_[j] for j in range(4))) for t in np.linspace(0, 1, 9)]
        for i in range(8): sh.stroke([H_[i], H_[i + 1]], DK, (3.5 - .16 * i) * z)
        for i in range(8): sh.stroke([H_[i], H_[i + 1]], B1 if i % 3 else B0, (2.2 - .16 * i) * z)
    if g > .15: sh.stroke([T(0, -1), T(7.6, -1.6 - 4.0 * g)], DK, 3.8 * z); sh.stroke([T(1.5, -1), T(6.4, -1.4 - 2.4 * g)], (.30, .62, .08), 2.6 * z); sh.stroke([T(0, -1.2), T(7.4, -1.8 - 3.9 * g)], B0, 2.0 * z)
    if tongue: e = T(12.5, -.6); sh.stroke([T(7, -.4), e], (.66, .12, .10), 1.0 * z)
    if fr_ and d >= 6: horn(1); horn(-1)
    sh.stroke([T(0), T(3)], DK, 8.2 * z); sh.stroke([T(2), T(8.4, -.4)], DK, 5.6 * z); sh.stroke([T(0), T(3)], B1, 6.4 * z); sh.stroke([T(2), T(8.2, -.4)], B1, 3.9 * z); sh.stroke([T(.2, 1.5), T(7.4, .7)], B2, 1.8 * z)
    if not fr_: [sh.stroke([T(u, -1.6), T(u + .2, -3.4)], B2, .9 * z) for u in (4.6, 7.4)]
    if not (fr_ and d >= 6): horn(1); (horn(-1) if fr_ else None)
    if d <= 5:
        for v in ((1.9, -1.9) if fr_ else (1.0,)): sh.disc(T(2.8, v), 1.75 * z, (.03, .035, .02)); (sh.disc(T(2.9, v), 1.05 * z, (.55, 1., .12)) if not dead else None)


def big(act, d, k):
    N = count(act, d); u = k / max(1, N); C, Sh, hd, mz, wt, rp, rear = D.get(act, d, k); at = math.sin(math.pi * u); s2 = 2 * math.pi * u; q = 0.
    if act == 'die': q = min(1, 1.1 * u); q = q * q * (3 - 2 * q)
    if act == 'dead': q = 1.
    C, Sh, hd, mz, wt, rp = S.robust(C, Sh, (hd, mz, wt, rp), d, q, act); iv = (C[..., 2] > .42) & (C[..., 3] > .5); keep = C[..., :3].copy(); C = coat(C, wt, rp, d); C[iv, :3] = keep[iv]
    gape = {'a1': .6 * at, 'a2': .8 * at, 'a3': at, 'hit': .7 * at}.get(act, 0.); dv = (0, -.12 - .25 * (act == 'a1') * at, 1.) if q < .5 else (.8, -.1, .5); c = np.array(hd) + (np.array(mz) - hd) * .22 + (0, -2.5 * Z); H = Sheet(); face(H, c, d, dv, gape, q > .9, act == 'idle' and k in (3, 4), eh=10.0, fwd=True, pal=((.095, .108, .070), (.165, .185, .115), (.36, .40, .24)))
    if d <= 5:                                                                                   # spots on the brow
        ln = np.array(P3.proj(P3.facing_axes(d)[0])[:2]) / 8 * (1 if d <= 2 else 0) - np.array(P3.proj(P3.facing_axes(d)[2])[:2]) / 8 * (0 if d <= 2 else 1)
        for o, h in ((-4.6, 5.6), (-1.7, 7.6), (1.7, 7.6), (4.6, 5.6)): p = c + ln * o * Z * (1 if d <= 2 else .8) - (0, h * Z); H.disc(p, 1.25 * Z, (.40, .46, .16))
        if d >= 3:
            for u, h in ((3.0, 2.5), (5.0, -1.5), (6.5, 3.5)): fw = np.array(P3.proj(P3.facing_axes(d)[2])[:2]) / 8; H.disc(c - fw * u * Z - (0, h * Z), 1.5 * Z, (.36, .42, .15)); H.disc(c - fw * u * Z - (0, h * Z), .6 * Z, (.05, .06, .035))
    near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; base = np.array(wt) + (np.array(rp) - wt) * .10 + (0, 2.0 * Z); far, nr, mid = Sheet(), Sheet(), Sheet()
    for s in (-near, near):
        for j in (2, 1, 0) if d <= 4 else (0, 1, 2):
            lag = min(1, max(0, (u - .06 * j - (.05 if s > 0 else 0)) / .78)); st = {'a1': math.sin(math.pi * lag) ** 1.4, 'a3': math.sin(math.pi * lag) ** 1.4, 'a2': .5 * at, 'hit': .3 * at}.get(act, 0.); tg = act in ('stand', 'idle') and math.sin(s2 * 2 + j * 2.1 + s) > .72
            serpent(far if s != near and 2 <= d <= 4 else mid if d >= 6 and j == 0 else nr, base, d, s, j, s2 + j * 1.9 + s * .8, st, q, q > .9, tg, s == near)
    L = P3.Layers(CW, CH); D.tail(L, np.array(rp) + (0, 2.), d, s2, q, -24 if d <= 4 else 30); F1 = P3.Layers(CW, CH); F1.items = [i for i in L.items if i[0] >= 0]
    WB, WF = small_wings(np.array(wt) + (np.array(rp) - wt) * .30 + (0, 2 * Z), d, {'a2': .8 * at, 'hit': .3 * at, 'a1': .12 * at}.get(act, 0.) * (1 - q), 1.12)
    img = over(over(over(L.render('back'), WB) if not rear else L.render('back'), far.get()), C)
    if not rear: img = over(img, WF)
    if F1.items: img = over(img, F1.render('front'))
    n_, h_ = nr.get(), S.grain(H.get(), c); img = over(over(over(img, mid.get()), h_), n_) if d >= 6 else over(over(img, n_), h_)
    return img, Sh


Y.big = big
if __name__ == '__main__':
    if len(sys.argv) > 1:
        import multiprocessing as mp
        jobs = [(a, d, k) for a in ('walk', 'idle', 'stand', 'hit', 'die', 'dead', 'a1', 'a2', 'a3') for d in range(9) for k in range(count(a, d))]
        with mp.get_context('fork').Pool(2) as pool: F_ = dict(zip(jobs, pool.starmap(Y.frame, jobs, chunksize=12)))
        D.frame = lambda *a: F_[a]; D.build(sys.argv[1], 'nykm')
    else: Y.preview([('stand', 0, (0, 3, 6)), ('stand', 2, (0, 3, 6)), ('stand', 4, (0, 3, 6)), ('stand', 6, (0, 3, 6)), ('stand', 8, (0, 3, 6)), ('walk', 2, (2, 6, 9)), ('walk', 4, (2, 6, 9)), ('a1', 2, (3, 6, 9)), ('a2', 3, (4, 7, 10)), ('die', 3, (6, 11, 19))], '/home/claude/icons/ts.png', 4, (72, 68, 84, 38))
