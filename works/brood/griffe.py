"""The black dracogriff (2026-12-27): half black dragon, half griffon: the game's
panther in black scales (semp.py), an eagle's head with an ivory beak and a
dragon's horns, a ruff of feathers, talons in front, wings of black feathers
edged with olive on a dragon's arm, a dragon's tail.
frame(act, d, k) -> (rgba, shadow), as displacer.py."""
import math, os, sys
import numpy as np, cv2, cairocffi as cairo
os.environ.setdefault('SC', '1.18')
import displacer as D
from displacer import semp, P3, FX, FY, CW, CH, NX, NY, ACT, count, over, place, curve3, line, comp, K8, IV_, IVD_
S = 4; Z = semp.SC


class Sheet:
    """a cairo layer the size of the canvas"""
    def __init__(s): s.sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW * S, CH * S); s.c = cairo.Context(s.sf); s.c.scale(S, S); s.c.translate(.5, .5); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.set_line_cap(cairo.LINE_CAP_ROUND)
    def poly(s, pts, col, edge=(.018, .021, .013), w=.9):
        c = s.c
        for i, p in enumerate(pts): (c.move_to if i == 0 else c.line_to)(*p)
        c.close_path(); c.set_source_rgb(*np.clip(col, 0, 1)); c.fill_preserve()
        if w: c.set_source_rgb(*edge); c.set_line_width(w); c.stroke()
        else: c.new_path()
    def stroke(s, pts, col, w):
        for i, p in enumerate(pts): (s.c.move_to if i == 0 else s.c.line_to)(*p)
        s.c.set_source_rgb(*np.clip(col, 0, 1)); s.c.set_line_width(w); s.c.stroke()
    def disc(s, p, r, col): s.c.arc(p[0], p[1], r, 0, 7); s.c.set_source_rgb(*np.clip(col, 0, 1)); s.c.fill()
    def get(s):
        a = np.frombuffer(s.sf.get_data(), np.uint8).reshape(CH * S, CW * S, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255; a = cv2.resize(a, (CW, CH), interpolation=cv2.INTER_AREA); al = a[..., 3:]
        a[..., :3] /= np.maximum(al, 1e-3); a[..., 3] = np.clip((a[..., 3] - .25) * 2, 0, 1); return a


def feather(sh, a, b, w, shade, tip=1.):
    """a leaf from a to b, w wide, dark, its end olive, its quill lighter"""
    a, b = np.array(a, float), np.array(b, float); t = b - a; n = np.linalg.norm(t)
    if n < 1.5: return
    t /= n; nr = np.array([-t[1], t[0]]); U = (0, .15, .45, .72, .9, 1.); W = (.35, .8, 1., .92, .62, .05)
    L = [a + t * n * u + nr * w * q / 2 for u, q in zip(U, W)]; R = [a + t * n * u - nr * w * q / 2 for u, q in zip(U, W)]
    sh.poly(L + R[::-1], np.array([.105, .118, .078]) * shade)
    if tip: k = 3; sh.poly(L[k:] + R[:k - 1:-1], np.array([.215, .275, .062]) * shade * tip, w=0)
    sh.stroke([a + t * n * .1, a + t * n * .88], np.array([.25, .29, .17]) * shade, .45)


def wing(sh, base, d, side, open_, flap, limp=0.):
    s = side; th = flap
    def P(a, b, c): a2 = a * math.cos(th) - b * math.sin(th); b2 = a * math.sin(th) + b * math.cos(th); return (s * a2, b2, c)
    o = open_
    root, elb, wri = (.35, .15, -.1), (1.7, 1.5 * o + .3, -1.3), (3.2 + .6 * o, 2.6 * o + .3, .5)
    g = lambda p: place([P(*p)], base, d)[0]; r_, e_, w_ = map(g, (root, elb, wri)); lit = .85 + .35 * max(0., math.cos(th - .5)) * (1 if d >= 4 else .8)
    F_ = []
    for i in range(10):                                                                        # the primaries: from the arm's line back and down
        u = i / 9; an = math.radians(62 - 128 * u); ln = (7.4 - 2.2 * u) * (.75 + .25 * o); tip = (wri[0] + ln * math.cos(an) * (.55 + .45 * o), wri[1] + ln * math.sin(an) * .62 * (.4 + .6 * o), wri[2] - ln * (.25 + .62 * u)); F_.append((w_, g(tip), 1.75, 1 - .16 * u))
    arm = lambda u: np.array(wri) * (1 - u / .5) + np.array(elb) * (u / .5) if u < .5 else np.array(elb) * (1 - (u - .5) / .5) + np.array(root) * ((u - .5) / .5)
    t0, t1 = np.array(wri) + (.45, -1.7 * (.5 + .5 * o), -4.6), np.array(root) + (.25, .2, -4.0)
    for i in range(13): u = i / 12; q = arm(u); tip = t0 * (1 - u) + t1 * u + (0, -.45 * math.sin(math.pi * u), 0); F_.append((g(q), g(tip), 2.0, .88 - .08 * u))      # the secondaries, one sheet from the wrist to the back
    for a, b, w, m in F_: feather(sh, a, b, w * 8 * K8 * .42, lit * m)
    for i in range(12):                                                                        # the coverts
        u = i / 11; q = arm(u); tip = q + (t0 * (1 - u) + t1 * u - q) * .52; feather(sh, g(q), g(tip), 6.0 * K8, lit * 1.12, .55)
    for i in range(5):
        u = i / 4; an = math.radians(50 - 95 * u); tip = (wri[0] + 2.7 * math.cos(an), wri[1] + 2.7 * math.sin(an) * .6, wri[2] - 2.7 * (.2 + .6 * u)); feather(sh, w_, g(tip), 5.6 * K8, lit * 1.12, .55)
    for a, b, w in ((r_, e_, 5.4), (e_, w_, 4.0)): sh.stroke([a, b], (.018, .021, .013), (w + 1.4) * K8); sh.stroke([a, b], (.075, .082, .058), w * K8); sh.stroke([a + (0, -w * .2), b + (0, -w * .2)], (.24, .27, .16), w * .3 * K8)
    c = g((wri[0] + .3, wri[1] + .9, wri[2] + .5)); sh.stroke([w_, c], IVD_, 2.1 * K8); sh.stroke([w_, c], IV_, 1.2 * K8)                # a dragon's claw at the wrist


def head(sh, d, hd, mz, k, gape=0.):
    """an eagle's: skull, hooked beak, crest"""
    R, U, F = P3.facing_axes(d); v = np.array(mz, float) - hd; n = np.linalg.norm(v); f3 = F * .90 - U * .38; f2 = np.array(P3.proj(f3)[:2]) * 1.25; lat = np.array(P3.proj(R)[:2]) / 8; up = np.array([0, -1.])
    if n > 2 and act_turns(k): f2 = v / n * np.linalg.norm(f2)
    z = 1.08 * Z; c = np.array(hd, float) + (0, -1.5 * z); f = f2 * z / 8; L = np.linalg.norm(f) + 1e-6; e = f / L; side = 2 <= d <= 6; seen = d <= 5; perp = np.array([-e[1], e[0]]); perp = perp if perp[1] < 0 else -perp
    def beak():
        ln = 11.5 * z * max(.45, min(1, L)); w = 4.6 * z; b = c + e * 4.6 * z
        if d in (0, 1):
            t = b + e * ln * .95 + (0, 1.5 * z); q = np.array([1, 0.]) if d == 0 else lat / (np.linalg.norm(lat) + 1e-6)
            sh.poly([b - q * w * .85, b - q * w * .62 + e * ln * .45, t, b + q * w * .62 + e * ln * .45, b + q * w * .85, b + up * w * .55], IV_); sh.poly([b - q * w * .28 + e * ln * .1, t, b + q * w * .28 + e * ln * .1], np.array(IV_) * 1.12, w=0)
            for s in (-1, 1): sh.disc(b + q * s * w * .32 + e * ln * .18, .55 * z, (.07, .07, .05))
            return
        g = gape * 3.2 * z; dn = -perp
        sh.poly([b + dn * w * .15, b + e * ln * .62 + dn * (w * .25 + g), b + e * ln * .42 + dn * (w * .62 + g), b + dn * w * .85], np.array(IVD_) * 1.05)                          # the lower jaw
        if gape > .2: sh.poly([b + dn * w * .1, b + e * ln * .6 + dn * w * .05, b + e * ln * .5 + dn * (w * .2 + g * .8), b + dn * w * .5], (.24, .05, .045), w=0)
        sh.poly([b + perp * w * .85, b + e * ln * .42 + perp * w * .80, b + e * ln * .80 + perp * w * .35, b + e * ln * 1.0 + dn * w * .45, b + e * ln * .93 + dn * w * 1.05, b + e * ln * .78 + dn * w * .40, b + e * ln * .4 + dn * w * .12, b + dn * w * .18], IV_)
        if d <= 5: sh.poly([b + perp * w * .66, b + e * ln * .42 + perp * w * .60, b + e * ln * .70 + perp * w * .22, b + e * ln * .3 + perp * w * .25], np.array(IV_) * 1.14, w=0); sh.disc(b + e * ln * .16 + perp * w * .32, .7 * z, (.08, .08, .05))
    if not seen and d < 8: beak()
    r = 6.6 * z; dk = (.018, .021, .013); sk = lambda: [sh.stroke([c - e * (1.6 if side else .2) * z, c + e * (2.6 if side else .6) * z], q, 2 * r * k) for q, k in ((dk, .98), ((.50, .49, .37), .86), )] + [sh.stroke([c - e * (1.6 if side else .2) * z + up * 1.4 * z, c + e * (2.6 if side else .6) * z + up * 1.2 * z], (.70, .69, .55), 2 * r * .60), sh.stroke([c - e * (1.4 if side else .1) * z + up * 2.9 * z, c + e * (2.8 if side else .4) * z + up * 2.4 * z], (.90, .89, .76), 2 * r * .26)]      # bare bone
    bk = -e if side or d in (7, 8) else up                                                      # the crest and the cheeks' feathers
    for i, a in enumerate((-.9, -.45, 0, .45, .9)):
        q = bk * math.cos(a) + np.array([-bk[1], bk[0]]) * math.sin(a); feather(sh, c + q * r * .55, c + q * r * (1.75 - .15 * abs(i - 2)), 4.2 * z, 1.25, .9)
    sk()
    if 2 <= d <= 5:                                                                             # the temple's opening, the cheek's arch, a suture
        sh.stroke([c - e * 4.0 * z - up * .2 * z, c - e * 2.6 * z + up * .8 * z], (.04, .045, .028), 2.5 * z); sh.stroke([c - e * 4.4 * z - up * 3.4 * z, c + e * 4.2 * z - up * 2.7 * z], (.80, .79, .65), 1.6 * z); sh.stroke([c - e * 3.4 * z - up * 1.7 * z, c + e * .2 * z - up * 1.9 * z], (.07, .075, .05), 1.2 * z); sh.stroke([c - e * .6 * z + up * 5.0 * z, c + e * .2 * z + up * 2.9 * z], (.42, .42, .31), .8 * z)
    if seen: beak()
    if d <= 5:
        for s in ((-1, 1) if d <= 2 else (1 if lat[1] > 0 else -1,)):
            p = c + e * (2.4 if d > 1 else 1.2) * z + lat * s * (4.0 if d <= 2 else 2.2) * z + (0, -1.0 * z); sh.stroke([p - e * 1.4 * z, p + e * 1.0 * z], (.025, .03, .018), 4.4 * z); sh.stroke([p + e * 3.0 * z - up * 1.6 * z, p - e * 2.6 * z - up * 2.4 * z], (.30, .30, .22), 1.0 * z); sh.disc(p + up * -.2, 1.35 * z, (.40, .80, .08) if not _turn.get('dead') else (.06, .07, .05)); sh.disc(p + up * -.2, .7 * z, (.72, 1, .25) if not _turn.get('dead') else (.03, .03, .02))


_turn = {'on': False}
def act_turns(k): return _turn['on']


def ruff(sh, d, hd, wt, ph):
    """feathers round the neck, their points back"""
    a = np.array(wt, float) - hd; n = np.linalg.norm(a) + 1e-6; bk = a / n; R, U, F = P3.facing_axes(d); lat = np.array(P3.proj(R)[:2]) / 8; up = np.array(P3.proj(U)[:2]) / 8; rows = 5; r0 = 6.4 * Z
    if n < 9 * Z: bk = -np.array(P3.proj(F)[:2]) / 8 + up * .4; bk /= np.linalg.norm(bk) + 1e-6; n = 11 * Z
    for j in range(rows - 1, -1, -1):
        u = j / (rows - 1); c = np.array(hd, float) + bk * (2 + n * .78 * u); m = 9; A = np.linspace(0, 2 * math.pi, m, endpoint=False) + j * .35; A = sorted(A, key=lambda t: (math.sin(t)))
        for t in A:
            q = lat * math.cos(t) * 1.0 + up * math.sin(t) * .85; b = c + q * r0 * (.62 + .22 * u); v = q * .75 + bk * .95 + (0, .06 * math.sin(ph + t)); v /= np.linalg.norm(v) + 1e-6; feather(sh, b, b + v * (8.6 - 1.2 * u) * Z, 4.4 * Z, .95 + .25 * math.sin(t) + .12 * (j % 2), .95)


def talons(C, wt, rp, d, hd, act):
    """the fore feet: an eagle's, pale and scaled"""
    if d >= 7: return C
    yy, xx = np.mgrid[0:CH, 0:CW]; v = np.array(rp) - wt; o = np.array(wt) + (0, 9 * Z); L2 = v @ v + 1e-6; t = ((xx - o[0]) * v[0] + (yy - o[1]) * v[1]) / L2; tc = np.clip(t, 0, .25)
    q = np.hypot(xx - o[0] - v[0] * tc, yy - o[1] - v[1] * tc); n = np.array(hd) - wt; tn = np.clip(((xx - wt[0]) * n[0] + (yy - wt[1]) * n[1]) / (n @ n + 1e-6), 0, 1); neck = np.hypot(xx - wt[0] - n[0] * tn, yy - wt[1] - n[1] * tn)
    r = {0: 27, 1: 24, 2: 19, 3: 16.5, 4: 15, 5: 13.5, 6: 12.5}[d] * Z; front = (xx < wt[0] + (.46 if act == 'a1' else .24) * v[0]) if 2 <= d <= 6 else yy > hd[1]
    if act == 'a1' and d <= 5: front = (np.hypot(xx - wt[0], yy - wt[1] - 16 * Z) < np.hypot(xx - rp[0], yy - rp[1] - 16 * Z)) & (yy > wt[1] - 6 * Z)
    if act == 'a1' and 2 <= d <= 5: front = front | (yy > wt[1] + 12 * Z) & (xx < rp[0] - {2: -9, 3: 3, 4: 14, 5: 18}[d] * Z)
    if act == 'a1' and d == 1: front = (yy > hd[1]) | (np.abs(xx - wt[0]) > 17 * Z) & (yy > wt[1] + 4 * Z) & (np.abs(xx - rp[0]) > 13 * Z)
    elif d >= 5 and not (act == 'a1' and d == 5): front = front & (yy < wt[1] + .5 * v[1] + 12 * Z)
    m = np.clip((q - r) / (2.5 * Z), 0, 1) * front * (neck > 11 * Z); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]; l = C[..., :3] @ np.array([.3, .59, .11], np.float32)
    band = .86 + .14 * np.sin(yy * 1.9); C[..., :3] = C[..., :3] * (1 - m) + (np.array([.92, .84, .50]) * (np.clip(l * 3.9 + .10, 0, .86) * band)[..., None]) * m; return C


