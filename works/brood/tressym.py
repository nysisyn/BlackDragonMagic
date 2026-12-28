"""The black draconic tressym (2026-12-27): a winged cat of the black dragon's
line, for the first circle: the great cat's body (semp.py) at a cat's size, a
round head with tall ears, a dragon's small wings and spade tail. Drawn large,
then reduced. frame(act, d, k) as displacer.py; TS: its size."""
import math, os, sys
os.environ.setdefault('SC', '1.30')
import griffe as G
from griffe import Sheet, D, P3, FX, FY, CW, CH, count, over, comp, IV_, Z, np, cv2
import parts
DK = (.018, .021, .013); TS = float(os.environ.get('TS', .425))


def face(sh, c, d, dirv, gape, dead, blink, lynx=False, eh=None, pal=None, eye=(.46, .90, .10), fwd=False, es=1., ram=False):
    """a cat's: round, short, all ears and eyes. Returns where the eyes are"""
    R, U, F = P3.facing_axes(d); pr = lambda v: np.array(P3.proj(v)[:2]) / 8; z = (1.22 if lynx else 1.26) * Z; dv = np.array(dirv, float); dv /= np.linalg.norm(dv); f = pr(R * dv[0] + U * dv[1] + F * dv[2]); lat = pr(R * (1 if abs(dv[0]) < .6 else .3) - F * dv[0]); up = pr(U * (1 - abs(dv[1]) * .4) - F * dv[1] * .6); up = up / (np.linalg.norm(up) + 1e-6)
    toward = d <= 5; front = d <= 2; lat = lat * ((1, .35) if d in (1, 2, 6, 7) else (1, 1)); wide = front or d >= 6; c = np.array(c, float); T = lambda u, v=0., s=0.: c + (f * u + up * v + lat * s) * z; B_, M_, H_ = (.125, .140, .096), (.225, .250, .165), (.40, .44, .29)
    if lynx: B_, M_, H_ = (.165, .180, .085), (.29, .31, .140), (.60, .60, .33)
    if pal: B_, M_, H_ = pal
    near = 1 if lat[1] > 0 else -1; sides = (-1, 1) if wide else (-near, near)
    T0 = T
    def muzzle():
        T = (lambda u, v=0., s=0.: T0(u * 1.0 + 3.4, v - .3, s)) if 3 <= d <= 5 else T0
        if 3 <= d <= 5: sh.stroke([T0(3., -1.6), T0(8., -1.8)], DK, 8.6 * z); sh.stroke([T0(3., -1.6), T0(8., -1.8)], M_, 6.8 * z)
        if gape > .1: sh.stroke([T(3., -3.), T(6.4, -4.2 - 4.5 * gape)], DK, 5.2 * z); sh.stroke([T(3., -3.), T(6.2, -4.2 - 4.3 * gape)], (.45, .09, .08), 3.4 * z)
        sh.disc(T(5.2, -1.8), 4.6 * z, DK); sh.disc(T(5.2, -1.8), 3.8 * z, M_)
        for s in sides: sh.disc(T(6.4, -2.4, s * 1.6), 2.1 * z, H_)
        sh.disc(T(8.0, -.8), 1.5 * z, (.05, .05, .04))
        if gape > .3:
            for s in sides: sh.stroke([T(6.8, -3.4, s * 1.7), T(6.8, -6.6, s * 1.7)], IV_, 1.7 * z)
    eh = eh or (12.2 if lynx else 15.0)
    def ears():
        h_ = 2.6 if d in (1, 2) else 0.
        for s in sides:
            a, b, e = (T(.2, 5.4 + h_ * .6, s * 1.4), T(-.8 - 0, 1.6 + h_, s * 8.6), T(-1.2, eh + h_, s * 8.6)) if wide else (T(3.0, 5.6, s * 1.6), T(-6.4, 3.4, s * 1.6), T(-3.4, eh + 1.0, s * 2.6))
            sh.poly([a, e, b], (.20, .225, .145), edge=DK, w=1.6 * z); m = (a + b) / 2
            if lynx: sh.stroke([e - up * 2.5 * z, e + up * (3.0 if not ram else 1.6) * z - f * .8 * z], DK, (2.6 if not ram else 2.2) * z)          # the tufts
            if toward: sh.poly([a * .62 + m * .38, e * .74 + m * .26, b * .62 + m * .38], (.30, .16, .13) if not lynx else (.10, .10, .05), w=0)
    def rams(which):                                                                             # from the temples outwards, then down and round to the front
        for s in which:
            C = ((0, 3.4, 5.0), (-3.5, 9.5, 14.5), (.5, 2.0, 20.5), (6.5, -7.5, 13.0)) if front else ((-.5, 5.6, 3.4), (-13.0, 9.5, 5.0), (-11.5, -8.0, 7.5), (4.5, -7.5, 6.5)) if toward else ((0, 3.0, 5.5), (-1.0, 9.5, 15.0), (-1.0, 1.5, 21.5), (1.5, -9.5, 16.5)) if d >= 7 else ((0, 3.0, 5.5), (-3.0, 9.0, 14.5), (2.0, 2.5, 20.0), (8.0, -4.5, 13.5)); C = [np.array((q[0], q[1], q[2] * s), float) for q in C]
            P = [T0(*sum(math.comb(3, j) * (1 - t) ** (3 - j) * t ** j * C[j] for j in range(4))) for t in np.linspace(0, 1, 15)]; W = [5.4 * (1 - i / 15) ** .8 + 1.0 for i in range(14)]
            for i in range(14): sh.stroke([P[i], P[i + 1]], DK, (W[i] + 1.7) * z)
            for i in range(14): sh.stroke([P[i], P[i + 1]], np.array(IV_) * (.98 if i % 3 else .70), W[i] * z)
    def horns():
        if fwd:                                                                                  # out of the temples, up, then round to the front
            for s in sides:
                C = [np.array(q, float) for q in ((-1.0, 5.0, 3.2 * s), (-5.8, 10.0, 7.6 * s), (1.0, 12.6, 11.4 * s), (8.4, 6.6, 9.4 * s))]; P = [T0(*sum(math.comb(3, j) * (1 - t) ** (3 - j) * t ** j * C[j] for j in range(4))) for t in np.linspace(0, 1, 12)]
                for i in range(11): sh.stroke([P[i], P[i + 1]], DK, (5.2 - .28 * i) * z)
                for i in range(11): sh.stroke([P[i], P[i + 1]], np.array(IV_) * (1. if i % 3 else .74), (3.5 - .25 * i) * z)
            return
        for s in sides: b, e = (T(-3.0, 5.0, s * 2.2), T(-8.0, 8.4, s * 2.6)) if d < 6 else (T(0, 5.6, s * 2.0), T(0, 11.0, s * 2.6)); sh.stroke([b, e], DK, 3.4 * z); sh.stroke([b, e], np.array(IV_) * .82, 1.8 * z)
    if not toward: muzzle()
    first = () if d == 0 else (-1, 1) if d == 8 else (-near,); last = tuple(s for s in (-1, 1) if s not in first)      # the far horn behind the head
    if ram: rams(first)
    if ram: ears() if toward else None
    elif toward and not fwd: horns(); ears()
    elif toward: ears()
    S_ = (lat * 1.7 if wide else f * 1.6) * z                                       # wider than high, lit from above
    for q, r in ((DK, 8.6), (B_, 7.6)): sh.stroke([c - S_, c + S_], q, 2 * r * z)
    for i in range(5): t = i / 4; sh.stroke([T(-.4, 1.6 + 1.6 * t) - S_ * .8, T(-.4, 1.6 + 1.6 * t) + S_ * .8], np.array(B_) * (1 - t) + np.array(M_) * t, 2 * (5.4 - 3.2 * t) * z)
    if not toward:
        for i in range(0): p = T(-1.5 - 1.5 * i, 3.0 - 3.2 * i); parts_ = up * 2.6 * z; sh.stroke([p, p + parts_], (.33, .40, .12), 1.6 * z)
    for s in (sides if toward else ()): p = T(1.5, -2.6, s * 5.0); sh.disc(p, 3.6 * z, B_)
    if lynx and toward:                                                                          # stripes on the brow
        for o in ((-2.2, 0, 2.2) if front else (0,)): sh.stroke([T(.8, 3.6, o), T(-.6, 7.4, o * 1.25)], (.05, .055, .025), 1.5 * z)
    if lynx and not ram:                                                                                     # the whiskers of a lynx: long cheeks, dark at the end
        for s in sides:
            for i, (v, l, o) in enumerate(((-1.0, 6.0, 4.2), (-3.4, 8.0, 3.0), (-5.0, 7.5, 1.2)) if toward else ((-1.0, 4.5, 4.4), (-3.0, 4.0, 3.4))): a = T(.6, v, s * 5.0); e = a + (lat * s * o - up * l - f * .6) * z; w_ = lat * 1.8 * z if wide else f * 1.8 * z; sh.poly([a - w_, e, a + w_], M_ if i != 1 else B_, edge=DK, w=1.1 * z); sh.stroke([a * .35 + e * .65, e], DK, 1.4 * z)
    if toward: muzzle()
    else: ears(); horns() if not ram else None
    if fwd and toward and not ram: horns()
    if ram: rams(last)
    E = []
    if toward:
        for s in (sides if front else (near,)): p = T(3.6, 1.6, s * (4.0 if front else 3.4)); E.append((p, s)); o = (lat * s if front else -f); o = o / (np.linalg.norm(o) + 1e-6); sh.stroke([p - o * 1.3 * z - up * .5 * z, p + o * 1.6 * z + up * 1.0 * z], DK, (4.6 if es == 1 else 3.9) * z)
        if not dead and not blink:
            for p, s in E: o = (lat * s if front else -f); o = o / (np.linalg.norm(o) + 1e-6); sh.stroke([p - o * 1.1 * es * z - up * .4 * es * z, p + o * 1.4 * es * z + up * .9 * es * z], eye, 3.0 * es * z)
    return E


