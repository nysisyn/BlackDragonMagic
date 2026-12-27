"""The spirits' icons for Remastered Spell Icons (Renegade0's format, one flat
colour, 90 / 80 / 52 / 42 / 38 px): Semptriolix, Aquazz'atrix and Hekatomb take
the mod's own manti-drake, dracolisk and draco-sphinx (ny#mmdk, ny#mdrl,
ny#mdsx); Nydra'Nath (NY#ANCN: a horned and winged bust) and the choice
(NY#HANC: a dragon's eye) are drawn here. Run from the mod root."""
import math, shutil, subprocess, sys
import numpy as np, cairocffi as cairo
from PIL import Image
COL = (54, 141, 21); K = 16
SIZES = {'B_90': 90, 'C_80': 80, 'A_52': 52, 'A_42': 42, 'B_38': 38}
R = 'works/icons/rsi/'


def canvas(k=.86):
    s = cairo.ImageSurface(cairo.FORMAT_A8, 90 * K, 90 * K); c = cairo.Context(s); c.scale(K, K); c.translate(45, 45); c.scale(k, k); c.translate(-45, -45)      # about 64 px wide, as the others
    c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); return s, c


def spline(c, pts, close=True):
    """pts: (x, y) smooth or (x, y, 1) sharp corners; quadratic-ish Catmull-Rom"""
    n = len(pts); P = [(p[0], p[1]) for p in pts]; sharp = [len(p) > 2 for p in pts]
    def tan(i):
        if sharp[i]: return None
        a, b = P[(i - 1) % n], P[(i + 1) % n]; return ((b[0] - a[0]) / 6, (b[1] - a[1]) / 6)
    c.move_to(*P[0])
    for i in range(n if close else n - 1):
        j = (i + 1) % n; a, b = P[i], P[j]; ta, tb = tan(i), tan(j)
        ta = ta or ((b[0] - a[0]) / 3, (b[1] - a[1]) / 3); tb = tb or ((b[0] - a[0]) / 3, (b[1] - a[1]) / 3)
        c.curve_to(a[0] + ta[0], a[1] + ta[1], b[0] - tb[0], b[1] - tb[1], *b)
    if close: c.close_path()


def shape(c, pts, gap=1.3):
    """a filled shape, with a gap cut round it in what lies behind"""
    spline(c, pts)
    if gap: c.set_operator(cairo.OPERATOR_CLEAR); c.set_line_width(2 * gap); c.stroke_preserve()
    c.set_operator(cairo.OPERATOR_OVER); c.set_source_rgba(0, 0, 0, 1); c.fill()


def cut(c, pts, w=0.):
    c.set_operator(cairo.OPERATOR_CLEAR)
    if w: spline(c, pts, False); c.set_line_width(w); c.stroke()
    else: spline(c, pts); c.fill()
    c.set_operator(cairo.OPERATOR_OVER)


def both(c, f):
    for m in (1, -1):
        c.save(); c.translate(45, 0); c.scale(m, 1); f(); c.restore()


def sym(c, half, gap=1.3):
    """a symmetrical shape from its right half (from the axis to the axis)"""
    full = [((45 + p[0],) + tuple(p[1:])) for p in half] + [((45 - p[0],) + tuple(p[1:])) for p in half[::-1] if p[0] > 0]
    shape(c, full, gap)


def nydranath():
    s, c = canvas()
    def wing():
        shape(c, [(5, 60, 1), (12, 44), (19, 24), (20, 8, 1), (24, 16), (32, 21), (38, 32, 1), (33.5, 35), (36.5, 48, 1), (30, 48),
                  (29.5, 60, 1), (22, 57), (14, 64, 1)], 0)
        for a, m, b in (((23, 18), (30, 24), (34.6, 34.6)), ((21.5, 23), (28.5, 33), (31.2, 48)), ((20, 30), (25, 42), (25.5, 57.6))):
            cut(c, [a, m, b], 1.2)
    both(c, wing)
    sym(c, [(0, 52), (8, 54), (15, 51), (20, 47, 1), (20, 53), (25, 58, 1), (18, 60), (17, 66, 1), (12, 64), (9, 72), (0, 82, 1)])      # shoulders
    both(c, lambda: cut(c, [(2.2, 60, 1), (9, 58.5), (13, 59.5, 1), (8, 63.5), (2.2, 66.5, 1)]))
    both(c, lambda: cut(c, [(1.6, 70, 1), (6.6, 67.2, 1), (4.6, 72), (1.6, 76, 1)]))
    sym(c, [(0, 20, 1), (3, 26, 1), (7, 22, 1), (8.4, 29), (8.6, 38), (6.6, 47), (3, 53), (0, 55, 1)])                                   # the face, crowned
    both(c, lambda: cut(c, [(1.7, 39.6, 1), (4.4, 37), (7.4, 35.4, 1), (6.6, 39), (4, 40.6)]))
    cut(c, [(41, 50.2, 1), (43, 47.8), (47, 47.8), (49, 50.2, 1), (45, 49.2)])
    both(c, lambda: cut(c, [(0, 26.5, 1), (1.5, 31), (0, 35, 1)]))
    def horn():                                                                              # a ram's: round the ear, its tip forward
        N = 60; out, inn = [], []
        for i in range(N + 1):
            t = i / N; a = math.radians(-165 + 330 * t); r = 9.4 - 3.6 * t; w = 4.0 * (1 - t) ** .7 + .2
            cx, cy = 15.4 - 1.2 * t, 35 + 1.5 * t
            out.append((cx + (r + w) * math.cos(a), cy + (r + w) * math.sin(a))); inn.append((cx + (r - w) * math.cos(a), cy + (r - w) * math.sin(a)))
        shape(c, out + inn[::-1], 1.4)
        for i in range(8, 48, 8): cut(c, [out[i], ((out[i + 2][0] + inn[i + 2][0]) / 2, (out[i + 2][1] + inn[i + 2][1]) / 2), inn[i]], 1.0)
    both(c, horn)
    return s


