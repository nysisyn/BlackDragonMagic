"""The displacer-drake (2026-12-27): half black dragon, half displacer beast: the
game's panther in black scales (works/semptriolix/semp.py: skin, followed head,
withers and rump), a third pair of legs, two tentacles from the shoulders with
thorned pads, a dragon's tail and horns, spines along the back. No wings.
frame(act, d, k) -> (rgba, shadow); acts walk idle stand hit die dead a1 a2 a3."""
import math, os, sys
if __name__ == '__main__': os.environ.setdefault('SC', '1.06')
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'semptriolix'))
import semp; semp.SC = float(os.environ.get('SC', 1.06))
from semp import *
from parts import line, over, T, P3
from scipy.interpolate import PchipInterpolator
IV_, IVD_ = (.84, .80, .64), (.50, .47, .35); SK, SH_ = (.066, .072, .054), np.array([.27, .30, .19]); K8 = semp.SC / 1.38


el5 = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))


def curve3(C, n=46):
    C = np.array(C, float); t = np.linspace(0, 1, len(C)); f = PchipInterpolator(t, C); return f(np.linspace(0, 1, n))


def place(P, base, d):
    R, U, F = P3.facing_axes(d); return [base + np.array(P3.proj(R * a * K8 + U * b * K8 + F * c * K8)[:2]) for a, b, c in P]


def tentacle(L, base, d, side, sway, strike, limp, z, near=False):
    """from the shoulder up, out and forwards; strike: whipped at what it faces; limp: on the ground"""
    s = side; g = 1.35 if near and 2 <= d <= 6 else 1.; e = -1.5 if near and 2 <= d <= 6 else 0.                      # the near one, seen from the side: higher, not across the head
    rest = [(.35 * s, .1, -.3), (1.1 * s, 1.8 * g, -1.5 + e * .3), (2.3 * s, 4.0 * g, -2.0 + e), (3.3 * s, 5.5 * g, -.7 + e), (3.8 * s, 5.8 * g, 1.0 + e), (3.9 * s, 5.2 * g, 2.5 + e)]
    whip = [(.35 * s, .1, -.3), (1.1 * s, 1.9, -.3), (1.9 * s, 3.2, 1.6), (2.0 * s, 3.0, 4.0), (1.4 * s, 1.7, 6.2), (.6 * s, .3, 7.8)]
    down = [(.35 * s, .1, -.3), (1.6 * s, -.2, -.6), (2.9 * s, -1.4, -.4), (3.9 * s, -1.7, .6), (4.5 * s, -1.8, 1.9), (4.6 * s, -1.8, 3.2)]
    C = np.array(rest) * (1 - strike) + np.array(whip) * strike; C = C * (1 - limp) + np.array(down) * limp
    for i in range(1, 6): w = (i / 5) ** 1.2 * (1 - limp); C[i] += np.array([.35 * math.sin(sway - i * .8 + s), .45 * math.sin(sway * 1. - i * .9 + s * .7), .4 * math.cos(sway - i * .7)]) * w
    P = place(curve3(C), base, d); n = len(P)
    for i in range(n - 1):
        u = i / (n - 1); w = (5.6 * (1 - u) ** .8 + 2.5) * K8; a, b = P[i], P[i + 1]; t = (b - a) / (np.linalg.norm(b - a) + 1e-9); nr = np.array([-t[1], t[0]]); up = nr if nr[1] < 0 else -nr
        line(L, z + i * .001, a, b, w + 1.0, (.016, .018, .012)); line(L, z + .06 + i * .001, a, b, w, SK); line(L, z + .12 + i * .001, a + up * w * .22, b + up * w * .22, w * .34, SH_ * (.75 + .35 * math.sin(i * 1.5)))
    # the pad: a leaf, darker, its thorns ivory
    a, t = P[-1], P[-1] - P[-5]; t = t / (np.linalg.norm(t) + 1e-9); nr = np.array([-t[1], t[0]]); ln, wd = 19 * K8, 5.6 * K8; m = 18
    for i in range(m):
        u = i / m; w = 2 * wd * math.sin(math.pi * (.12 + .80 * u)) ** .8; line(L, z + .2 + i * .001, a + t * ln * u, a + t * ln * (u + .1), w + 1.0, (.016, .018, .012)); line(L, z + .23 + i * .001, a + t * ln * u, a + t * ln * (u + .1), w, (.15, .19, .045))
        line(L, z + .26, a + t * ln * u, a + t * ln * (u + .1), w * .35, (.27, .34, .075))
    for k in (-1, 1):
        for u in (.16, .40, .64, .86):
            e = a + t * ln * u + nr * k * wd * math.sin(math.pi * (.12 + .80 * u)) * .8; v = nr * k + t * .55; v /= np.linalg.norm(v); line(L, z + .28, e, e + v * 4.6 * K8, 1.6, IVD_); line(L, z + .281, e, e + v * 3.6 * K8, .8, IV_)
    e = a + t * ln; line(L, z + .28, e, e + t * 4.6 * K8, 1.7, IVD_); line(L, z + .281, e, e + t * 4 * K8, .9, IV_)


