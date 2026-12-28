"""Nysi V5: the model. Feet, body frames (right, up, forward), world (x east,
y north, z up). figure(P, d) turns a pose (motion.py) into round cones and
triangles for render.c. Wings, horns and tail keep the V4's approved shapes."""
import math, os, ctypes, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'nysi_v4'))
import parts_v4 as P3
LIB = ctypes.CDLL(os.path.join(HERE, 'render.so'))
SKIN, HAIR, LEATHER, CLOTH, BOOT, SCALE, HORN, BONE, EYE, CLAW, TRIM, TAIL, SPIKE, SEAM = range(14); SKSC = 14
A = lambda *v: np.array(v, float)
n1 = lambda v: v / (np.linalg.norm(v) + 1e-9)
smooth = P3._smooth


def rot(pitch=0., yaw=0., roll=0.):
    """columns r, u, f; pitch > 0 bends forward, yaw > 0 turns to the right, roll > 0 leans to the right"""
    c, s = math.cos(pitch), math.sin(pitch); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    c, s = math.cos(yaw), math.sin(yaw); Y = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    c, s = math.cos(roll), math.sin(roll); Z = np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    return Y @ X @ Z


class Fig:
    def __init__(self): self.p, self.t, self.g = [], [], 0

    def group(self): self.g += 1

    def cone(self, a, b, ra, rb, m, k=0., n=(0, 0, 1), s=1., h0=0., L=0., bias=0.):
        a, b = np.asarray(a, float), np.asarray(b, float); n = np.asarray(n, float)
        self.p.append([self.g, m, *a, *b, ra, rb, *n, s, k, h0, L or np.linalg.norm(b - a), bias])

    def chain(self, pts, rs, m, k=0., n=(0, 0, 1), s=1., bias=0.):
        ln = [0.]
        for a, b in zip(pts[:-1], pts[1:]): ln.append(ln[-1] + np.linalg.norm(np.asarray(b) - a))
        for i in range(len(pts) - 1): self.cone(pts[i], pts[i + 1], rs[i], rs[i + 1], m, k, n, s, ln[i], ln[-1], bias)


class Fr:
    """a frame: origin and axes (columns r, u, f)"""
    def __init__(self, o, M): self.o, self.M = np.asarray(o, float), M

    def __call__(self, r, u, f): return self.o + self.M @ A(r, u, f)

    def v(self, r, u, f): return self.M @ A(r, u, f)

    def sub(self, r, u, f, R=None): return Fr(self(r, u, f), self.M if R is None else self.M @ R)


def ik(a, t, l1, l2, pole):
    d = t - a; D = np.linalg.norm(d); D = min(max(D, abs(l1 - l2) + .03), (l1 + l2) * .995); d = n1(d); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0., l1 * l1 - x * x)); q = pole - d * (pole @ d); q = n1(q); return a + d * x + q * h, a + d * D


DETAIL = False                                                           # the portrait's: what a sprite only blurs
TAILW = float(os.environ.get('NYSI_TAIL', .72))                             # the tail's thickness (1: the first V5's)
HEADS = float(os.environ.get('NYSI_HEAD', .94)); UL, FL, TL, SL_ = 1.02, .95, 1.36, 1.36
_rg = np.random.default_rng(5)
TUFT = [(a, e, _rg.uniform(.26, .42), _rg.uniform(-.25, .25)) for a, e in
        [(-2.6, .2), (-2.1, .1), (-1.6, .2), (1.6, .2), (2.1, .1), (2.6, .2), (3.14, .15), (-2.8, .8), (2.8, .8), (-2.0, .8), (2.0, .8), (3.14, 1.1), (-1.2, .9), (1.2, .9), (-2.4, -.35), (2.4, -.35), (3.14, -.4), (-1.75, -.3), (1.75, -.3)]]