def abishai():
    s, c = canvas()
    def wing():
        shape(c, [(7, 50, 1), (14, 34), (25, 18), (27, 5, 1), (31, 14), (39, 22), (43, 36, 1), (37.5, 38), (38, 51, 1), (31, 49),
                  (28, 60, 1), (22, 55), (13, 58, 1)], 0)
        for a, m, b in (((29.5, 16), (36, 24), (39.8, 36.6)), ((27.5, 20), (33, 32), (34.6, 48.8)), ((24, 26), (26, 40), (25.4, 56.4))): cut(c, [a, m, b], 1.2)
    both(c, wing)
    both(c, lambda: shape(c, [(2, 27, 1), (4, 18), (10, 9), (17, 5, 1), (13, 13), (11, 22), (9.5, 31, 1)]))                              # horns, back and up
    both(c, lambda: shape(c, [(8, 36, 1), (13, 32), (20, 30, 1), (15.5, 36), (9, 42, 1)]))                                             # the cheeks' spines
    both(c, lambda: shape(c, [(7.6, 44, 1), (12, 43), (17, 44, 1), (12.5, 47), (6.5, 50, 1)]))
    sym(c, [(0, 24, 1), (4, 25), (9.4, 30, 1), (9, 38), (6.4, 46), (5.8, 55), (6.6, 61), (4.4, 67), (0, 69, 1)])                          # a long dragon's muzzle
    both(c, lambda: cut(c, [(2.4, 41.4, 1), (5, 37.6), (8, 35.4, 1), (7.4, 39.4), (4.8, 42)]))
    both(c, lambda: cut(c, [(2.2, 60.4), (4, 59), (4.2, 61.6)]))
    both(c, lambda: cut(c, [(1.4, 30), (2.0, 40), (2.0, 54)], .9))
    both(c, lambda: shape(c, [(5.2, 66, 1), (7.4, 70), (5.6, 76, 1), (3.4, 70.4), (3.4, 68, 1)], .8))                                   # fangs
    sym(c, [(0, 71.5, 1), (2.2, 73), (0, 84, 1)], .8)
    return s


def eye():
    s, c = canvas()
    # the lids, horned; the iris and its slit
    shape(c, [(14, 47, 1), (24, 34), (38, 27), (52, 27), (66, 33), (77, 42, 1), (70, 53), (57, 61), (43, 63), (28, 58)], 0)
    cut(c, [(20, 46.6, 1), (29, 38), (41, 32.5), (53, 32.5), (64, 37), (71, 43, 1), (64, 50.5), (54, 56), (43, 57.5), (31, 54)])
    c.arc(46, 45, 11.4, 0, 7); c.fill()
    cut(c, [(46, 32.5, 1), (49.6, 41), (49.6, 49), (46, 57.5, 1), (42.4, 49), (42.4, 41)])
    for a in range(0, 360, 24):
        q = math.radians(a + 12)
        if abs(math.cos(q)) > .45: cut(c, [(46 + 7 * math.cos(q), 45 + 7 * math.sin(q)), (46 + 10 * math.cos(q), 45 + 10 * math.sin(q))], .9)
    for x, y, tx, ty, w in ((22, 34, 12, 23, 3.2), (32, 28.5, 26, 14, 3.6), (45, 26, 45, 9, 3.8), (58, 28.5, 64, 14, 3.6), (69, 34.5, 79, 24, 3.2)):   # scales as thorns
        dx, dy = tx - x, ty - y; n = math.hypot(dx, dy); px, py = -dy / n * w, dx / n * w
        shape(c, [(x + px, y + py, 1), (x + dx * .5 + px * .55, y + dy * .5 + py * .55), (tx, ty, 1), (x + dx * .5 - px * .55, y + dy * .5 - py * .55), (x - px, y - py, 1)], 1.0)
    for x, y, tx, ty, w in ((31, 62, 28, 72, 2.6), (45, 66, 45, 79, 3.), (59, 63.5, 63, 73, 2.6)):                                                    # tears of acid
        shape(c, [(x, y, 1), (x + w, (y + ty) / 2 + 1), (x, ty), (x - w, (y + ty) / 2 + 1)], 0)
    return s


def save(name, s):
    a = np.frombuffer(s.get_data(), np.uint8).reshape(90 * K, s.get_stride())[:, :90 * K]
    a = Image.fromarray(a.copy())
    for k, n in SIZES.items():
        g = a.resize((n, n), Image.LANCZOS if n > 60 else Image.BOX)
        im = Image.new('RGBA', (n, n), COL + (0,)); im.putalpha(g); im.save(f'{R}{name}_{k}.png')


save('ny#ancn', nydranath()); save('ny#hanc', eye()); save('ny#baaz', abishai())
for new, old in (('ny#hmdk', 'ny#mmdk'), ('ny#aqzt', 'ny#mdrl'), ('ny#phat', 'ny#mdsx'), ('ny#cort', 'ny#mhyd'), ('ny#best', 'ny#mchi'), ('ny#boga', 'ny#mdtu'), ('ny#fyzz', 'ny#swyv')):
    for k in SIZES: shutil.copy(f'{R}{old}_{k}.png', f'{R}{new}_{k}.png')
for n in ('ny#hanc', 'ny#ancn', 'ny#hmdk', 'ny#aqzt', 'ny#phat', 'ny#cort', 'ny#best', 'ny#baaz', 'ny#boga', 'ny#fyzz'):
    subprocess.run([sys.executable, 'works/restructure/rsi_icons.py', n, '.'], check=True)
