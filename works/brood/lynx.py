"""The draconic swamplight lynx (2026-12-27): the marsh lynx of the Monster Manual II
(olive coat, large paws, small head, short tail, lights at will) in the black
dragon's line, for the second circle: spots that shine like marsh lights, the end
of the tail too; small horns, spines, no wings. frame(act, d, k) as tressym.py."""
import math, os, sys
os.environ.setdefault('SC', '1.30'); os.environ.setdefault('TS', '.60')
import sirrush as S
import tressym as Y
from tressym import Sheet, D, P3, FX, FY, CW, CH, count, over, comp, IV_, Z, np, cv2, DK, face
from dragonish import small_wings, crest
S.BULK = .55; GL, GD = np.array([.62, 1., .22]), np.array([.24, .42, .05])
_r = np.random.default_rng(11); SPOT = [(i * .15 + _r.uniform(-.03, .03) + (.075 if j % 2 else 0), j * 7.5 + _r.uniform(-1.4, 1.4), _r.uniform(1.0, 1.9), (i * 5 + j * 3) % 11 == 0) for i in range(-2, 10) for j in range(-1, 6)]


def coat(C, wt, rp, d, s2):
    """olive, with a lynx's spots; one in five shines"""
    yy, xx = np.mgrid[0:CH, 0:CW]; l = C[..., :3].max(-1); C[..., :3] = np.clip(l[..., None] * np.array([.80, .88, .62]) * .92, 0, 1); v = np.array(rp) - wt; n = np.linalg.norm(v) + 1e-6
    ax = v / n; dn = np.array([0., 1.]); ln = max(n, 30 * Z); a = C[..., 3] > .5
    for u, w, r, lit in SPOT:
        p = np.array(wt) + ax * u * ln + (dn * w if 2 <= d <= 6 else np.array([(w - 12) * 1.0, 6 + 10 * u])) * Z + (0, 1 * Z); q = np.hypot((xx - p[0]) / 1.25, yy - p[1]) / (r * Z); m = (q < (1.25 if lit else 1)) & a
        if lit: g = .62 + .38 * math.sin(s2 + u * 9 + w); C[..., :3][(q < 1.7) & a] = GD * (.55 + .5 * g); C[..., :3][m] = GL * g + GD * (1 - g)
        else: C[..., :3][m] = np.clip(C[..., :3][m] * .8 + np.array([.060, .078, .022]), 0, 1)                 # its spots, faint
    return C


def bob(base, d, s2, q):
    """a short tail that carries its light"""
    C = np.array([(0, .0, .5), (0, .5, -.9), (.25 * math.sin(s2), 1.3, -1.9), (.45 * math.sin(s2), 2.4, -2.3)]) * (1 - q) + np.array([(0, -.2, .5), (0, -.8, -.9), (.4, -1.3, -1.9), (.9, -1.4, -2.6)]) * q
    P = np.array(D.place(D.curve3(C, 14), base, d)); S_ = Sheet(); g = .7 + .3 * math.sin(s2)
    for w, c in ((9.0, DK), (7.0, (.090, .100, .062)), (2.4, (.22, .245, .15))): S_.stroke([p - (0, 1.2 * Z if w < 3 else 0) for p in P], c, w * Z)
    e = P[-1]; S_.stroke([P[-4], P[-3]], DK, 7.2 * Z); S_.disc(e, 4.8 * Z, DK); S_.disc(e, 4.0 * Z, GD * (.9 + .4 * g)); S_.disc(e, 2.6 * Z, GL * g + GD * (1 - g)); S_.disc(e + (-.6 * Z, -.8 * Z), 1.2 * Z, (.92, 1., .65)); return S_.get()