def tail(L, rump, d, sway, limp, z):
    C = [(0, -.1, .6), (0, .1, -1.2), (0, -.5, -3.0), (0, -.7, -4.7), (0, .1, -6.2), (0, 1.3, -7.0)]; D = [(0, -.2, .6), (0, -.8, -1.), (0, -1.7, -2.6), (.4, -1.9, -4.2), (1.2, -1.9, -5.6), (2.2, -1.9, -6.6)]
    C = np.array(C, float) * (1 - limp) + np.array(D, float) * limp
    for i in range(1, 6): C[i, 0] += 1.15 * math.sin(sway - i * .95) * (i / 5) * (1 - limp) + (.5 * i / 5 if d in (0, 8) else 0)
    P = place(curve3(C), rump, d); n = len(P)
    for i in range(n - 1):
        u = i / (n - 1); w = (9.0 * (1 - u) ** .85 + 1.5) * K8; a, b = P[i], P[i + 1]; t = (b - a) / (np.linalg.norm(b - a) + 1e-9); nr = np.array([-t[1], t[0]]); up = nr if nr[1] < 0 else -nr
        line(L, z + i * .001, a, b, w + 1., (.016, .018, .012)); line(L, z + .06 + i * .001, a, b, w, SK); line(L, z + .12 + i * .001, a + up * w * .24, b + up * w * .24, w * .32, SH_ * (.8 + .35 * math.sin(i * 1.3)))
        if i % 5 == 3 and i < n - 5: line(L, z - .001, a + up * w * .3, a + up * (w * .5 + 3.4 * (1 - .4 * u)) - t * 1.6, 1.4, (.20, .24, .07))
    a, t = P[-1], P[-1] - P[-4]; t = t / (np.linalg.norm(t) + 1e-9); nr = np.array([-t[1], t[0]])                    # a dragon's spade
    for i in range(9): u = i / 9; w = 7.5 * K8 * (1 - u) ** .9 * min(1, .35 + 3 * u); line(L, z + .2, a + t * 10 * K8 * u, a + t * 10 * K8 * (u + .13), w + 1, (.016, .018, .012)); line(L, z + .21, a + t * 10 * K8 * u, a + t * 10 * K8 * (u + .13), w, (.16, .20, .05))


def horns(L, d, hb, z):
    R, U, F = P3.facing_axes(d)
    for s in (-1, 1):
        C = [(.26 * s, .0, -.10), (.85 * s, .95, -.80), (1.55 * s, 1.35, -.05), (1.60 * s, .95, 1.05), (1.10 * s, .55, 1.95)]; P = place(curve3(C, 18), hb, d); dep = float(P3.proj(R * s)[2]) if len(P3.proj(R)) > 2 else 0
        for i in range(17):
            u = i / 17; w = (3.7 * (1 - u) ** .8 + .7) * max(K8, .85); line(L, z + dep * .1 + i * 1e-3, P[i], P[i + 1], w + .9, (.05, .05, .04)); line(L, z + dep * .1 + .05 + i * 1e-3, P[i], P[i + 1], w * .85, IV_ if i % 3 else IVD_)


def legs(C, wt, rp, d, hd, mz):
    """the forelegs again, a stride behind: what hangs below the shoulders, moved along the body"""
    yy, xx = np.mgrid[0:CH, 0:CW]; v = np.array(rp) - np.array(wt); q = C.copy(); low = {5: 40, 6: 32, 7: 27, 8: 24}.get(d, 99) * semp.SC; w = 19 * semp.SC; Z = semp.SC
    if 2 <= d <= 6:                                                                              # the whole forequarter, its shoulder hidden in the flank: a leg always grows out of the body
        axis = wt[1] + (xx - wt[0]) * v[1] / (v[0] if abs(v[0]) > 1 else 1)
        sel = (xx < wt[0] + .30 * v[0]) & (xx > wt[0] - 44 * Z) & (yy > np.where(xx > wt[0], axis, wt[1]) + 5 * Z) & (yy < wt[1] + low) & (np.hypot(xx - hd[0], yy - hd[1] - 4) > 11.5 * Z) & (np.hypot(xx - mz[0], yy - mz[1]) > 7 * Z)
    else: sel = (np.abs(xx - wt[0]) < w) & (yy > wt[1] + 17 * Z) & (yy < wt[1] + low) & (np.hypot(xx - hd[0], yy - hd[1] - 5) > 14 * Z)
    m = ((q[..., 3] > .5) & sel).astype(np.uint8); n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    if 2 <= d <= 6 and n > 1:                                                                    # what holds to the shoulder
        for i in range(1, n):
            if st[i, 4] < 45: m[lab == i] = 0
    q[..., 3] *= m; M = np.float32([[1, 0, v[0] * .46], [0, 1, v[1] * .46 + 1.2 * Z]]); q[..., :3] *= q[..., 3:]; q = cv2.warpAffine(q, M, (CW, CH)); q[..., :3] = q[..., :3] / np.maximum(q[..., 3:], 1e-3) * .80; return q