def head(F, H, mouth=0., wind=0.):
    hs = HEADS; q = lambda r, u, f: H(r * hs, u * hs, f * hs); N = H.v(0, 0, 1)
    F.group()                                                            # the skull, the face
    F.cone(q(0, .10, -.05), q(0, .04, .06), .270 * hs, .245 * hs, SKIN, .05)
    F.cone(q(0, -.10, .10), q(0, -.27 - .07 * mouth, .165 - .02 * mouth), .185 * hs, .075 * hs, SKIN, .06)
    for s in (-1, 1): F.cone(q(.13 * s, -.06, .16), q(.07 * s, -.12, .20), .085 * hs, .07 * hs, SKIN, .04)     # cheekbones
    F.cone(q(0, .03, .295), q(0, -.075, .325), .026 * hs, .036 * hs, SKIN, .03); F.cone(q(-.05, -.185, .245), q(.05, -.185, .245), .034 * hs, .034 * hs, SKIN, .03)                               # the nose
    F.group()
    for s in (-1, 1):
        F.cone(q(.030 * s, .045, .312), q(.165 * s, .085, .248), .022 * hs, .022 * hs, HAIR)                   # brows
        F.cone(q(.085 * s, -.008, .272), q(.138 * s, .006, .246), .040 * hs, .032 * hs, EYE)
    for s in (-1, 1) if DETAIL else (): F.cone(q(.112 * s, .018, .302), q(.112 * s, -.030, .302), .011 * hs, .011 * hs, HAIR)     # a dragon's pupils
    if mouth > .05: F.cone(q(-.05, -.19, .24), q(.05, -.19, .24), .045 * hs * mouth, .045 * hs * mouth, EYE)
    else: F.cone(q(-.05, -.183, .272), q(.05, -.183, .272), .012 * hs, .012 * hs, SKIN)
    F.group()
    for s in (-1, 1): F.cone(q(.25 * s, -.03, -.02), q(.50 * s, .16, -.16), .062 * hs, .014 * hs, SKIN, 0, H.v(0, .5, .85), .55)   # the ears
    F.group()                                                            # the scales of the brow and of the temples
    for s in (-1, 1):
        for r, u, f, w in ((.20, .02, .20, .04), (.235, -.06, .15, .038), (.23, -.15, .10, .034), (.13, .155, .235, .036)): F.cone(q(r * s, u, f), q(r * s * 1.02, u + .02, f), w * hs, w * .8 * hs, SCALE, .01)
    F.group()                                                            # the hair: a cap, tufts in disorder
    F.cone(q(0, .155, -.10), q(0, .03, -.13), .275 * hs, .265 * hs, HAIR, .05)
    F.cone(q(0, .265, .06), q(0, .24, -.08), .165 * hs, .20 * hs, HAIR, .05)
    for a, e, ln, sw in TUFT:
        o = A(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)); b = o * .235 + A(0, .10, -.07); t = b + n1(o + A(sw, -.62 - .2 * (e < 0), -.30 - wind)) * ln * .90
        m = (b + t) / 2 + A(0, .05, 0); F.chain([q(*b), q(*m), q(*t)], [.105 * hs, .075 * hs, .012 * hs], HAIR, .04)
    for a, ln in ((-.70, .17), (-.25, .10), (.35, .12), (.85, .18)):    # the fringe
        b = A(math.sin(a) * .17, .285, .16); t = b + A(math.sin(a) * .16 + .03, -.17, .11) * (ln / .22); F.chain([q(*b), q(*((b + t) / 2 + A(0, .04, .04))), q(*t)], [.075 * hs, .05 * hs, .010 * hs], HAIR, .04)
    F.group()                                                            # the crown of bone: a branching band, its point on the brow
    cr = [q(.292 * math.sin(a), .165 + .035 * math.cos(a), -.03 + .315 * math.cos(a)) for a in np.linspace(-1.7, 1.7, 11)]; F.chain(cr, [.024 * hs] * 11, TRIM, .01)
    for a, h, w in ((0, .17, .034), (-.55, .10, .026), (.55, .10, .026), (-1.1, .08, .022), (1.1, .08, .022)):
        b = A(.292 * math.sin(a), .165 + .035 * math.cos(a), -.03 + .315 * math.cos(a)); F.cone(q(*b), q(*(b * A(1.18, 1, 1.05) + A(0, h, 0))), w * hs, .010 * hs, TRIM)
    F.cone(q(0, .19, .30), q(0, .10, .325), .032 * hs, .012 * hs, TRIM)
    for s in (-1, 1):                                                    # the ram's horns, the V4's
        F.group(); hp = P3.horn_local(s); F.chain([q(p[0] * .93, p[1] + .115, p[2] - .02) for p, w in hp], [w * .52 * hs for p, w in hp], HORN, .015)


