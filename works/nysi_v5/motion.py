"""Nysi V5: the poses. pose(act, u, near): the pose at u (0..1) of an action;
near: the side (+1 right, -1 left) turned to the camera, the tail's strike goes
by it. Hands: (right, up, forward) from the chest, feet: (right, up, forward,
toe down, toe out) from the ground under him, angles in radians."""
import math
import numpy as np
S2 = lambda x: math.sin(2 * math.pi * x)
C2 = lambda x: math.cos(2 * math.pi * x)
sm = lambda x: (lambda t: t * t * (3 - 2 * t))(min(1., max(0., x)))
FWD = ((0, .30, 1.), (0, 1., -.3)); DOWN = None
REST = dict(turn=0., lean=0., side=0., hip=2.84, fwd=0., pelvis=(.02, 0, 0), chest=(.02, 0, 0), head=(.0, 0, 0), mouth=0., wind=0., planted=True,
            foot_l=(-.36, 0, .16, 0, -.05), foot_r=(.36, 0, -.10, 0, .10), hand_l=(-.92, -1.18, .34), hand_r=(.92, -1.20, .22),
            elbow_l=(-1., 0, -.8), elbow_r=(1., 0, -.8), palm_l=((-.10, -1., .30), (-.8, .1, .5)), palm_r=((.10, -1., .30), (.8, .1, .5)), curl=.60,
            o=.30, flap=0., sweep=0., em=0., tail=(1., .1, 1.), swing=0., lift=0., fx={})
GUARD = dict(REST, hip=2.38, turn=.30, pelvis=(.10, 0, 0), chest=(.20, -.18, 0), head=(-.18, -.12, 0), foot_l=(-.42, 0, .62, 0, -.1), foot_r=(.48, 0, -.55, .10, .35),
             hand_l=(-.52, -.12, 1.05), hand_r=(.70, -.38, .72), elbow_l=(-1., -1., -.2), elbow_r=(1., -.9, -.3), palm_l=((.05, .55, 1.), (0, 1., -.5)), palm_r=((-.05, .45, 1.), (0, 1., -.45)), curl=.95, o=.42)
SPREAD = dict(REST, hip=2.72, pelvis=(-.03, 0, 0), chest=(-.14, 0, 0), head=(-.06, 0, 0), foot_l=(-.50, 0, .12, 0, -.15), foot_r=(.50, 0, -.12, 0, .15), hand_l=(-2.20, .42, .42), hand_r=(2.20, .42, .42),
              elbow_l=(-.2, -1., -.5), elbow_r=(.2, -1., -.5), palm_l=((-1., .35, .3), (.25, -.6, -.75)), palm_r=((1., .35, .3), (-.25, -.6, -.75)), curl=.75, o=1.)
THRUST = dict(REST, hip=2.42, pelvis=(.16, 0, 0), chest=(.34, 0, 0), head=(-.34, 0, 0), fwd=.18, foot_l=(-.40, 0, .85, 0, -.1), foot_r=(.42, 0, -.70, .25, .2), hand_l=(-.28, .62, 1.78), hand_r=(.28, .62, 1.78),
              elbow_l=(-1., -.8, 0), elbow_r=(1., -.8, 0), palm_l=((-.12, .75, .8), (0, .7, -.8)), palm_r=((.12, .75, .8), (0, .7, -.8)), curl=.45, o=.10, mouth=.9)
LYING = dict(REST, lean=1., hip=2.78, pelvis=(0, 0, 0), chest=(0, 0, .06), head=(.10, .35, 0), foot_l=(-.42, 0, .10, .5, -.3), foot_r=(.55, .32, .62, .3, .5), hand_l=(-1.35, -.55, -.20), hand_r=(1.55, .30, -.20),
             elbow_l=(-.3, -1, -.1), elbow_r=(.4, -1., -.1), palm_l=((-.8, -.5, -.1), (0, 0, -1.)), palm_r=((.8, .5, 0), (0, 0, -1.)), curl=.8, o=.72, tail=(1., .2, 1.))


def mix(a, b, t):
    o = {}
    for k in a:
        x, y = a[k], b[k]
        if k in ('fx', 'planted'): o[k] = x
        elif k.startswith('palm'): o[k] = tuple(tuple(p + (q - p) * t for p, q in zip(m, n)) for m, n in zip(x, y))
        elif isinstance(x, tuple): o[k] = tuple(p + (q - p) * t for p, q in zip(x, y))
        else: o[k] = x + (y - x) * t
    return o