def get(act, d, k):
    n, s = ACT[act]; I, Lm = nat(n, s * 9 + d, k); hd, mz, wt, rp = [np.array(p) for p in track(act, d)[k]]; rear = d <= 1 and act == 'a2' and wt[1] > hd[1] - 9
    mask = (I > 1) if rear and d == 0 else (fly_tail(I, rp, d, k) if act == 'walk' and k in FLY and d != 8 else no_tail(I, rp, d, act in ('die', 'dead')))
    if act == 'a2' and d in (5, 6, 7):                                                           # a rest of the panther's tail
        o = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, el5); yy, xx = np.mgrid[0:NH, 0:NW]; mask = mask & ((cv2.dilate(o, np.ones((5, 5), np.uint8)) > 0) | (xx < rp[0]))
        n_, lab_, st_, _ = cv2.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8); mask = np.isin(lab_, [i for i in range(1, n_) if st_[i, 4] > 60])
    C, S = skin(I, Lm, mask, wt, d, (I == 1) if act == 'walk' and k in FLY and k not in (6, 11) else shadow(I, rp, d)); f = lambda p: np.array([FX + (p[0] - NX) * semp.SC, FY + (p[1] - NY) * semp.SC])
    if act in ('a1', 'hit'):                                                                      # a thin rest of the panther's tail, hanging behind
        Z_ = semp.SC / 1.06; m_ = (C[..., 3] > .5).astype(np.uint8); r_ = f(rp); w_ = f(wt); e_ = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(2 * r * Z_) | 1,) * 2); o_ = cv2.dilate(cv2.morphologyEx(m_, cv2.MORPH_OPEN, e_(3.5 if k >= 7 else 2.3)), e_(1.2)); n_, l_, t_, _ = cv2.connectedComponentsWithStats(((m_ > 0) & (o_ == 0)).astype(np.uint8), connectivity=8)
        for i in range(1, n_):
            if t_[i, 4] < 22 * Z_ * Z_ or max(t_[i, 2], t_[i, 3]) < 11 * Z_: continue
            ys, xs = np.nonzero(l_ == i)
            if np.hypot(xs - r_[0], ys - r_[1]).min() < np.hypot(xs - w_[0], ys - w_[1]).min(): C[..., 3][l_ == i] = 0
        n_, l_, t_, _ = cv2.connectedComponentsWithStats((C[..., 3] > .5).astype(np.uint8), connectivity=8)
        for i in range(1, n_):
            if t_[i, 4] < 150 * Z_ * Z_: C[..., 3][l_ == i] = 0
    C[..., :3] = np.clip(C[..., :3] * 1.28, 0, 1); return C, S, *map(f, (hd, mz, wt, rp)), rear