def claw_hand(F, w, D, up, side, curl, k=1.):
    """w: the wrist; D: along the hand; up: its back; four clawed fingers"""
    X = n1(np.cross(D, up)) * side; F.group(); p = w + D * .25 * k; F.cone(w, p, .088, .112, SCALE, .03, up, .62)
    fg = []
    for j, (o, l) in enumerate(((-.085, .25), (-.03, .29), (.03, .28), (.085, .23), (.13, .17))):
        th = j == 4; b = (p if not th else w + D * .07) + X * o * (1 if not th else 1.0); dv = n1(D * math.cos(curl * .5) - up * math.sin(curl * .5) + X * o * (2.6 if not th else 6)); m = b + dv * l * .5
        d2 = n1(dv * math.cos(curl) - up * math.sin(curl)); e = m + d2 * l * .45; F.cone(b, m, .040, .034, SCALE, .02); F.cone(m, e, .034, .026, SCALE, .02); fg.append((e, e + n1(d2 - up * .45) * .16))
    F.group()
    for a, b in fg: F.cone(a, b, .032, .006, CLAW)
    return [b for a, b in fg]


def arm(F, C, s, tgt, pole, D, up, curl, flex=0.):
    sh = C(.65 * s, .33, -.03); el, wr = ik(sh, tgt, UL, FL, pole); U1, U2 = n1(el - sh), n1(wr - el)
    F.group()
    F.cone(C(.18 * s, .46, -.06), sh + C.v(0, .03, 0), .17, .19, LEATHER, .10); F.cone(sh, sh + U1 * .25, .225, .205, SKSC, .08, h0=0., L=UL)
    F.cone(sh + U1 * .2, el - U1 * .05, .180, .128, SKSC, .06, h0=.2, L=UL); bi = n1(np.cross(np.cross(U1, U2), U1) if np.linalg.norm(np.cross(U1, U2)) > .05 else C.v(0, 0, 1)); F.cone(sh + U1 * .38 + bi * .05, sh + U1 * .68 + bi * .05, .130, .105, SKSC, .06, h0=.38, L=UL)
    F.cone(el - U1 * .02, el + U2 * .3, .128, .150, SCALE, .06); F.cone(el + U2 * .3, wr, .150, .088, SCALE, .05)
    F.group()                                                            # the scales come up on the shoulder; thorns on the forearm
    out = C.v(s, .25, -.1)
    F.cone(sh + out * .05 + C.v(0, .10, -.02), sh + U1 * .24 + out * .05, .175, .165, SCALE, .05)
    back = n1(-bi + out * .4)
    for t, l in ((.10, .20), (.38, .17), (.64, .13)): b = el + (wr - el) * t; F.cone(b + back * .08, b + back * (.12 + l) - U2 * .10, .045, .008, CLAW)
    for t, l in ((-.02, .20), (.18, .15)): b = sh + U1 * t + out * .17 + C.v(0, .06, 0); F.cone(b, b + n1(out + C.v(0, .9, -.35)) * l, .050, .008, CLAW)
    F.group(); F.cone(wr - U2 * .10, wr - U2 * .04, .097, .094, TRIM)
    return claw_hand(F, wr, D if D is not None else U2, up, s, curl)


