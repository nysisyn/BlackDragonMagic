"""The gorgolisk NYGO (2026-12-28): half black dragon, half gorgon: the armoured
bull of gorgo_cells.py in the black dragon's colours (olive hump, ivory horns
made larger, green eyes), a crest of spines and bat wings (works/semptriolix/
parts.py), placed on marks read by eye on the profile. Icewind-style files.
Usage: gorgolisk.py <out folder> [scale]"""
import math, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'semptriolix')]
from gorgo_cells import cell, CELL, AX, AY
from dragon import write as write_bam, step
import parts as PT
from parts import P3, over
SCALE = float(os.environ.get('GS', .80)); WS = float(os.environ.get('WS', 2.75)); XC = 158
_b = PT.bone; PT.bone = lambda L, z, a, b, w0, w1, col, hi, n=6: _b(L, z, a, b, w0 * 1.1, w1 * 1.1, col, hi, n)
# behind the hump, over the tail: read on the profile's sheet (1.648 a pixel)
E_ = {0: (205, 122, 310, 137), 1: (180, 100, 293, 127), 2: (165, 128, 256, 125), 3: (145, 126, 254, 125), 4: (165, 122, 261, 148), 5: (170, 114, 274, 135), 6: (185, 110, 295, 118), 7: (205, 152, 313, 173), 8: (205, 186, 290, 190), 9: (205, 174, 309, 196), 10: (205, 174, 301, 191), 11: (205, 174, 304, 191),
      12: (200, 108, 305, 108), 13: (198, 108, 303, 107), 14: (200, 118, 306, 117), 15: (210, 116, 314, 114), 16: (200, 113, 306, 112), 17: (215, 152, 309, 157), 18: (215, 155, 310, 161), 19: (220, 148, 328, 167), 20: (200, 130, 281, 117), 21: (200, 117, 299, 112), 22: (195, 107, 301, 109),
      23: (200, 105, 304, 112), 24: (200, 107, 300, 110), 25: (198, 107, 308, 112), 26: (195, 105, 311, 112), 27: (195, 105, 309, 112), 28: (195, 108, 306, 110), 29: (195, 108, 309, 112), 30: (195, 107, 305, 110)}
SIDE = {1: (5, 3), 3: (-6, 0), 4: (-6, 0), 7: (-30, -10), 8: (-34, -14), 9: (-20, -10), 10: (-10, 0), 11: (-5, 0), 14: (-2, 16), 15: (-3, 18), 16: (4, 10), 17: (-34, 0), 18: (-30, -2), 19: (-19, 6), 20: (-20, 10), 21: (3, 15)}; YAW = {14: 15, 15: 18, 16: 8, 17: 30, 18: 32, 19: 34, 20: 32, 21: 18}


# the eyes, read by eye on the close-ups (row, column)
EYES = {(0, 0): ((157, 152), (165, 153)), (0, 3): ((144, 207),), (0, 4): ((113, 167),), (0, 5): ((144, 159),), (0, 6): ((144, 168), (160, 168)), (0, 13): ((183, 187),), (0, 14): ((144, 191),), (0, 15): ((133, 181),), (0, 16): ((151, 178),), (0, 18): ((104, 208),), (0, 19): ((98, 208),), (0, 20): ((109, 204),), (0, 21): ((129, 195),),
        (0, 22): ((152, 172), (165, 172)), (0, 23): ((153, 162), (167, 162)), (0, 24): ((157, 169), (171, 169)), (0, 25): ((154, 165), (168, 165)), (0, 26): ((152, 159), (167, 159)), (0, 27): ((152, 159), (166, 159)), (0, 28): ((148, 164), (162, 164)), (0, 29): ((146, 162), (160, 162)), (0, 30): ((151, 161), (166, 161)),
        (1, 0): ((123, 152),), (1, 1): ((100, 150),), (1, 3): ((104, 206),), (1, 5): ((125, 166),), (1, 6): ((119, 169),), (1, 7): ((132, 191),), (1, 12): ((109, 179),), (1, 13): ((103, 187),), (1, 15): ((157, 176),), (1, 16): ((135, 177),), (1, 17): ((164, 203),), (1, 22): ((117, 172),), (1, 23): ((117, 163),), (1, 24): ((114, 167),), (1, 25): ((115, 165),), (1, 26): ((118, 159),), (1, 27): ((117, 159),), (1, 28): ((123, 165),), (1, 29): ((123, 164),), (1, 30): ((119, 160),),
        (2, 0): ((111, 152),), (2, 1): ((93, 149),), (2, 4): ((96, 179),), (2, 5): ((89, 167),), (2, 6): ((92, 168),), (2, 7): ((97, 195),), (2, 12): ((106, 180),), (2, 14): ((110, 195),), (2, 15): ((120, 177),), (2, 16): ((108, 177),), (2, 18): ((120, 204),), (2, 19): ((129, 195),), (2, 20): ((115, 200),), (2, 21): ((110, 190),), (2, 22): ((94, 171),), (2, 23): ((96, 162),), (2, 24): ((95, 166),), (2, 25): ((94, 165),), (2, 26): ((96, 159),), (2, 27): ((96, 159),), (2, 28): ((98, 164),), (2, 29): ((98, 163),), (2, 30): ((96, 160),)}