def frame(act, d, k):
    N = count(act, d); u = k / max(1, N); C, S, hd, mz, wt, rp, rear = get(act, d, k); at = math.sin(math.pi * u); s2 = 2 * math.pi * u; q = 0.
    if act == 'die': q = min(1, 1.1 * u); q = q * q * (3 - 2 * q)
    if act == 'dead': q = 1.
    st = {'a1': min(1, 1.2 * at ** 1.5), 'a2': .15 * at, 'a3': min(1, 1.25 * at ** 2), 'hit': -.25 * at}.get(act, 0)
    if act == 'a1': st1 = {-1: st, 1: min(1, 1.2 * math.sin(math.pi * max(0, min(1, u * 1.25 - .25))) ** 1.5)}
    else: st1 = {-1: st, 1: st}
    L = P3.Layers(CW, CH); near = 1 if P3.facing_axes(d)[0][1] < 0 else -1
    for s in (-1, 1):
        front = d >= 5 or (s == near and d >= 2); z = (34 if s == near else 31) if front else (-14 if s == near else -18); tentacle(L, wt + np.array([0, 2.]), d, s, s2, st1[s], q, z - (60 if rear else 0), s == near)
    tail(L, rp + np.array([0, 2.]), d, s2, q, -24 if d <= 4 else 30)
    if not rear:                                                                                 # spines, from the nape to the rump
        a, b, c = hd + (wt - hd) * .45, wt, rp; pt = [a + (b - a) * t for t in np.linspace(0, 1, 5)[:-1]] + [b + (c - b) * t for t in np.linspace(0, .95, 8)]; R, U, F = P3.facing_axes(d); up = np.array(P3.proj(U)[:2]); bk = -np.array(P3.proj(F)[:2]); up = up / 8; bk = bk / 8
        if d != 0:
            for i, p in enumerate(pt): ln = (4.2 - .22 * abs(i - 4)) * K8; e = p + np.array([0, -1.0]); line(L, 26 + i * .01, e, e + up * ln + bk * ln * .8, 1.9, (.03, .034, .024)); line(L, 26.005 + i * .01, e, e + up * ln * .95 + bk * ln * .75, .95, (.34, .42, .12))
    horns(L, d, hd + (hd - mz) * .12 + np.array([0, -2.6]), 60)
    if act in ('a1', 'a3', 'hit'):                                                                # planted while it strikes
        C0, _, h0, m0, w0, r0, _ = get('stand', d, 0); Q = legs(C0, w0, r0, d, h0, m0); sh = (rp + wt - r0 - w0) / 2; Q = cv2.warpAffine(Q, np.float32([[1, 0, sh[0]], [0, 1, 0]]), (CW, CH))
    else: Q = legs(C, wt, rp, d, hd, mz)
    if act == 'walk' and (k in (2, 3) and d >= 4 or k == 4 and d >= 6): Q[..., 3] = 0                  # gathered: the hind legs are where they would be
    from dragonish import small_wings
    WB, WF = small_wings(wt + (rp - wt) * .16 + np.array([0, 3.0]), d, {'a2': .75 * at, 'hit': .25 * at}.get(act, .10 * at if act == 'a1' else 0.) * (1 - q), 1.12)
    back = over(L.render('back'), Q) if act not in ('die', 'dead') or q < .5 else L.render('back')
    img = over(over(back, WB) if not rear else back, C)
    if not rear: img = over(img, WF)
    F1 = P3.Layers(CW, CH); F1.items = [i for i in L.items if 0 <= i[0] < 60]; F2 = P3.Layers(CW, CH); F2.items = [i for i in L.items if i[0] >= 60]
    if F1.items: img = over(img, F1.render('front'))
    if d <= 5:
        R = P3.facing_axes(d)[0]; lat = np.array(P3.proj(R)[:2]) * K8; e = hd + (mz - hd) * .42 + np.array([0, -.5])
        for sd in ((-1, 1) if d <= 2 else (near,)): x, y = (int(round(v)) for v in e + lat * sd * .33); img[y, x] = (.62, 1, .15, 1); img[y, x + (1 if sd > 0 else -1)] = (.35, .75, .08, 1)
    img = over(img, F2.render('front')); return img, S & (img[..., 3] < .5)


def preview(rows, out, z=2, box=(105, 100, 120, 60)):
    from PIL import Image
    R = []
    for act, d, ks in rows:
        q = []
        for k in ks: i, s = frame(act, d, k); q.append(comp(i, s)[FY - box[2]:FY + box[3], FX - box[0]:FX + box[1]])
        R.append(np.hstack(q))
    im = np.vstack(R); Image.fromarray(np.repeat(np.repeat(im, z, 0), z, 1)).save(out)


from parts import comp
def build(out, pre='nydp'):
    import cbam
    G = {'g1': [('walk', 0), ('idle', 0), ('stand', 0), ('hit', 0), ('die', 0), ('dead', 0), ('die', 0), ('die', 1)], 'g2': [('a1', 0), ('a2', 0), ('a1', 0), ('a2', 0), ('a3', 0), ('a1', 2), ('a3', 0)]}
    for g, acts in G.items():
        fr, cyc, done = [], [], {}
        for act, how in acts:
            for d in range(9):
                if (act, d) not in done:
                    ix = []
                    for k in range(count(act, d)): img, sh = frame(act, d, k); ix.append(len(fr)); fr.append((img, sh, FX, FY))
                    done[act, d] = ix
                i = done[act, d]; cyc.append(i[::-1] if how == 1 else i[:6] if how == 2 else i)
        cbam.write(os.path.join(out, f'{pre}{g}.bam'), fr, cyc); print(g, len(fr), flush=True)


if __name__ == '__main__':
    if len(sys.argv) > 1: build(sys.argv[1])
    else: preview([('walk', d, range(0, 12)) for d in (1, 2, 3, 4, 5, 6, 7)] + [('a2', d, range(1, 13)) for d in (2, 4, 6)], '/home/claude/icons/d2.png', 1)