def keys(u, K):
    """K: (time, pose, how: 0 eased, 1 fast at the end (a blow), 2 fast at the start)"""
    for (a, p, _), (b, q, e) in zip(K[:-1], K[1:]):
        if u <= b: t = min(1., max(0., (u - a) / (b - a))); t = (sm(t), t * t, 1 - (1 - t) ** 2)[e]; return mix(p, q, t)
    return dict(K[-1][1])


def mirror(p):
    q = dict(p); f = lambda v: (-v[0],) + tuple(v[1:])
    for a in ('hand', 'elbow', 'foot'): q[a + '_l'], q[a + '_r'] = f(p[a + '_r']), f(p[a + '_l'])
    for s in 'lr': v = p['foot_' + 'rl'['lr'.index(s)]]; q['foot_' + s] = (-v[0], v[1], v[2], v[3], -v[4])
    q['palm_l'], q['palm_r'] = tuple(f(v) for v in p['palm_r']), tuple(f(v) for v in p['palm_l'])
    for a in ('pelvis', 'chest', 'head'): v = p[a]; q[a] = (v[0], -v[1], -v[2])
    q['turn'], q['side'], q['swing'] = -p['turn'], -p['side'], -p['swing']; return q


def foot(ph, st, h):
    ph %= 1.
    if ph < .5: t = ph / .5; return (h * .30 * sm((t - .72) / .28), st * (1 - 2 * t), -.30 * (1 - sm(t / .22)) + .50 * sm((t - .68) / .32))
    t = (ph - .5) / .5; return (h * .30 * (1 - sm(t / .3)) + h * math.sin(math.pi * t) ** 1.0, st * (-1 + 2 * (t * t * (3 - 2 * t) * .8 + t * .2)), .50 * (1 - sm(t / .45)) - .30 * sm((t - .5) / .5))


def guard(u):
    b = S2(u); p = dict(GUARD); p.update(hip=GUARD['hip'] + .035 * b, o=.42 + .04 * b, flap=.03 * b, tail=(2 * math.pi * u + .5, .22, 1.))
    v = p['hand_l']; p['hand_l'] = (v[0], v[1] + .05 * S2(u + .15), v[2] + .04 * b); v = p['hand_r']; p['hand_r'] = (v[0], v[1] + .05 * S2(u + .4), v[2] - .04 * b); v = p['chest']; p['chest'] = (v[0] + .02 * b, v[1] + .03 * C2(u), 0); return p