def big(act, d, k):
    N = count(act, d); u = k / max(1, N); C, Sh, hd, mz, wt, rp, rear = D.get(act, d, k); at = math.sin(math.pi * u); s2 = 2 * math.pi * u; q = 0.
    if act == 'die': q = min(1, 1.1 * u); q = q * q * (3 - 2 * q)
    if act == 'dead': q = 1.
    o, fl = {'walk': (.95, .25 + .45 * math.sin(s2)), 'stand': (.62, .42 + .06 * math.sin(s2)), 'idle': (.62, .42 + .06 * math.sin(s2)), 'hit': (.92, .28 + .3 * at), 'a1': (.62 + .36 * at, .40 + .25 * at), 'a2': (.70 + .28 * at, .35 + .45 * at), 'a3': (.62 + .34 * at, .40 + .2 * at), 'die': (.62 - .2 * q, .40 - .62 * q), 'dead': (.42, -.22)}[act]
    near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; fls = {near: fl, -near: fl}
    if d in (5, 6, 7): fls[near] = fl - {5: .60, 6: .62, 7: .36}[d] * (1 - q)
    if d == 8: fls = {1: fl - .12, -1: fl - .12}
    L = P3.Layers(CW, CH); parts.wings(L, d, wt + np.array([0, 1.]), rp, o, fls, 1.18 * Z / 1.0)
    if rear: L.items = [(z - 60, a, b) for z, a, b in L.items]
    D.tail(L, rp + np.array([0, 2.]), d, s2, q, -24 if d <= 4 else 30)
    v = mz - hd; n = np.linalg.norm(v) + 1e-6; H = Sheet(); gape = {'a1': at, 'a2': .7 * at, 'a3': at, 'hit': .7 * at}.get(act, 0.); dv = (0, -.12 - .25 * (act == 'a1') * at, 1.) if q < .5 else (.8, -.1, .5)
    c = np.array(hd) + (np.array(mz) - hd) * .25 + (0, -2.5 * Z); face(H, c, d, dv, gape, q > .9, act == 'idle' and k in (3, 4))
    F1 = P3.Layers(CW, CH); F1.items = [i for i in L.items if i[0] >= 0]; img = over(L.render('back'), C)
    if d >= 6: img = over(img, H.get()); img = over(img, F1.render('front')) if F1.items else img
    else: img = over(img, F1.render('front')) if F1.items else img; img = over(img, H.get())
    return img, Sh


