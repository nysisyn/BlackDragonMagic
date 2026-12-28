"""The dracockatrix's animation NYDC (2026-12-27): the thunder lizard (cocka.py)
in the black dragon's colours (black scales, ivory belly and claws, olive
frill), given bat wings (the manti-drake's, works/semptriolix/parts.py). The
wings' place is found once per pose, in space: forward and height from the
profile, sideways from the front and back views; so is the way it faces when it
turns to strike.
Usage: build_cocka.py <out folder> [scale]"""
import math, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'semptriolix')]
from cocka import cell, CELL, AX, AY
import marks
from dragon import write as write_bam, step
import parts as PT
from parts import P3, over
SCALE = float(sys.argv[2]) if len(sys.argv) > 2 else .52; WS = 2.15
_b = PT.bone; PT.bone = lambda L, z, a, b, w0, w1, col, hi, n=6: _b(L, z, a, b, w0 * 1.15, w1 * 1.15, col, hi, n)
XC = 148; K = marks.follow(); POSE = {}
LOW = {12: ((21, 175), (-19, 195)), 13: ((32, 192), (-28, 195))}


def pose(c):
    """(shoulder, rump) as (forward, sideways to the viewer's right from the front, height), and the turn towards its right"""
    if c in POSE: return POSE[c]
    if c in LOW: P = [(f, 0, y) for f, y in LOW[c]]
    else:
        P = []
        for i in (0, 1):
            x, y = K[2, c][i]; a = []
            for r, s in ((0, 1), (4, -1)):
                m = cell(r, c)[1][int(y) - 6:int(y) + 7]; xs = np.nonzero(m)[1]; a.append(s * (np.median(xs) - XC - (3 if r == 4 else 0)))
            P.append((XC - x - 1, float(np.mean(a)), y))
    d = np.subtract(P[0], P[1]); yaw = math.degrees(math.atan2(-d[1], max(8, d[0]))) if c in range(19, 25) or c == 8 else 0
    POSE[c] = (P, float(np.clip(yaw, -20, 90))); return POSE[c]


def at(r, p):
    f, a, y = p; q = math.sqrt(.5)
    return {0: (XC + a, y), 1: (XC - 1 - (f * q + a * q), y), 2: (XC - 1 - f, y), 3: (XC - 1 - (f * q - a * q), y), 4: (XC + 6 - a, y)}[r]


def recolour(c, m):
    c = c * m[..., None]; hsv = cv2.cvtColor(c, cv2.COLOR_RGB2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; l = c @ np.array([.3, .59, .11], np.float32)
    cy = step(h, 145, 165) * (1 - step(h, 200, 215)) * step(s, .12, .3); l = l * (1 - .75 * cy)                              # the sheet's cyan at the edges
    fr = ((h < 46) | (h > 335)) & (s > .45) & (v > .18) & m; fr = cv2.morphologyEx(fr.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)); n, lab, st, _ = cv2.connectedComponentsWithStats(fr)
    fr = np.where((st[lab, 4] > 40) & (lab > 0), 1., 0.).astype(np.float32); fr = cv2.GaussianBlur(fr, (0, 0), .8)[..., None]
    pale = (step(l, .50, .74) * (1 - step(s, .26, .42)) * (1 - cy))[..., None]
    black = np.array([.026, .030, .022]) + (l ** 1.35)[..., None] * np.array([.44, .50, .36]); iv = np.array([.92, .89, .72]) * np.clip(l * .78, 0, .88)[..., None]
    frill = np.array([.80, 1., .20]) * (.03 + v ** 1.4 * .52)[..., None]
    o = black * (1 - pale * .75) + iv * pale * .75; return np.clip(o * (1 - fr) + frill * fr, 0, 1)