def leg(F, B, s, ank, pole, toe, upf):
    hp = B(.235 * s, -.06, 0); kn, an = ik(hp, ank, TL, SL_, pole); U1, U2 = n1(kn - hp), n1(an - kn)
    F.group(); F.cone(hp, hp + U1 * .5, .235, .225, CLOTH, .08); F.cone(hp + U1 * .5, kn, .225, .150, CLOTH, .06); F.cone(kn, kn + U2 * .35, .150, .158, CLOTH, .05); F.cone(kn + U2 * .35, an, .158, .105, CLOTH, .05)
    bk = n1(-(pole - U2 * (pole @ U2))); F.cone(kn + U2 * .28 + bk * .05, kn + U2 * .62 + bk * .035, .125, .100, CLOTH, .06)
    side = n1(np.cross(U1, pole)) * 1.; sd = B.v(s, 0, 0); sd = n1(sd - U1 * (sd @ U1))
    F.group(); F.chain([hp + sd * .215 + U1 * .12, hp + U1 * .7 + sd * .20, kn + sd * .150, kn + U2 * .45 + sd * .145], [.024, .026, .024, .022], SEAM, .02)     # the green seam
    F.group(); F.cone(kn + U2 * .62, an, .165, .125, BOOT, .04); fd = n1(toe); hl = an - upf * .02; F.cone(hl - fd * .10 - upf * .07, hl + fd * .20 - upf * .09, .110, .120, BOOT, .05, upf, .85); F.cone(hl + fd * .20 - upf * .09, hl + fd * .47 - upf * .11, .120, .075, BOOT, .05, upf, .8)
    F.group(); F.cone(kn + U2 * .585, kn + U2 * .625, .166, .170, TRIM)
    for o in (-1, 0, 1): b = hl + fd * .50 - upf * .12 + np.cross(upf, fd) * .065 * o; F.cone(b, b + fd * .13 - upf * .03, .032, .006, CLAW)
    F.group(); F.cone(kn + pole * .085 - U1 * .07, kn + pole * .085 + U2 * .07, .098, .085, SCALE, .03)                                # a scaled knee


def torso(F, B, C):
    n = C.v(0, 0, 1); nb = B.v(0, 0, 1); F.group()
    F.cone(C(0, -.42, -.01), C(0, .10, 0), .400, .525, LEATHER, .10, n, .62); F.cone(C(-.27, .30, -.03), C(.27, .30, -.03), .235, .235, LEATHER, .12, n, .85)
    F.cone(B(0, .18, .01), C(0, -.35, 0), .355, .395, LEATHER, .12, nb, .66)
    for s in (-1, 1): F.cone(C(.12 * s, .14, .20), C(.32 * s, .18, .15), .165, .15, LEATHER, .07)
    F.cone(B(-.15, -.02, 0), B(.15, -.02, 0), .285, .285, CLOTH, .08, nb, .85); F.cone(B(0, -.10, .02), B(0, -.26, .02), .20, .15, CLOTH, .08)
    for s in (-1, 1): F.cone(B(.13 * s, -.08, -.14), B(.15 * s, -.18, -.14), .19, .17, CLOTH, .07)
    F.group(); el = lambda a, u, w, dp: B(w * math.sin(a), u, dp * math.cos(a))                         # the belt, its buckle
    F.chain([el(a, .185, .375, .262) for a in np.linspace(0, 2 * math.pi, 15)], [.042] * 15, TRIM, .01)
    F.cone(B(0, .185, .27), B(0, .185, .29), .085, .075, HORN); F.cone(B(0, .185, .335), B(0, .185, .345), .038, .036, EYE)
    F.group()                                                            # the ornament of bone: a sternum and its ribs
    def on(r, u):
        w = .535 + .10 * min(0, u); q = max(0., 1 - (r / w) ** 2); return C(r, u, .335 * math.sqrt(q) + .045 + .045 * math.exp(-((abs(r) - .2) / .15) ** 2 - ((u - .15) / .16) ** 2))
    F.chain([on(0, u) for u in (.42, .20, -.05, -.30, -.52)], [.050, .046, .040, .034, .012], TRIM, .02)
    for i, (u, w) in enumerate(((.30, .44), (.10, .46), (-.10, .40), (-.29, .30))):
        for s in (-1, 1): F.chain([on(s * w * t, u + .10 * math.sin(math.pi * .8 * t) - .02 * t) for t in (0, .33, .66, 1)], [.036, .036, .030, .010], TRIM, .02)
    for s in (-1, 1): F.chain([C(.10 * s, .47, .14), C(.30 * s, .50, .02), C(.40 * s, .44, -.16)], [.045, .05, .03], TRIM, .02)       # collar
    F.group()
    for i in range(5): u = .36 - .20 * i; b = (C if i < 4 else B)(0, u if i < 4 else .32, -.31 + .02 * i); F.cone(b, b + C.v(0, .10, -.17), .05, .008, SPIKE)      # thorns down the back