def frame(act, d, k):
    a, S = big(act, d, k); a = a.astype(np.float32); a[..., :3] *= a[..., 3:]; w, h = round(CW * TS), round(CH * TS); a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); S = cv2.resize(S.astype(np.float32), (w, h), interpolation=cv2.INTER_AREA)
    al = a[..., 3:]; c = a[..., :3] / np.maximum(al, 1e-3); c = np.clip(c + .7 * (c - cv2.GaussianBlur(c, (0, 0), .9)), 0, 1) * 1.10; O = np.zeros((CH, CW, 4), np.float32); T = np.zeros((CH, CW), bool); x, y = FX - round(FX * TS), FY - round(FY * TS)
    O[y:y + h, x:x + w] = np.dstack([np.clip(c, 0, 1), (al[..., 0] > .42) * 1.]); T[y:y + h, x:x + w] = S > .5; return O, T & (O[..., 3] < .5)


def preview(rows, out, z=4, box=(48, 48, 58, 26)):
    from PIL import Image
    im = np.vstack([np.hstack([comp(*frame(a, d, k))[FY - box[2]:FY + box[3], FX - box[0]:FX + box[1]] for k in ks]) for a, d, ks in rows]); Image.fromarray(np.repeat(np.repeat(im, z, 0), z, 1)).save(out)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        import multiprocessing as mp
        jobs = [(a, d, k) for a in ('walk', 'idle', 'stand', 'hit', 'die', 'dead', 'a1', 'a2', 'a3') for d in range(9) for k in range(count(a, d))]
        with mp.get_context('fork').Pool(2) as pool: F_ = dict(zip(jobs, pool.starmap(frame, jobs, chunksize=12)))
        D.frame = lambda *a: F_[a]; D.build(sys.argv[1], 'nyts')
    else: preview([('stand', d, (0, 3)) + () for d in range(0)] + [(a, d, ks) for a, d, ks in (('stand', 0, (0, 3, 6)), ('stand', 2, (0, 3, 6)), ('stand', 4, (0, 3, 6)), ('stand', 6, (0, 3, 6)), ('stand', 8, (0, 3, 6)), ('walk', 2, (2, 6, 9)), ('walk', 4, (2, 6, 9)), ('a1', 2, (3, 6, 9)), ('a2', 3, (4, 7, 10)), ('die', 3, (6, 11, 19)))], '/home/claude/icons/ts.png')