PAD = 90                                                                                         # room for the wings


def pose(c):
    x, y, x2, y2 = E_[c]; f = lambda x, y: (XC - 1 - (40 + x / 1.648), 85 + y / 1.648); a, b = SIDE.get(c, (0, 0)); p, q = f(x, y), f(x2, y2); return [(p[0], a, p[1] + 5), (q[0], b, q[1] + 4)], YAW.get(c, 0)


def at(r, p):
    f, a, y = p; q = math.sqrt(.5); return {0: (XC + a, y), 1: (XC - 1 - (f * q + a * q), y), 2: (XC - 1 - f, y), 3: (XC - 1 - (f * q - a * q), y), 4: (XC - a, y)}[r]


el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)


def beast(r, c, tail_x=999):
    """recoloured, its horns and tail thicker: rgba"""
    x, m = cell(r, c); x = x * m[..., None]; hsv = cv2.cvtColor(x.astype(np.float32), cv2.COLOR_RGB2HSV); h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]; l = x @ np.array([.3, .59, .11], np.float32); mu = m.astype(np.uint8)
    cy = (h > 145) & (h < 205) & (s > .22) & m; white = (l > .52) & (s < .26) & m; thick = cv2.morphologyEx((mu & ~cy).astype(np.uint8), cv2.MORPH_OPEN, el(5)); ys, xs = np.nonzero(m); low = np.arange(CELL)[:, None] > ys.max() - 13
    body = cv2.morphologyEx((mu & ~cy & ~white).astype(np.uint8), cv2.MORPH_OPEN, el(2)); far = cv2.dilate(body, el(3)) == 0; W_ = white & ~low
    if 1 <= r <= 3: W_ = W_ & (np.arange(CELL)[None] < tail_x - 24)
    horn = W_ | (cy & far & ~low & (cv2.dilate(cv2.morphologyEx(W_.astype(np.uint8), cv2.MORPH_OPEN, np.ones((2, 2), np.uint8)), el(18)) > 0)); n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(horn.astype(np.uint8), el(1)), connectivity=8)
    for i in range(1, n):
        if st[i, 4] < 30 or (W_ & (lab == i)).sum() < 12: horn[lab == i] = False
    l2 = np.where(cy & ~horn, l * .25, l); hump = step(-h, -46, -36) * step(s, .25, .45) * (h > 8); red = ((h < 14) | (h > 345)) & (s > .62) & (v > .42) & m
    black = np.array([.024, .028, .020]) + (np.clip(l2, 0, 1) ** 1.12)[..., None] * np.array([.47, .54, .36]); sp = (step(l2, .50, .86) ** 1.3 * (1 - hump * .45))[..., None]; black = black * (1 - sp) + np.array([.78, .88, .76]) * sp * .92 + np.array([.05, .09, .07]) * step(l2, .22, .45)[..., None] * (1 - sp); olive = np.array([.72, .92, .25]) * (.030 + np.clip(l2, 0, 1) ** 1.1 * .66)[..., None]; o = black * (1 - hump[..., None] * .8) + olive * hump[..., None] * .8
    hoof = white & low; o = np.where(hoof[..., None], np.array([.72, .68, .50]) * np.clip(l * .95, .3, 1)[..., None], o)
    n, lab, st, ce = cv2.connectedComponentsWithStats(red.astype(np.uint8), connectivity=8); C = np.dstack([o, m]).astype(np.float32)
    # the tail, thicker; then the horns, rimmed
    thin = m & ~cy & (cv2.dilate(thick, el(2)) == 0) & ~low & ~horn & (np.arange(CELL)[:, None] < ys.max() - 26); T = cv2.dilate(thin.astype(np.uint8), el(1)) > 0; new = T & ~m; bl = cv2.dilate(C[..., :3] * thin[..., None], el(1)); C[new, :3] = bl[new] * .7; C[new, 3] = 1
    k = cv2.morphologyEx(horn.astype(np.uint8), cv2.MORPH_CLOSE, el(2)); H1, H2 = cv2.dilate(k, el(2)) > 0, cv2.dilate(k, el(1)) > 0; C[H1] = (.03, .034, .022, 1); d = np.clip(cv2.distanceTransform(H2.astype(np.uint8), cv2.DIST_L2, 3) / 3, 0, 1)[..., None]; yy = np.arange(CELL)[:, None, None]
    C[..., :3] = np.where(H2[..., None], np.array([.93, .88, .68]) * (.62 + .38 * d) * (.90 + .10 * np.sin(yy * 1.6)), C[..., :3])
    for p in EYES.get((r, c), ()):
        sl = 1 if r == 0 and p[0] > EYES[r, c][0][0] else -1; q = (int(p[0] * 8), int(p[1] * 8)); cv2.ellipse(C, q, (32, 24), -20 * sl, 0, 360, (.015, .02, .01, 1), -1, cv2.LINE_8, 3); cv2.ellipse(C, q, (22, 13), -20 * sl, 0, 360, (.45, .95, .08, 1), -1, cv2.LINE_8, 3)
    return C, thick > 0