def pose(act, u, near=1):
    if act == 'SD':
        b = S2(u); p = dict(REST); p.update(chest=(.02 - .025 * b, .03 * C2(u), .012 * C2(u)), head=(-.01 + .02 * b, -.05 * C2(u), 0), hip=2.84 + .008 * b, side=.03 * C2(u), o=.30 + .02 * b, tail=(1. + .6 * b, .10, 1.),
                                             hand_l=(-.92 - .015 * b, -1.18 + .025 * b, .34), hand_r=(.92 + .015 * b, -1.20 + .025 * b, .22)); return p
    if act == 'WK':
        l, r = foot(u, .82, .42), foot(u + .5, .82, .42); a = C2(u); p = dict(REST)
        p.update(hip=2.82 - .045 * math.cos(4 * math.pi * u), foot_l=(-.24, l[0], l[1], l[2], -.04), foot_r=(.24, r[0], r[1], r[2], .04), side=-.05 * S2(u), pelvis=(.05, .14 * a, .035 * S2(u)), chest=(.07, -.22 * a, -.03 * S2(u)), head=(-.05, .10 * a, 0),
                 hand_l=(-.84, -1.10 + .05 * a, .18 - .62 * a), hand_r=(.84, -1.10 - .05 * a, .18 + .62 * a), elbow_l=(-.5, .0, -1.), elbow_r=(.5, 0, -1.), palm_l=((-.05, -.9, .45 - .35 * a), (-.9, .1, .3)), palm_r=((.05, -.9, .45 + .35 * a), (.9, .1, .3)),
                 o=.20 + .05 * S2(u), flap=.07 * S2(2 * u), swing=.28 * S2(u), wind=.12, tail=(2 * math.pi * u, .15, 1.)); return p
    if act == 'SC': return guard(u)
    if act == 'GH':
        H = dict(REST, hip=2.50, fwd=-.35, pelvis=(-.12, -.10, 0), chest=(-.38, -.35, -.12), head=(-.30, -.25, -.15), foot_l=(-.42, 0, .55, -.2, -.1), foot_r=(.45, 0, -.75, .1, .3), hand_l=(-1.10, -.10, .75), hand_r=(1.20, .15, .30),
                 elbow_l=(-1., -.8, -.4), elbow_r=(1., -.6, -.6), palm_l=((-.4, .7, .8), (0, .7, -.8)), palm_r=((.5, .8, .5), (0, .5, -.8)), curl=.4, o=.06, flap=-.05, mouth=.5, wind=-.2, tail=(1.8, .3, 1.))
        return keys(u, [(0, guard(0), 0), (.30, H, 2), (.55, mix(H, GUARD, .25), 0), (1., guard(0), 0)])
    if act in ('A1', 'A5'):
        g = guard(0); W = dict(g, hip=2.42, fwd=-.12, turn=.45, chest=(-.06, .55, .06), head=(-.02, -.55, 0), pelvis=(.0, .15, 0), hand_r=(1.02, .62, -.25), elbow_r=(1., .3, -.9), palm_r=((.1, 1., .2), (.2, .2, -1.)), hand_l=(-.45, -.30, 1.15), o=.62, flap=.12, tail=(1.8, .35, 1.))
        X = dict(g, hip=2.20, fwd=.42, turn=-.10, chest=(.42, -.50, -.05), head=(-.36, .36, 0), pelvis=(.18, -.15, 0), foot_l=(-.42, 0, 1.02, 0, -.1), foot_r=(.45, 0, -.62, .45, .3), hand_r=(.12, -.20, 1.78), elbow_r=(1., .2, -.2), palm_r=((-.5, -.1, 1.), (.4, .9, .1)), hand_l=(-.95, -.75, -.10), elbow_l=(-1., 0, -1.), o=.70, flap=.02, wind=.25, mouth=.5, tail=(2.9, .4, 1.))
        Y = dict(X, chest=(.46, -.78, -.05), head=(-.36, .60, 0), hand_r=(-.72, -.92, 1.05), palm_r=((-.9, -.5, .5), (.4, .5, .8)), o=.58, tail=(3.6, .4, 1.))
        p = keys(u, [(0, g, 0), (.30, W, 0), (.48, X, 1), (.62, Y, 2), (.72, Y, 0), (1., g, 0)]); p['fx'] = {'claw': 'r'} if .36 < u < .80 else {}
        if act == 'A5': p = mirror(p); p['fx'] = {'claw': 'l'} if .36 < u < .80 else {}
        return p
    if act == 'A2':
        g = guard(0); W = dict(g, hip=2.32, fwd=-.30, chest=(-.16, 0, 0), head=(-.36, 0, 0), hand_l=(-1.05, .10, .55), hand_r=(1.05, .05, .45), mouth=.8, o=.65, flap=.10)
        X = dict(g, turn=.05, hip=2.25, fwd=.75, pelvis=(.45, 0, 0), chest=(.62, 0, 0), head=(-.86, 0, 0), mouth=1., foot_l=(-.38, 0, 1.30, 0, -.1), foot_r=(.42, 0, -.35, .7, .2), hand_l=(-1.15, -.45, -.65), hand_r=(1.15, -.45, -.65), elbow_l=(-1., .3, -.6), elbow_r=(1., .3, -.6),
                 palm_l=((-.4, -.4, -1.), (0, 1., -.3)), palm_r=((.4, -.4, -1.), (0, 1., -.3)), o=.60, flap=.18, wind=.4)
        Y = dict(X, mouth=0., head=(-.62, 0, .10)); Z_ = dict(X, mouth=0., fwd=.60, chest=(.52, .12, 0), head=(-.60, .28, .22))
        p = keys(u, [(0, g, 0), (.30, W, 0), (.46, X, 1), (.56, Y, 0), (.72, Z_, 0), (1., g, 0)]); p['fx'] = {'bite': (u - .36) / .36}; return p
    if act == 'A3':
        g = guard(0); sw = 0 if u < .25 else sm((u - .25) / .27) if u < .52 else 1. if u < .72 else 1 - sm((u - .72) / .28); w = math.sin(math.pi * min(1., u / .28))
        X = dict(g, hip=2.05, turn=-.95 * near, chest=(.42, .55 * near, -.10 * near), head=(-.25, .62 * near, 0), pelvis=(.22, 0, 0), foot_l=(-.55, 0, .45, 0, -.3), foot_r=(.55, 0, -.45, 0, .3), hand_l=(-1.35, -.35, .70), hand_r=(1.35, -.35, .70), palm_l=((-.7, -.2, .7), (0, 1, 0)), palm_r=((.7, -.2, .7), (0, 1, 0)))
        p = mix(g, X, sw); p['turn'] += .35 * near * w * (1 - sw); p.update(o=.40 + .15 * math.sin(math.pi * u), swing=(2.10 * sw - .50 * w * (1 - sw)) * near, lift=.55 * sw, tail=(1. + 1.2 * sw, .2 - .6 * sw, 1.)); p['fx'] = {'lash': 1} if .28 < u < .74 else {}; return p
    if act == 'A4':
        g = guard(0); W = dict(g, turn=0., hip=2.86, chest=(-.24, 0, 0), head=(-.02, 0, 0), foot_l=(-.36, .16, .30, .45, -.1), foot_r=(.36, .16, -.20, .55, .2), hand_l=(-1.40, .30, -.30), hand_r=(1.40, .30, -.30), elbow_l=(-.6, -.6, -1.), elbow_r=(.6, -.6, -1.), o=1., flap=.10)
        X = dict(g, turn=0., hip=2.18, fwd=.30, pelvis=(.18, 0, 0), chest=(.46, 0, 0), head=(-.46, 0, 0), foot_l=(-.48, 0, .75, 0, -.2), foot_r=(.48, 0, -.45, .3, .2), hand_l=(-.85, -.55, .95), hand_r=(.85, -.55, .95), o=1., sweep=1.10, flap=-.25, wind=.35, mouth=.5)
        return keys(u, [(0, g, 0), (.30, W, 0), (.40, dict(W, hip=2.90), 0), (.58, X, 1), (.78, dict(X, sweep=.95), 0), (1., g, 0)])
    if act == 'SP':
        up = sm(u / .22); w = S2(3 * u); p = mix(pose('SD', 0), SPREAD, up); p.update(o=.32 + .68 * up, flap=.03 * w * up, em=min(1., .06 + .94 * u / .85) + .05 * w * up, tail=(1. + .6 * S2(u), .15, 1.), wind=.10 * up, mouth=.55 * sm((u - .25) / .5), hip=p['hip'] + .02 * w * up)
        p['fx'] = {'throat': sm((u - .10) / .75), 't': u}; return p
    if act == 'CA':
        e = pose('SP', .999); G_ = dict(e, chest=(-.24, 0, 0), head=(-.16, 0, 0), hand_l=(-1.30, .10, -.25), hand_r=(1.30, .10, -.25), elbow_l=(-1., -.4, -1.), elbow_r=(1., -.4, -1.), hip=2.60)
        p = keys(u, [(0, e, 0), (.16, e, 0), (.32, G_, 0), (.46, THRUST, 1), (.76, dict(THRUST, fwd=.24, mouth=1.), 0), (1., REST, 0)]); cl = sm((u - .06) / .44)
        p.update(o=1. - .92 * cl + .22 * sm((u - .80) / .20), em=max(0, 1 - sm((u - .06) / .48)), flap=0.); p['fx'] = {'throat': 1 - sm((u - .30) / .30), 't': u} if u < .6 else {}; return p
    if act == 'DE':
        g = guard(0); H = pose('GH', .30); K = dict(H, lean=0., fwd=-.10, hip=2.30, chest=(.30, .20, .10), head=(.35, .15, .12), hand_l=(-.10, -.45, .55), hand_r=(.35, -.60, .60), palm_l=((.8, -.2, .3), (0, .3, 1.)), palm_r=((-.8, -.2, .3), (0, .3, 1.)), o=.22, mouth=.6)
        B_ = dict(K, hip=2.05, lean=.10, fwd=-.25, chest=(-.20, -.10, -.08), head=(-.35, -.2, -.1), hand_l=(-1.1, .1, .4), hand_r=(1.2, .2, .3), foot_l=(-.42, 0, .55, -.1, -.1), foot_r=(.50, 0, -.05, 0, .3), o=.45)
        F_ = dict(mix(B_, LYING, .7), lean=.66, hip=2.25, hand_l=(-1.2, .55, .55), hand_r=(1.3, .7, .5), o=.75)
        L = dict(LYING, foot_r=(.55, .32, .85, .3, .5), hand_l=(-1.3, -.2, .25), hand_r=(1.5, .5, .25))
        return keys(u, [(0, g, 0), (.10, H, 2), (.34, K, 0), (.52, dict(K, hip=2.12, chest=(.36, -.08, -.05)), 0), (.68, B_, 0), (.80, F_, 1), (.86, L, 0), (.94, LYING, 2), (1., LYING, 0)])
    if act == 'TW': return dict(LYING)
    if act == 'SL':
        K = dict(REST, hip=2.0, lean=.12, fwd=-.1, chest=(.15, 0, .08), head=(.30, .1, .1), foot_l=(-.42, 0, .45, 0, -.1), foot_r=(.48, 0, .15, 0, .2), hand_l=(-1., -.9, .2), hand_r=(1., -.9, .2), o=.40)
        F_ = dict(mix(K, LYING, .7), lean=.62, hip=2.25, o=.62)
        return keys(u, [(0, REST, 0), (.28, K, 0), (.50, F_, 0), (.66, LYING, 0), (1., LYING, 0)])
    if act == 'GU': return pose('SL', 1. - u)
    raise KeyError(act)