def frame(r, c, u=0., act='sd'):
    """picture of row r, column c; u: the phase of the action"""
    x, m = cell(r, c); rgb = recolour(x, m); C = np.dstack([rgb * m[..., None], m]).astype(np.float32)
    if act == 'sd':                                                                             # it breathes
        k = 1 + .018 * math.sin(2 * math.pi * u); C = cv2.warpAffine(C, np.float32([[1, 0, 0], [0, k, AY * (1 - k)]]), (CELL, CELL))
    P, yaw = pose(c); sh, ru = [np.array(at(r, p), float) for p in P]; s2 = math.sin(2 * math.pi * u); bell = math.sin(math.pi * u)
    if act == 'sd': sh[1] += AY * 0 - (AY - sh[1]) * .018 * s2; ru[1] -= (AY - ru[1]) * .018 * s2
    o, fl = {'sd': (.70 + .02 * s2, .16 + .05 * s2), 'sc': (.80 + .1 * bell, .22 + .16 * bell), 'wk': (.80, .22 + .20 * s2), 'a1': (.80 + .15 * bell, .25 + .25 * bell), 'a2': (.85 + .13 * bell, .30 + .42 * bell),
             'gh': (.9, .42), 'de': (.95 - .55 * u, .45 - .62 * u)}[act]
    d = (2 * r + (yaw if r in (0, 4) else -yaw) / 22.5) % 16; d = int(round(d)) % 16; flip = d > 8
    if flip: d = 16 - d; C = C[:, ::-1].copy(); sh[0], ru[0] = CELL - 1 - sh[0], CELL - 1 - ru[0]
    near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; fls = {near: fl, -near: fl}
    if d in (5, 6, 7) and act != 'de': fls[near] = fl - .45
    if d in (0, 8): fls = {1: fl - .08, -1: fl - .08}
    L = P3.Layers(CELL, CELL); seg = PT.wings(L, d, sh, ru, o, fls, WS)
    if d <= 1: L.items = [(z - 60, k_, v_) for z, k_, v_ in L.items]; seg = []
    sm = np.zeros((CELL, CELL), np.uint8)
    for p, q in seg: cv2.line(sm, tuple(int(round(v)) for v in p), tuple(int(round(v)) for v in q), 255, 7)
    C[..., :3] *= 1 - .3 * cv2.GaussianBlur(sm, (0, 0), 3).astype(np.float32)[..., None] / 255
    al = C[..., 3:]; C = np.concatenate([C[..., :3] / np.maximum(al, 1e-3), al], -1).astype(np.float32)
    I = over(over(L.render('back'), C), L.render('front')).astype(np.float32)
    if flip: I = I[:, ::-1]
    # the shadow, on the ground; then reduced
    a = I[..., 3] > .5; sq = .26; S0 = cv2.warpAffine(a.astype(np.float32), np.float32([[1, 0, 0], [0, sq, AY - 3 - sq * (AY - 14)]]), (CELL, CELL)); n = int(CELL * SCALE) + 2; X, Y = int(AX * SCALE), int(AY * SCALE)
    M = np.float32([[SCALE, 0, X - AX * SCALE], [0, SCALE, Y - AY * SCALE]]); red = lambda im: cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), .36 / SCALE), M, (n, n))
    A = red(I[..., 3]); col = red(np.ascontiguousarray(I[..., :3] * I[..., 3:])) / np.maximum(A, 1e-3)[..., None]; s = red(S0)
    g = cv2.GaussianBlur(col * A[..., None], (0, 0), 1.1) / np.maximum(cv2.GaussianBlur(A, (0, 0), 1.1), 1e-3)[..., None]; col = np.clip(col + .7 * (col - g), 0, 1)
    q = np.where(A > .45, 2, np.where(s > .5, 1, 0)).astype(np.uint8); return q, np.ascontiguousarray((col * 255).round().astype(np.uint8)), X, Y


dbl = lambda s, n=2: [k for k in s for _ in range(n)]
SEQ = {'sd': ('sd', [0] * 12, 2), 'sc': ('sc', [14, 15, 16, 17, 18, 17, 16, 15], 2), 'wk': ('wk', list(range(26, 34)), 1), 'a1': ('a1', [19, 20, 21, 22, 23, 24, 0], 2), 'a2': ('a2', [2, 3, 4, 5, 6, 7, 0], 2),
       'a3': ('a1', [19, 20, 21, 22, 23, 24, 0], 2), 'a4': ('a2', [2, 3, 4, 5, 6, 7, 0], 2), 'ca': ('sc', [14, 15, 16, 17, 18, 17, 16, 15, 14], 2), 'sp': ('sc', [14, 15, 16, 17, 18, 17, 16, 15, 14], 2),
       'gh': ('gh', [8, 8, 0], 2), 'de': ('de', [8, 9, 10, 11, 12, 13], 2), 'tw': ('de', [13], 2), 'sl': ('de', [13], 1), 'gu': ('de', [13, 12, 11, 10, 9, 8], 2)}


def build(out, pre, acts=None):
    os.makedirs(out, exist_ok=True); cache = {}
    def get(r, act, i, n, c):
        u = {'tw': 1, 'sl': 1}.get(act, i / max(1, n - (1 if act in ('de', 'gu') else 0))); u = 1 - u if act == 'gu' else u; k = (r, SEQ[act][0], c, round(u, 3))
        if k not in cache:
            q, o, X, Y = frame(r, c, u, SEQ[act][0]); ys, xs = np.nonzero(q); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; cache[k] = (q[y0:y1, x0:x1], np.ascontiguousarray(o[y0:y1, x0:x1]), X - x0, Y - y0)
        return k
    for act in acts or SEQ:
        cs, rep = SEQ[act][1:]; cyc = [dbl([get(r, act, i, len(cs), c) for i, c in enumerate(cs)], rep) for r in range(5)]
        for east, C in (('', cyc), ('e', [[]] * 5 + [cyc[3], cyc[2], cyc[1]])):
            uq = list(dict.fromkeys(k for c in C for k in c)); fr = [cache[k] for k in uq]
            if east: fr = [(q[:, ::-1], np.ascontiguousarray(o[:, ::-1]), q.shape[1] - 1 - x, y) for q, o, x, y in fr]
            lut = [uq.index(k) for c in C for k in c]; cy = []; s = 0
            for c in C: cy.append((len(c), s if c else 0)); s += len(c)
            write_bam(f'{out}/{pre}{act}{east}.bam', fr, cy, lut)


if __name__ == '__main__': build(sys.argv[1], 'nydc'); print('ok', {c: round(v[1]) for c, v in POSE.items() if v[1]})