def crest(C, thick, r, sh, ru, dead):
    """spines on the back's edge, from the nape to the tail"""
    if r in (0, 4) or dead: return C
    x0, x1 = sh[0] - 46 * (1 if r == 2 else .72), ru[0] - 2; X = np.arange(max(2, int(x0)), min(CELL - 3, int(x1))); top = np.array([np.argmax(thick[:, x]) if thick[:, x].any() else -1 for x in X]); ok = top > 0
    if ok.sum() < 20: return C
    t = cv2.GaussianBlur(top[ok].astype(np.float32)[None], (0, 0), 3)[0]; X = X[ok]; g = 8.4 if r == 2 else 6.4; L = C.copy(); n = int((X[-1] - X[0]) / g)
    for i in range(n):
        j = min(len(X) - 1, int(i * g)); a = np.array([X[j], t[j] + 2.5]); u = i / max(1, n - 1); ln = 13 * (.62 + .38 * math.sin(math.pi * min(1, u * 1.25))); tip = a + (ln * .62, -ln); P = np.array([a - (3.4, 0), tip, a + (3.6, .5)]); cv2.fillPoly(L, [np.round(P * 8).astype(np.int32)], (.025, .03, .018, 1), cv2.LINE_8, 3); P2 = np.array([a - (1.8, 0), a + (tip - a) * .80, a + (2., .3)]); cv2.fillPoly(L, [np.round(P2 * 8).astype(np.int32)], (.27, .34, .10, 1), cv2.LINE_8, 3)
    return over(L, C * np.array([1, 1, 1, 0]) + np.dstack([np.zeros((CELL, CELL, 3)), C[..., 3] * (cv2.erode(thick.astype(np.uint8), el(1)) > 0)])).astype(np.float32)