def bez(a, m, b, t): return a * (1 - t) ** 2 + m * 2 * t * (1 - t) + b * t * t


def wing(F, C, side, axes, o, flap, sweep, seed=0, floor=None, em=0.):
    """V4's wing (parts_v4.wing_local), its membranes real cloth: curved, veined, ragged"""
    bones, panels, claws, joints = P3.wing_local(side, o, flap, sweep); root = A(.30 * side, .05, -.38); W0 = C(.24 * side, .20, -.25)
    M = np.stack(axes, 1)
    def T(v):
        w = W0 + M @ (np.asarray(v) - root)
        if floor is not None and w[2] < floor: w = w.copy(); w[2] = floor + .02 * (w[2] - floor)
        return w
    r, e = T(bones[0][0]), T(bones[0][1]); w = T(bones[1][1]); tips = [T(b[1]) for b in bones[2:]]; hip = T(panels[3][4]) if panels[3][0] == 'scallop' else T(panels[4][4])
    nrm_ = n1(np.cross(tips[0] - w, tips[-1] - w)); nrm_ = nrm_ if nrm_ @ (M @ A(0, 0, 1)) > 0 else -nrm_       # forward of the wing
    F.group(); F.chain([r, e], [.150, .098], BONE, .04); F.chain([e, w], [.105, .068], BONE, .04); F.cone(r + (e - r) * .2, r + (e - r) * .62, .165, .12, BONE, .05)
    F.cone(e, e, .125, .125, BONE, .04); F.cone(w, w, .105, .105, BONE, .04)
    fing = []
    for i, t in enumerate(tips):                                         # the fingers, arched a little
        L = np.linalg.norm(t - w); m = (w + t) / 2 + nrm_ * .10 * L * (.4 + .6 * o) + n1((tips[0] - tips[-1])) * .045 * L * o; fing.append((w, m, t)); F.group()
        F.chain([bez(w, m, t, x) for x in np.linspace(0, 1, 7)], [.074, .066, .058, .051, .044, .036, .026], BONE, .02)
        for x in (.36, .68): b = bez(w, m, t, x); F.cone(b, b, .060, .060, BONE, .03)                    # knuckles
    F.group(); sp = lambda a, b, rr: F.cone(a, b, rr, .006, CLAW)
    for a, b in claws[1:3] + claws[3 + 0:]:
        a_, b_ = T(a), T(b); sp(a_, a_ + (b_ - a_) * 1.1, .056)
    hk = T(claws[0][1]); F.chain([w, w + (hk - w) * .6 + (hk - T(claws[1][1])) * .35, hk, T(claws[1][1])], [.10, .085, .068, .022], CLAW, .02)
    NS, NT = 15, 12; rs = np.random.default_rng(31 + seed); reach = np.linalg.norm(tips[1] - r) + 1e-6
    def patch(fn, pan, sm=1., s0=0.):
        g = np.array([[fn(i / NS, j / NT) for j in range(NT + 1)] for i in range(NS + 1)]); du = np.gradient(g, axis=0); dv = np.gradient(g, axis=1); nn = np.cross(du, dv); nn /= np.linalg.norm(nn, axis=2, keepdims=True) + 1e-9
        s, t = np.meshgrid(np.arange(NS + 1) / NS, np.arange(NT + 1) / NT, indexing='ij'); ee = np.linalg.norm(g - r, axis=2) / reach
        v = np.concatenate([g, nn, s0 + sm * s[..., None], (pan + t * .9998)[..., None], ee[..., None]], 2); a, b, c, d = v[:-1, :-1], v[1:, :-1], v[:-1, 1:], v[1:, 1:]
        F.t.append(np.concatenate([np.stack([a, b, c], 2).reshape(-1, 27), np.stack([c, b, d], 2).reshape(-1, 27)]))
    seq = fing + [(w, None, hip)]
    for i in range(len(seq) - 1):
        (w0, m0, t0), (w1, m1, t1) = seq[i], seq[i + 1]; dp = .25 if i < 3 else .30; ph = rs.uniform(0, 6, 3); wd = np.linalg.norm(t0 - t1)
        def fn(s, t, m0=m0, t0=t0, m1=m1, t1=t1, dp=dp, ph=ph, wd=wd, last=i == 3):
            rag = 1 - dp * (4 * t * (1 - t)) ** .8 - (.030 * math.sin(t * 17 + ph[0]) + .025 * math.sin(t * 31 + ph[1])) * (4 * t * (1 - t)); x = s * rag
            a = bez(w, m0, t0, x); b = bez(w, m1, t1, x) if m1 is not None else w + (t1 - w) * x
            return a * (1 - t) + b * t + nrm_ * (-.16 * wd * x * math.sin(math.pi * t) + .025 * math.sin(x * 9 + ph[2]) * math.sin(math.pi * t))
        patch(fn, i)
    def arm_(s, t):                                                      # between the arm and the body
        a = (r + (e - r) * (t / .5)) if t < .5 else e + (w - e) * ((t - .5) / .5); b = hip + (w - hip) * t * 0 + (r - hip) * .0; b = r + (hip - r) * 1.0 if t < .02 else hip + (w - hip) * 0; return a + (b - a) * s * (1 if t > 0 else 1) - nrm_ * .10 * math.sin(math.pi * s) * math.sin(math.pi * t)
    patch(arm_, 5, .38, .40); f0 = fing[0]
    patch(lambda s, t: (e + (w - e) * t) * (1 - s) + (e + (bez(*f0, .30) - e) * t) * s if s > 0 else e + (w - e) * t, 6, .25, .50)
    return w, tips


