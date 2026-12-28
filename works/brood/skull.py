"""A dragon's bare skull, great horns curled forward, eyes burning green: the dracimera's (dracimera.py),
on its own for the wyvern drake (works/fyzztikrana/build.py, LOOK=drake)."""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'semptriolix'))
from parts import P3


def skull(w, h, c, dd, turn, gape, z):
    """a dragon's bare skull seen from direction dd (16ths), turned by an angle on the picture: rgba"""
    import cairocffi as cairo
    S = 4; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, w * S, h * S); K = cairo.Context(sf); K.scale(S, S); K.translate(.5, .5); K.set_line_join(cairo.LINE_JOIN_ROUND); K.set_line_cap(cairo.LINE_CAP_ROUND)
    R_, U_, F_ = P3.facing_axes(dd); pr = lambda v: np.array(P3.proj(v)[:2]) / 8; dv = np.array([0, -.38, 1.]); dv /= np.linalg.norm(dv); f = pr(U_ * dv[1] + F_ * dv[2]); lat = pr(R_); up = pr(U_ * .93 + F_ * .30); m = np.array([[np.cos(turn), -np.sin(turn)], [np.sin(turn), np.cos(turn)]]); f, lat, up = m @ f, m @ lat, m @ up; up = up / (np.linalg.norm(up) + 1e-6)
    T = lambda u, v=0., s=0.: c + (f * u + up * v + lat * s) * z; toward = f[1] > -.12 or abs(f[0]) > .55; front = abs(f[0]) < .60; near = 1 if lat[1] > 0 else -1
    DK, B0, B1, B2 = (.03, .034, .024), np.array([.45, .45, .34]), np.array([.68, .67, .53]), np.array([.90, .89, .76])
    def stroke(P, col, wd): [(K.move_to if i == 0 else K.line_to)(*p) for i, p in enumerate(P)]; K.set_source_rgb(*np.clip(col, 0, 1)); K.set_line_width(wd * z); K.stroke()
    def poly(P, col, wd=.9): [(K.move_to if i == 0 else K.line_to)(*p) for i, p in enumerate(P)]; K.close_path(); K.set_source_rgb(*np.clip(col, 0, 1)); K.fill_preserve(); K.set_source_rgb(*DK); K.set_line_width(wd * z); (K.stroke() if wd else K.new_path())
    def disc(p, r, col): K.arc(p[0], p[1], r * z, 0, 7); K.set_source_rgb(*np.clip(col, 0, 1)); K.fill()
    def horn(s):                                                                             # out and back from the temple, then down and round to the front
        C = [np.array(q, float) for q in ((-1.5, 3.6, 3.0 * s), (-8.5, 9.5, 8.5 * s), (-13.0, 1.5, 14.5 * s), (-2.5, -8.0, 13.5 * s), (6.5, -6.0, 10.5 * s))]; n = 22
        P = [T(*sum(math.comb(4, j) * (1 - t) ** (4 - j) * t ** j * C[j] for j in range(5))) for t in np.linspace(0, 1, n)]; W = [6.2 * (1 - i / (n - 1)) ** .75 + 1.0 for i in range(n)]
        for i in range(n - 1): stroke([P[i], P[i + 1]], DK, W[i] + 1.9)
        for i in range(n - 1): stroke([P[i], P[i + 1]], (B1 if i % 3 else B0) * (.80 + .2 * i / n), W[i])
        for i in range(n - 1): q = np.array([-.35, -.75]) * W[i] * .22 * z; stroke([P[i] + q, P[i + 1] + q], B2 * .97, W[i] * .30)
    def face():
        g = gape
        # the lower jaw, bare, its teeth
        J = -2.6 - 6.5 * g; stroke([T(1, -2.2), T(9, -3.0 + (J + 2.6) * .6), T(16.5, -2.4 + J + 1.8)], DK, 5.0); 
        if g > .12: poly([T(3, -1.5, -2.0), T(3, -1.5, 2.0), T(17, -1.5, 1.6), T(16, J + 1, 0)], (.16, .42, .05), 0)
        stroke([T(1, -2.2), T(9, -3.0 + (J + 2.6) * .6), T(16.5, -2.4 + J + 1.8)], B0, 3.4)
        # brow, cheekbones, the long snout
        for q, e in ((DK, 1.8), (B1, 0)): stroke([T(0, 1.4), T(5, 1.0)], q, 11.0 + e); stroke([T(5, .8), T(12, -.2)], q, 7.6 + e); stroke([T(12, -.2), T(18.0, -1.0)], q, 5.6 + e)
        for s in (-1, 1) if front else (near,):
            for q, e in ((DK, 1.5), (B1 * .95, 0)): stroke([T(-1.0, -1.2, 4.6 * s), T(5.5, -1.6, 3.2 * s)], q, 3.4 + e)
        stroke([T(-1.5, 3.4), T(6, 2.6), T(12.5, 1.2), T(17.5, .2)], B2, 2.5)                              # the lit ridge
        for i in range(4): u = 7 + i * 2.6; stroke([T(u, 2.2 - i * .4, -1.2), T(u + .4, 2.2 - i * .4, 1.2)], B0, .8)     # sutures
        for s in (-1, 1) if front else (near,):                                              # sockets, nostrils, fangs
            o = 1. if front else .5; stroke([T(1.6, 1.9, 4.0 * s * o), T(5.4, .7, 3.0 * s * o)], (.02, .025, .015), 4.6); disc(T(3.7, 1.2, 3.4 * s * o), 1.75, (.42, .95, .06)); disc(T(3.9, 1.3, 3.4 * s * o), .85, (.85, 1., .45)); stroke([T(14.6, .4, 1.5 * s * o), T(16.4, -.2, 1.2 * s * o)], (.05, .055, .035), 1.5)
            for u, l in ((8.5, 2.0), (11.0, 2.4), (13.4, 2.6), (16.4, 4.2)): stroke([T(u, -1.6 - (u - 8) * .06, 2.4 * s * o), T(u + .3, -1.6 - l, 2.4 * s * o)], DK, 2.0); stroke([T(u, -1.6, 2.4 * s * o), T(u + .3, -1.4 - l, 2.4 * s * o)], B2, 1.15)
        for s in (-1, 0, 1): e = T(-4.5, 6.8 - abs(s) * 1.4, 3.0 * s); stroke([T(-.5, 4.0, 2.4 * s), e], DK, 2.8); stroke([T(-.5, 4.0, 2.4 * s), e], B0, 1.5)      # spikes behind the brow
    def nape():
        for q, e in ((DK, 1.8), (B1 * .92, 0)): stroke([T(-1.2, .6, -2.2), T(-1.2, .6, 2.2)], q, 10.5 + e); stroke([T(2, .4), T(12, -1.0)], q, 6.0 + e) if not front else None
        stroke([T(-1.5, 3.4, -2.0), T(-1.5, 3.4, 2.0)], B2 * .95, 2.6); stroke([T(-1.8, -2.4, -1.2), T(-1.8, -2.4, 1.2)], (.10, .11, .07), 3.0)
        for s in (-1, 0, 1): e = T(-4.0, 7.0 - abs(s) * 1.4, 3.0 * s); stroke([T(-.5, 4.0, 2.4 * s), e], DK, 2.8); stroke([T(-.5, 4.0, 2.4 * s), e], B0, 1.5)
    if front:
        if toward: horn(-1); horn(1); face()
        else: nape(); horn(-1); horn(1)
    else: horn(-near); face(); horn(near)
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(h * S, w * S, 4)[..., [2, 1, 0, 3]].astype(np.float32) / 255; a = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA); al = a[..., 3:]; a[..., :3] /= np.maximum(al, 1e-3); return a