def big(act, d, k):
    N = count(act, d); u = k / max(1, N); C, Sh, hd, mz, wt, rp, rear = D.get(act, d, k); at = math.sin(math.pi * u); s2 = 2 * math.pi * u; q = 0.
    if act == 'die': q = min(1, 1.1 * u); q = q * q * (3 - 2 * q)
    if act == 'dead': q = 1.
    C, Sh, hd, mz, wt, rp = S.robust(C, Sh, (hd, mz, wt, rp), d, q, act); ivory = (C[..., 2] > .42) & (C[..., 3] > .5); keep = C[..., :3].copy(); C = coat(C, wt, rp, d, s2); C[ivory, :3] = keep[ivory]
    H, Nk, B = Sheet(), Sheet(), Sheet(); gape = {'a1': at, 'a2': .7 * at, 'a3': at, 'hit': .7 * at}.get(act, 0.); dv = (0, -.12 - .25 * (act == 'a1') * at, 1.) if q < .5 else (.8, -.1, .5); c = np.array(hd) + (np.array(mz) - hd) * .20 + (0, -3.0 * Z)
    R, U, F = P3.facing_axes(d); fw, lt, up = (np.array(P3.proj(x)[:2]) / 8 for x in (F, R, U)); a0 = np.array(wt) * .8 + np.array(rp) * .2 + (0, 5 * Z)
    if not rear:
        a_ = c - fw * 5 * Z + up * 5 * Z; pts = [a_ + (np.array(wt) + up * 3 * Z - a_) * t for t in (0, .5)] + [np.array(wt) + (np.array(rp) - wt) * t + up * 3.2 * Z for t in np.linspace(0, .92, 7)]; crest(B, pts, d, 17 * Z, Z)
    WB, WF, WM = small_wings(np.array(wt) + (np.array(rp) - wt) * .14 + (0, 3 * Z), d, {'a2': .8 * at, 'hit': .3 * at, 'a1': .15 * at}.get(act, 0.) * (1 - q), 1.05, True)
    face(H, c, d, dv, gape, q > .9, act == 'idle' and k in (3, 4), lynx=True, eye=(.95, .97, .90), fwd=True, es=.58, pal=((.085, .095, .060), (.160, .178, .112), (.34, .37, .24)))
    for u, v, r_ in ((2.0, 4.5, 1.3), (5.0, 3.0, 1.5), (6.0, -1.0, 1.4), (3.0, -3.0, 1.2)) if d >= 3 else (): H.disc(c - fw * u * Z - (0, v * Z), r_ * Z, (.055, .06, .028))
    T_ = bob(np.array(rp) + (0, 1 * Z), d, s2, q); n_, h_ = Nk.get(), S.grain(H.get(), c)
    img = over(over(WB, T_) if d <= 4 else WB, C) if not rear else over(T_, C)
    if not rear: img = over(over(img, WM), B.get()); img = over(img, WF)                                   # the far wing, the crest, the near wing
    img = over(img, h_)
    if d >= 5: img = over(img, T_)
    return img, Sh


Y.big = big
if __name__ == '__main__':
    if len(sys.argv) > 1:
        import multiprocessing as mp
        jobs = [(a, d, k) for a in ('walk', 'idle', 'stand', 'hit', 'die', 'dead', 'a1', 'a2', 'a3') for d in range(9) for k in range(count(a, d))]
        with mp.get_context('fork').Pool(2) as pool: F_ = dict(zip(jobs, pool.starmap(Y.frame, jobs, chunksize=12)))
        D.frame = lambda *a: F_[a]; D.build(sys.argv[1], 'nylx')
    else: Y.preview([('stand', 0, (0, 3, 6)), ('stand', 2, (0, 3, 6)), ('stand', 4, (0, 3, 6)), ('stand', 6, (0, 3, 6)), ('stand', 8, (0, 3, 6)), ('walk', 2, (2, 6, 9)), ('walk', 4, (2, 6, 9)), ('a1', 2, (3, 6, 9)), ('a2', 3, (4, 7, 10)), ('die', 3, (6, 11, 19))], '/home/claude/icons/ts.png', 4, (62, 58, 72, 34))