def tail(F, B, P, floor=0.):
    """V4's tail from the small of the back, heavier, thorned"""
    ph, sw, k = P['tail']; hip_z = B.o[2]; tp = P3.tail_local(ph, sw, -(hip_z - floor) - 2.0 + .10, k, P['swing'], P['lift']); b0 = tp[0][0]; st = 1 + .45 * min(1., max(0, P['lift']) / .55); lying = P['lean']
    pts, rs = [], []; Y = P['tframe']
    for i, (p, w) in enumerate(tp):
        q = (p - b0) * st; u = i / (len(tp) - 1); w_ = Y.v(*q) + B(0, .02, -.24)
        if lying > 0: sd = P.get('tail_out', 1); g = B(0, .02, -.24) + B.v(sd * (.10 + 2.0 * u + .45 * math.sin(6.9 * u + ph)), -.2 - 2.5 * u, 0); w_ = w_ * (1 - lying) + g * lying
        rr = .245 * TAILW * (1 - u) ** .80 + .035; w_ = A(*w_); w_[2] = max(w_[2], floor + rr * .9); pts.append(w_); rs.append(rr)
    F.group(); F.cone(B(0, .0, -.12), pts[1], .26 * TAILW, rs[1], TAIL, .12); F.chain(pts, rs, TAIL, .03); F.group()
    for i in range(1, 28):
        t = n1(pts[i + 1] - pts[i - 1]); up = A(0, 0, 1) if lying < .5 else B.v(0, 0, 1); up = n1(up - t * (up @ t)); l = .24 * (.5 + .5 * TAILW) * (1 - i / 36) * (1 if i % 2 else .55); b = pts[i] + up * rs[i] * .75
        F.cone(b, b + up * l - t * -.10 * 1, .050 * (1 - i / 45), .006, SPIKE)
    e = pts[-1]; t = n1(pts[-1] - pts[-4]); F.chain([e - t * .1, e + t * .15, e + t * .42], [.05, .075, .008], CLAW, .02)
    return pts