def frame(r, c, u=0., act='sd'):
    P, yaw = pose(c); sh, ru = [np.array(at(r, p), float) for p in P]; C, thick = beast(r, c, ru[0]); C = crest(C, thick, r, sh, ru, c in (8, 9, 10, 11)); C[..., :3] *= C[..., 3:]; s2 = math.sin(2 * math.pi * u); bell = math.sin(math.pi * u)
    if act == 'sd': k = 1 + .016 * s2; C = cv2.warpAffine(C, np.float32([[1, 0, 0], [0, k, AY * (1 - k)]]), (CELL, CELL)); sh[1] -= (AY - sh[1]) * .016 * s2; ru[1] -= (AY - ru[1]) * .016 * s2
    o, fl = {'sd': (.66 + .02 * s2, .30 + .05 * s2), 'sc': (.80 + .12 * bell, .32 + .2 * bell), 'wk': (.72, .32 + .12 * s2), 'a1': (.74 + .2 * bell, .32 + .3 * bell), 'a2': (.78 + .2 * bell, .32 + .38 * bell), 'gh': (.85, .5), 'de': (.72 - .40 * u, .35 - .75 * u)}[act]
    d = int(round((2 * r + (yaw if r in (0, 4) else -yaw) / 22.5) % 16)) % 16; flip = d > 8
    if flip: d = 16 - d; C = C[:, ::-1].copy(); sh[0], ru[0] = CELL - 1 - sh[0], CELL - 1 - ru[0]
    C = cv2.copyMakeBorder(C, PAD, PAD, PAD, PAD, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0)); sh, ru = sh + PAD, ru + PAD; N_ = CELL + 2 * PAD
    near = 1 if P3.facing_axes(d)[0][1] < 0 else -1; fls = {near: fl, -near: fl}
    if d in (5, 6, 7) and act != 'de': fls[near] = fl - .55
    if d in (0, 8): fls = {1: fl - .08, -1: fl - .08}
    L = P3.Layers(N_, N_); seg = PT.wings(L, d, sh, ru, o, fls, WS)
    if d <= 1: L.items = [(z - 60, a, b) for z, a, b in L.items]; seg = []
    sm = np.zeros((N_, N_), np.uint8)
    for p, q in seg: cv2.line(sm, tuple(int(round(v)) for v in p), tuple(int(round(v)) for v in q), 255, 8)
    C[..., :3] *= 1 - .3 * cv2.GaussianBlur(sm, (0, 0), 3).astype(np.float32)[..., None] / 255; al = C[..., 3:]; C = np.concatenate([C[..., :3] / np.maximum(al, 1e-3), al], -1).astype(np.float32); I = over(over(L.render('back'), C), L.render('front')).astype(np.float32)
    if flip: I = I[:, ::-1]
    a = I[..., 3] > .5; sq = .26; ax, ay = AX + PAD, AY + PAD; S0 = cv2.warpAffine(a.astype(np.float32), np.float32([[1, 0, 0], [0, sq, ay - 3 - sq * (ay - 14)]]), (N_, N_)); n = int(N_ * SCALE) + 2; X, Y = int(ax * SCALE), int(ay * SCALE); M = np.float32([[SCALE, 0, X - ax * SCALE], [0, SCALE, Y - ay * SCALE]]); red = lambda im: cv2.warpAffine(cv2.GaussianBlur(im, (0, 0), .36 / SCALE), M, (n, n))
    A = red(np.ascontiguousarray(I[..., 3])); col = red(np.ascontiguousarray(I[..., :3] * I[..., 3:])) / np.maximum(A, 1e-3)[..., None]; s = red(S0); g = cv2.GaussianBlur(col * A[..., None], (0, 0), 1.1) / np.maximum(cv2.GaussianBlur(A, (0, 0), 1.1), 1e-3)[..., None]; col = np.clip(col + .55 * (col - g), 0, 1)
    q = np.where(A > .45, 2, np.where(s > .5, 1, 0)).astype(np.uint8); return q, np.ascontiguousarray((col * 255).round().astype(np.uint8)), X, Y


dbl = lambda s, n=2: [k for k in s for _ in range(n)]
SEQ = {'sd': ('sd', [22] * 12, 2), 'sc': ('sc', [12, 13, 14, 15, 16, 15, 14, 13], 2), 'wk': ('wk', list(range(23, 31)), 1), 'a1': ('a1', [0, 1, 2, 3, 4, 5, 6], 2), 'a2': ('a2', [22, 17, 18, 19, 20, 21, 22], 2), 'a3': ('a1', [0, 1, 2, 3, 4, 5, 6], 2), 'a4': ('a2', [22, 17, 18, 19, 20, 21, 22], 2),
       'ca': ('sc', [12, 13, 14, 15, 16, 15, 14, 13, 12], 2), 'sp': ('sc', [12, 13, 14, 15, 16, 15, 14, 13, 12], 2), 'gh': ('gh', [4, 5, 6], 2), 'de': ('de', [7, 8, 9, 10, 11], 2), 'tw': ('de', [11], 2), 'sl': ('de', [11], 1), 'gu': ('de', [11, 10, 9, 8, 7], 2)}


def build(out, pre):
    import build_cocka as K  # its writer of files
    K.SEQ, K.frame = SEQ, frame; K.build(out, pre)


if __name__ == '__main__':
    if len(sys.argv) > 1: build(sys.argv[1], 'nygo')
    else:
        from PIL import Image
        BG = np.array([112, 106, 92]); R = []
        for act, cs in (('sd', [22]), ('wk', [23, 25, 27, 29]), ('a1', [1, 3, 4]), ('a2', [18, 20]), ('sc', [13, 15]), ('de', [7, 9, 11])):
            for i, c in enumerate(cs):
                col = []; u = (SEQ[act][1].index(c)) / max(1, len(SEQ[act][1]) - 1)
                for r in range(5):
                    q, o, X, Y = frame(r, c, u, act); v = np.tile(BG, q.shape + (1,)).astype(np.uint8); v[q == 1] = v[q == 1] * .6; v[q > 1] = o[q > 1]; col.append(v[Y - 200:Y + 14, X - 135:X + 135])
                R.append(np.hstack(col))
        Image.fromarray(np.vstack(R[:8])).save('/home/claude/icons/go1.png'); Image.fromarray(np.vstack(R[8:])).save('/home/claude/icons/go2.png')