def frame(act, d, k):
    N = count(act, d); u = k / max(1, N); C, Sh, hd, mz, wt, rp, rear = D.get(act, d, k); at = math.sin(math.pi * u); s2 = 2 * math.pi * u; q = 0.
    if act == 'die': q = min(1, 1.1 * u); q = q * q * (3 - 2 * q)
    if act == 'dead': q = 1.
    yy, xx = np.mgrid[0:CH, 0:CW]; _turn['dead'] = q > .9; _turn['on'] = act in ('a1', 'a3', 'hit', 'die', 'dead', 'a2'); C = talons(C, wt, rp, d, hd, act)
    # the panther's head off (kept as a dark shape where the chest is behind it)
    v = mz - hd; n = np.linalg.norm(v) + 1e-6; e = v / n; t = (xx - hd[0]) * e[0] + (yy - hd[1]) * e[1]; w = np.abs(-(xx - hd[0]) * e[1] + (yy - hd[1]) * e[0]); h = (t > -3 * Z) & (t < n + 9 * Z) & (w < 11 * Z) & (np.hypot(xx - hd[0], yy - hd[1]) < 21 * Z)
    if d <= 1 or act in ('a1', 'a2', 'a3', 'hit', 'die', 'dead') or act == 'walk' and 4 <= k <= 11: C[..., :3][h & (np.hypot(xx - hd[0], yy - hd[1]) < 13 * Z)] *= .5      # (a fore leg may pass there)
    else: C[..., 3][h] = 0
    o, fl = {'walk': (1., .10 + .38 * math.sin(s2)), 'stand': (.82, .06 + .06 * math.sin(s2)), 'idle': (.82, .06 + .06 * math.sin(s2)), 'hit': (.95, .1 + .3 * at), 'a1': (.9 + .1 * at, .1 + .3 * at), 'a2': (1., .15 + .55 * at), 'a3': (.9 + .1 * at, .1 + .25 * at), 'die': (.82 - .5 * q, .06 - .75 * q), 'dead': (.32, -.69)}[act]
    near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; B, Fr = Sheet(), Sheet(); b = np.array(wt) + (rp - wt) * .10 + (0, 1.0)
    for s in sorted((-1, 1), key=lambda s: s == near):
        front = d >= 5 or (s == near and d >= 2); f_ = fl - (.32 if s == near and 5 <= d <= 7 else 0) * (1 - q); wing(Fr if front and not rear else B, b, d, s, o, f_)
    L = P3.Layers(CW, CH); D.tail(L, rp + np.array([0, 2.]), d, s2, q, -24 if d <= 4 else 30); D.horns(L, d, hd + np.array([0, -5.5 * Z]) - (np.array(P3.proj(P3.facing_axes(d)[2])[:2]) / 8) * 1.5 * Z, 60)
    F1 = P3.Layers(CW, CH); F1.items = [i for i in L.items if 0 <= i[0] < 60]; F2 = P3.Layers(CW, CH); F2.items = [i for i in L.items if i[0] >= 60]; H = Sheet(); gape = max(0, at) if act in ('a1', 'a2', 'a3') else 0.
    nk = Sheet(); ruff(nk, d, hd, wt, s2); head(H, d, hd, mz, k, gape)
    img = over(over(L.render('back'), B.get()), C)
    if F1.items: img = over(img, F1.render('front'))
    if d >= 6: img = over(over(img, H.get()), nk.get()); img = over(over(img, F2.render('front')), Fr.get())
    else: img = over(over(img, nk.get()), Fr.get()); img = over(over(img, F2.render('front')), H.get())
    return img, Sh & (img[..., 3] < .5)


def preview(rows, out, z=2, box=(105, 105, 115, 60)):
    from PIL import Image
    im = np.vstack([np.hstack([comp(*frame(a, d, k))[FY - box[2]:FY + box[3], FX - box[0]:FX + box[1]] for k in ks]) for a, d, ks in rows]); Image.fromarray(np.repeat(np.repeat(im, z, 0), z, 1)).save(out)


if __name__ == '__main__':
    if len(sys.argv) > 1:
        import multiprocessing as mp
        jobs = [(a, d, k) for a in ('walk', 'idle', 'stand', 'hit', 'die', 'dead', 'a1', 'a2', 'a3') for d in range(9) for k in range(count(a, d))]
        with mp.get_context('fork').Pool(2) as pool: F_ = dict(zip(jobs, pool.starmap(frame, jobs, chunksize=12)))
        D.frame = lambda *a: F_[a]; D.build(sys.argv[1], 'nydg')
    else:
        preview([('walk', d, range(4, 12)) for d in (2, 4, 6)] + [('a2', d, range(4, 12)) for d in (2, 3, 4, 5, 6)] + [('a1', d, range(2, 10)) for d in (0, 2, 4)] + [('die', 3, range(5, 20, 2))], '/home/claude/icons/g2.png', 1)