def figure(P, d, wings=True, tail_=True):
    """-> Fig, dict of points (world) for the effects and the shadow"""
    Rw, Uw, Fw = P3.facing_axes(d); W = np.stack([Rw, Uw, Fw], 1); F = Fig(); base = Fr((0, 0, 0), W)
    G = base.sub(0, 0, 0, rot(0, P['turn'], 0)); ln = P['lean']; G.o = G.o + Fw * 2.3 * ln * ln
    if ln > 0: a = ln * math.pi / 2; G = Fr(G.o, G.M @ rot(-a, 0, 0))                                      # falling back: the whole of him, about the heels
    B = Fr(G(P['side'], P['hip'], P['fwd']), G.M @ rot(*P['pelvis']))
    if ln > 0: o = B.o.copy(); o[2] = max(o[2], .34 + .2 * (1 - ln)); B = Fr(o, B.M)
    C = Fr(B(0, .30, 0) + (B.M @ rot(P['chest'][0] * .5, P['chest'][1] * .5, P['chest'][2] * .5)) @ A(0, .82, 0), B.M @ rot(*P['chest']))
    H = C.sub(0, .60, .0, rot(P['head'][0] * .5, P['head'][1] * .5, 0)); H = Fr(H(0, .15 + .315 * HEADS, .07), C.M @ rot(P['head'][0] - .20, *P['head'][1:])); o = H.o.copy(); o[2] = max(o[2], .36); H = Fr(o, H.M)
    F.cone(C(0, .42, -.04), H(0, -.18, -.04), .185, .150, SKIN, .06); F.group(); F.cone(C(0, .44, -.03), C(0, .66, .0), .235, .205, LEATHER, .05); F.group(); torso(F, B, C); head(F, H, P['mouth'], P['wind'])
    tips_ = {}
    fl = lambda v, r: A(v[0], v[1], max(v[2], r))
    for s, key in ((-1, 'l'), (1, 'r')):
        f = P['foot_' + key]; an = G(f[0], f[1] + .20, f[2]); pi = f[3]
        if P['planted']: an = fl(an, .19)
        fo = n1(G.v(.22 * s + f[4], -math.sin(pi), math.cos(pi))); up = n1(G.v(0, math.cos(pi), math.sin(pi))); leg(F, B, s, an, n1(G.v(.22 * s, .15 if ln == 0 else 1.2 * (ln < .9), 1.)), fo, up)
        h = P['hand_' + key]; t = C(h[0], h[1], h[2]); t = fl(t, .10); D = P['palm_' + key]; pole = C.v(*P['elbow_' + key]); tips_['claws', key] = arm(F, C, s, t, pole, None if D is None else n1(C.v(*D[0])), n1(C.v(*(D[1] if D else (s * .6, .5, .6)))), P['curl'])
    pts = dict(tips_, head=H, chest=C, pelvis=B, G=G)
    near = 1 if Rw[1] < 0 else -1
    if wings:
        for s in (-1, 1):
            if ln > 0: M = C.M; ax = (M[:, 0], M[:, 1], M[:, 2])
            else:
                k_ = .72 if s == near else .45; ax0 = P3.facing_axes(P3.wing_d(d, k_)) if d not in (0, 8) else (Rw, Uw, Fw)
                Q = np.stack(ax0, 1) @ rot(0, P['turn'] * .55, 0) @ rot(max(-.20, min(.30, P['pelvis'][0] * .7 + P['chest'][0] * .55)), max(-.3, min(.3, P['chest'][1] * .4)), 0); ax = (Q[:, 0], Q[:, 1], Q[:, 2])
            pts['wing', s] = wing(F, C, s, ax, P['o'], P['flap'], P['sweep'] * (.42 if s == near and d not in (0, 8) else 1), s, .05, P['em'])
    if tail_:
        P['tframe'] = Fr((0, 0, 0), G.M if ln == 0 else base.M); pts['tail'] = tail(F, B, P)
    return F, pts


def render(F, W, H, fx, fy, px, S=5, em=0.):
    p = np.array(F.p, np.float32); t = np.concatenate(F.t).astype(np.float32) if F.t else np.zeros((0, 27), np.float32); o = np.zeros((H, W, 4), np.float32); fp = ctypes.POINTER(ctypes.c_float)
    LIB.render(p.ctypes.data_as(fp), len(p), t.ctypes.data_as(fp), len(t), W, H, ctypes.c_float(fx), ctypes.c_float(fy), ctypes.c_float(px), S, ctypes.c_float(em), o.ctypes.data_as(fp)); return o
