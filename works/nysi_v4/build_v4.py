"""Nysi V4 (2026-12-25, the user's pictures and wishes): the game's male elf
(the monk, CEMB1*) all in black with ivory trims, bone ribs on the chest,
scaled forearms, black trousers touched with green and ivory; great olive wings (an emerald energy
spreads through them while he casts), ivory ram's horns, a bone crown, a spiked tail (parts_v4.py).
SP: arms spread and still, wings open, the throat fills with acid. CA: the
wings fold, both arms thrust forward, he breathes (nothing is drawn: the
spell brings its own breath). Attacks: A1 claws, A2 bite, A3 tail, A4 wings,
A5 claws (the other hand). A BG2-style monster (INI type 7000,
split_bams=0): G1 (WK SC SD GH DE TW SL GU) and G2 (A1 A2 A3 A4 A5 SP CA),
9 directions (S to N), the eastern ones mirrored by the engine.
Usage: build_v4.py <out dir>"""
import math, os, sys
import numpy as np, cv2
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath')
import bamread, charpal, parts_v4 as P3, flame
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')
# The monk kit's Dragon Body grows with his levels (2026-12-26): VARIANT
# (environment NYSI_VARIANT) 'full' the V4 (levels 15+), 'nowings' without the
# wings (10-14), 'bare' without the wings nor the tail (1-9). Without the tail
# the tail strike (A3) becomes a claw strike (A5's); without the wings the
# wing strike (A4) becomes a bite (A2's).
VARIANT = os.environ.get('NYSI_VARIANT', 'full')
WINGS = VARIANT == 'full'
TAIL = VARIANT in ('full', 'nowings')

CW, CH, FX, FY = 230, 240, 115, 160
G1 = [('WK', 'cemb1g11', 0), ('SC', 'cemb1g13', 27), ('SD', 'cemb1g1', 9), ('GH', 'cemb1g14', 36),
      ('DE', 'cemb1g15', 45), ('TW', 'cemb1g16', 54), ('SL', 'cemb1g19', 81), ('GU', 'cemb1g19', -81)]
G2 = [('A1', 'cemb1a1', 0), ('A2', 'cemb1a3', 0), ('A3', 'cemb1a2', 0), ('A4', 'cemb1a1', 0),
      ('A5', 'cemb1a2', 0), ('SP', 'cemb1ca', 0), ('CA', 'cemb1ca', 18)]
_cache = {}


CUT = 0.27                     # the mage's head above this fraction of the height, the thief's body below
WAIST = 0.50                   # the trousers below this one


def load(name):
    if name not in _cache:
        fr, pal, cyc, tr = bamread.read(os.path.join(SRC, f'{name}.bam'))
        _cache[name] = (fr, pal, cyc, tr, flame.skin_lut(pal), charpal.classes(pal))   # classes from the game's own colours
    return _cache[name]


COLV2 = {'metal': ((60, 56, 44), (226, 216, 184)),     # buckles: ivory
         'minor': ((5, 5, 5), (62, 64, 58)),            # the kilt, the sash: black
         'major': ((3, 3, 3), (58, 60, 56)),            # the tunic: black leather
         'skin': ((40, 25, 17), (196, 146, 110)),       # fair to tanned
         'leather': ((8, 8, 8), (92, 92, 84)),
         'trousers': ((4, 5, 4), (56, 62, 52)),          # black cloth
         'sheen': ((34, 58, 28), (82, 128, 60)),        # green where the folds catch the light
         'boots': ((8, 10, 7), (66, 74, 54)),            # black
         'band': ((120, 112, 86), (224, 214, 180)),     # ivory cuffs and belt
         'belt': ((4, 5, 4), (44, 48, 40)),
         'scales': ((8, 15, 8), (74, 94, 60)),         # the forearms and the hands: black-green scales
         'armor': ((3, 3, 3), (50, 52, 48)),
         'hair': ((3, 3, 4), (52, 52, 60))}             # black
IVORY = np.array([226, 215, 180.0]); IVORY_D = np.array([128, 118, 90.0])
NAMES = ['none', 'metal', 'minor', 'major', 'skin', 'leather', 'armor', 'hair']


def colour_v2(cls, v):
    dark, light = np.array(COLV2[cls][0], float), np.array(COLV2[cls][1], float)
    return dark + (light - dark) * min(1.0, v / 0.95) ** 1.1


# frames picked one by one from the monk's casting cycles: (cycle, frame)
PLAN = {'SP': [(18, 0), (18, 2), (18, 4), (18, 6)] + [(18, 8)] * 20,
        'CA': [(18, 8), (18, 8), (0, 7), (0, 8), (9, 3), (9, 4), (9, 5), (9, 6), (9, 6), (9, 6), (9, 6), (9, 7), (9, 8), (9, 9)]}


def class_map(name, f):
    cls = load(name)[5]
    lut = np.array([NAMES.index(c[0]) if c[0] in NAMES else 0 for c in cls], np.uint8)
    return lut[f]


def dress(rgb, body, C, V, a, axes, d, lean=0, c=None):
    """recolours the body's own pixels (nothing pasted, so nothing clips):
    plain trousers under an ivory belt, scaled forearms and hands, bone ribs on the chest"""
    h, w = C.shape; yy, xx = np.mgrid[0:h, 0:w]
    hx, top, sx, sy, H = a[:5]
    is_ = lambda n: (C == NAMES.index(n)) & body
    sd, sl = np.array(COLV2['scales'][0], float), np.array(COLV2['scales'][1], float)
    sc = sd + (sl - sd) * np.clip(V / 0.95, 0, 1)[..., None] ** 1.1
    stand = lean == 0
    if stand:
        low = yy > top + 0.60 * H; hips = yy > top + 0.45 * H
        face = np.hypot(xx - hx, (yy - top - 4) * 0.9) < 6.5
    else:                                                      # along the leaning body, in feet from the tunic's middle
        ux, uy = P3.proj(axes[1])[:2]; s = ((xx - c[0]) * ux + (yy - c[1]) * uy) / (ux * ux + uy * uy + 1e-6)
        low = s < -1.15; hips = s < -0.55
        face = np.hypot(xx - hx, yy - top) < 5.5
    hand = is_('skin') & ~low & ~face
    near = cv2.dilate(hand.astype(np.uint8), np.ones((11, 11), np.uint8)) > 0
    lea = is_('leather') & ~low
    arm = hand | (lea & near & ~((abs(xx - sx) < 3.5) & (yy > top + 0.33 * H) & stand))
    rgb[arm] = sc[arm] / 255
    belt = lea & ~arm; bk = np.array(COLV2['minor'][0], float); bl = np.array(COLV2['minor'][1], float)
    rgb[belt] = (bk + (bl - bk) * np.clip(V[belt], 0, 1)[:, None]) / 255
    ramp = lambda n, m: (np.array(COLV2[n][0], float) + (np.array(COLV2[n][1], float) - np.array(COLV2[n][0], float)) * np.clip(V[m] / 0.95, 0, 1)[:, None] ** 1.1) / 255
    # the trousers: everything below the belt but the arms, in one cloth, its shading smoothed
    kilt = is_('minor') & hips
    leg = (kilt | (body & low)) & ~arm & ~face
    Vs = V.copy(); Vs[~leg] = 0; w_ = leg.astype(np.float32)
    Vs = cv2.blur(Vs.astype(np.float32), (3, 3)) / np.maximum(cv2.blur(w_, (3, 3)), 1e-3)
    def ramp(n, m):
        k0, k1 = np.array(COLV2[n][0], float), np.array(COLV2[n][1], float)
        return (k0 + (k1 - k0) * np.clip(0.45 * Vs[m] + 0.55 * V[m], 0, 1)[:, None]) / 255
    rgb[leg] = ramp('trousers', leg)
    bl_ = np.zeros_like(body); bl_[:, 1:] = body[:, :-1]      # a green seam down the lit edge of each leg
    seam = leg & ~bl_; rgb[seam] = ramp('sheen', seam) * 0.95
    if stand:                                                  # black boots under an ivory cuff
        shin = leg & (yy > top + 0.78 * H)                     # each foot apart: its own lowest pixels
        n_, lab, st, _ = cv2.connectedComponentsWithStats(shin.astype(np.uint8), connectivity=8)
        foot = np.zeros((h, w), np.float32)
        for k in range(1, n_):
            if st[k, 4] > 5: foot[lab == k] = st[k, 1] + st[k, 3]
        from_sole = foot - yy
        boot = shin & (((foot > 0) & (from_sole <= 4)) | (yy > top + 0.99 * H)); rgb[boot] = ramp('boots', boot)
        wide = cv2.morphologyEx((shin & ~boot).astype(np.uint8), cv2.MORPH_OPEN, np.ones((1, 6), np.uint8)) > 0   # kneeling: no cuff across the cloth
        band = shin & ~boot & ~wide & ~kilt & (cv2.dilate(boot.astype(np.uint8), np.ones((3, 1), np.uint8)) > 0); rgb[band] = ramp('band', band)
    if stand:                                                  # the belt: ivory, along the top of the trousers
        ab = np.zeros_like(body); ab[1:] = body[:-1]
        first = leg & (np.cumsum(leg, 0) == 1) & ab & (yy < top + 0.68 * H) & (yy > top + 0.44 * H)
        if H < 0.72 * 52: first &= abs(yy - np.median(yy[first]) if first.any() else yy * 0.0) < 3   # crouching: one line only
        rgb[first] = (IVORY_D + (IVORY - IVORY_D) * np.clip(0.25 + 0.6 * V[first], 0, 1)[:, None]) / 255
    R, U, F = axes
    if not stand:
        boot = leg & (s < -3.5); rgb[boot] = ramp('boots', boot)
    if (stand and float(P3.proj(F)[2]) > 0.15) or lean > 0.7:                 # the bone ribs
        Z = 8; m = np.zeros((h * Z, w * Z), np.uint8)
        def pt(r, u, f):
            x, y, _ = P3.proj(R * r + U * u + F * f); return (int((sx + x + 0.5) * Z), int((sy + y + 0.5) * Z))
        cv2.line(m, pt(0, 0.12, 0.30), pt(0, -0.95, 0.30), 255, 7)
        for k in range(3):
            for s in (-1, 1):
                pts = [pt(0, -0.22 - 0.30 * k, 0.30), pt(s * 0.24, -0.06 - 0.30 * k, 0.24), pt(s * 0.46, 0.06 - 0.30 * k, 0.05)]
                cv2.polylines(m, [np.array(pts, np.int32)], False, 255, 6)
        cov = cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
        torso = (is_('major') | is_('minor') | is_('armor')) & ((yy < top + 0.52 * H) if stand else ~hips)
        on = torso & (cov > 0.42)
        rgb[on] = (IVORY_D + (IVORY - IVORY_D) * np.clip((cov[on] - 0.42) * 2.6, 0, 1)[:, None]) / 255
    return rgb


def raw_frames(name, cycle, frame=None):
    """the frames of a sequence of the elf monk (CEMB1), in fixed colours: each
    as (index frame, gx, gy, its own palette, 0, skin mask)"""
    A_ = load(name)
    rev = cycle < 0; cycle = abs(cycle)
    fr, pal0, cyc, tr, skin_lut, cls = A_
    pal = np.zeros((256, 4), np.uint8); pal[0] = (0, 255, 0, 0); pal[1] = pal0[1]
    for i in range(2, 256):
        if i == tr: continue
        pal[i, :3] = np.clip(colour_v2(*cls[i]) if cls[i][0] in COLV2 else pal0[i, :3], 0, 255)
    out = []
    for k in (cyc[cycle] if frame is None else [cyc[cycle][frame]]):
        f, gx, gy = fr[k]
        f2 = f.copy(); f2[f == tr] = 0
        out.append((f2, gx, gy, pal, 0, skin_lut[f]))
    return out[::-1] if rev else out


def pose(act, u, n):
    """o: 0 folded, 0.3 half folded (at rest), 1 open; sweep: the wings turned
    forward (wing strike); swing / lift: the tail brought round and raised
    (tail strike); fx: the effects"""
    s2 = math.sin(2 * math.pi * u)
    P = dict(o=0.30, flap=0.0, sweep=0.0, glow=0, tail=(1.0, 0.1), swing=0.0, lift=0.0, em=0.0, sway=0.0, fx={})
    s1 = math.sin(2 * math.pi * u)
    k = math.sin(math.pi * u)
    if act == 'WK': P.update(o=0.20 + 0.05 * s2, flap=0.07 * s2, swing=0.28 * s1, sway=s1, tail=(2 * math.pi * u, 0.15))
    elif act == 'SD': P.update(o=0.30 + 0.02 * s2, tail=(1.0 + 0.6 * s1, 0.10))
    elif act == 'SC': P.update(o=0.42 + 0.04 * s2, flap=0.03 * s2, tail=(2 * math.pi * u + 0.5, 0.25))
    elif act == 'GH': P.update(o=0.30 - 0.26 * k, flap=-0.06 * k, tail=(1.0 + 0.8 * k, 0.3))   # the wings close
    elif act in ('A1', 'A5'):                                  # claws
        P.update(o=0.45 + 0.25 * k, flap=0.10 * k, tail=(1.0 + 3 * u, 0.4), fx={'slash': ((u - 0.35) / 0.40, 1 if act == 'A1' else -1)})
    elif act == 'A2':                                          # bite
        P.update(o=0.45 + 0.20 * k, tail=(1.0 + 3 * u, 0.3), fx={'bite': (u - 0.30) / 0.50})
    elif act == 'A3':                                          # tail: brought round and lashed forward
        sw = _strike(u, 0.25, 0.55, 0.85)
        P.update(o=0.40 + 0.15 * k, tail=(1.0 + 1.2 * sw, 0.2 - 0.6 * sw), swing=2.05 * sw - 0.5 * _strike(u, 0.02, 0.22, 0.24) * (1 - sw), lift=0.55 * sw, fx={'lash': (u - 0.28) / 0.45})
    elif act == 'A4':                                          # wings: opened, then beaten forward
        sw = _strike(u, 0.20, 0.55, 0.85)
        P.update(o=0.40 + 0.60 * min(1.0, u / 0.35) * (1 - max(0.0, u - 0.85) / 0.15 * 0.5), sweep=1.1 * sw, flap=-0.25 * sw, tail=(1.0 + 2 * u, 0.3))
    elif act == 'SP':                                          # arms spread and still, wings open, the throat fills
        up = P3._smooth(u / 0.22); w = math.sin(2 * math.pi * 3 * u)
        P.update(o=0.35 + 0.65 * up, flap=0.03 * w * up, em=min(1.0, 0.06 + 0.94 * u / 0.85) + 0.05 * w * up, glow=(0.3 + 0.3 * w) * up, tail=(1.0 + 0.6 * s1, 0.15),
                 fx={'throat': P3._smooth((u - 0.10) / 0.75), 't': u})
    elif act == 'CA':                                          # wings fold, arms thrust forward, he breathes: nothing drawn
        cl = P3._smooth((u - 0.06) / 0.44)
        P.update(o=1.0 - 0.92 * cl + 0.22 * P3._smooth((u - 0.80) / 0.20), em=1 - P3._smooth((u - 0.06) / 0.48), tail=(1.0 + u, 0.15), lift=0.15 * cl,
                 fx={'throat': 1 - P3._smooth((u - 0.30) / 0.30), 't': u} if u < 0.6 else {})
    return P


def _strike(u, a, b, c):
    """0 before a, up to 1 at b, held, back to 0 after c"""
    if u < a: return 0.0
    if u < b: return P3._smooth((u - a) / (b - a))
    if u < c: return 1.0
    return 1.0 - P3._smooth((u - c) / (1 - c))


def flame_size(act, u):
    if act == 'SP': return 0.8 + 0.15 * math.sin(2 * math.pi * 4 * u)
    if act == 'CA': return 1.2 * (1 - u) ** 0.7
    if act == 'A4': return 0.9 * max(0.0, 1 - u / 0.55)
    return 0.0


def over(dst, src):
    sa = src[..., 3:]
    rgb = src[..., :3] * sa + dst[..., :3] * dst[..., 3:] * (1 - sa)
    al = sa + dst[..., 3:] * (1 - sa)
    return np.concatenate([np.where(al > 1e-4, rgb / np.maximum(al, 1e-4), 0), al], -1)


# how far he leans back, frame by frame (0 standing, 1 on his back): the same in every direction
_DE = [0] * 13 + [0.25, 0.60, 0.90, 1, 1, 1]
_SL = [0] * 4 + [0.20, 0.50, 0.50, 0.55, 0.75] + [1] * 6
LEAN = {'DE': _DE, 'SL': _SL, 'GU': _SL[::-1], 'TW': [1] * 6}


def anchors(name, f, gx, gy, d, lean):
    """head top (or head centre when leaning), chest, hips on the frame, body
    height, and the body axes; from the hair, the tunic and the kilt"""
    body = (f != 0) & (f != 1); C = class_map(name, f)
    ys, xs = np.nonzero(body); is_ = lambda n: (C == NAMES.index(n)) & body
    R, U, F = P3.facing_axes(d)
    yt, xt = np.nonzero(is_('major'))
    if len(yt) < 6: yt, xt = ys, xs
    if lean > 0:                                               # everything along the leaning body, from the tunic
        t = lean * math.pi / 2; U, F = U * math.cos(t) - F * math.sin(t), F * math.cos(t) + U * math.sin(t)
        c = np.array([np.median(xt), np.median(yt)]); at = lambda k: c + np.array(P3.proj(U * k)[:2])
        head = at(1.65); yh, xh = np.nonzero(is_('hair'))
        if len(yh) >= 4:
            hc = np.array([np.median(xh), np.median(yh)])
            if np.linalg.norm(hc - head) < 11: head = 0.35 * head + 0.65 * hc
        return dict(head=head, chest=at(0.65), hip=at(-0.80), c=c, H=52.0, top=head[1] - 4, axes=(R, U, F))
    H0 = max(10, gy - ys.min()); top = ys.min(); hx = xs[ys <= top + 0.10 * H0].mean()
    yh, xh = np.nonzero(is_('hair'))
    if len(yh) > 4:
        t0 = np.sort(yh)[min(2, len(yh) - 1)]; xm = np.median(xh[yh <= t0 + 4])
        yb, xb = np.nonzero(is_('hair') | is_('skin')); k = (yb >= t0) & (yb <= t0 + 6) & (abs(xb - xm) < 5)
        hx, top = xb[k].mean(), t0
    elif len(yt) > 5: hx, top = np.median(xt), max(ys.min(), np.median(yt) - 18)   # the head thrown back: no hair in sight
    H = max(10, gy - top)
    k = (yt >= top + 0.15 * H) & (yt <= top + 0.40 * H); sx = np.median(xt[k]) if k.sum() > 5 else np.median(xt)
    yk, xk = np.nonzero(is_('minor')); k = yk > top + 0.45 * H
    hip = (xk[k].mean(), np.percentile(yk[k], 30)) if k.sum() > 5 else (xs.mean(), top + 0.52 * H)
    return dict(head=np.array([hx, top], float), chest=np.array([sx, top + 0.22 * H]), hip=np.array(hip, float), H=H, top=top, c=None, axes=(R, U, F))


def sequence(act, name, cycle, d, carry=None):
    """RGBA frames (float, CW x CH, feet at FX, FY) and their shadow masks"""
    if act in PLAN: raws = [raw_frames(name, c + d, k)[0] for c, k in PLAN[act]]
    else: raws = raw_frames(name, cycle + (d if cycle >= 0 else -d))
    n = len(raws); lean = LEAN.get(act, [0] * n); out = []
    anc = [anchors(name, f, gx, gy, d, lean[i]) for i, (f, gx, gy, pal, tr, sk) in enumerate(raws)]
    for a, (f, gx, gy, pal, tr, sk) in zip(anc, raws):         # to the canvas
        for k in ('head', 'chest', 'hip'): a[k] = a[k] + np.array([FX - gx, FY - gy])
    if act not in LEAN and act != 'CA' and n > 2:              # steadier anchors: smoothed over the frames
        loop = act in ('WK', 'SD', 'SC', 'SP')
        for key in ('head', 'chest', 'hip'):
            v = np.array([a[key] for a in anc])
            for i in range(n):
                if loop: anc[i][key] = (v[(i - 2) % n] + 2 * v[(i - 1) % n] + 3 * v[i] + 2 * v[(i + 1) % n] + v[(i + 2) % n]) / 9
                elif 0 < i < n - 1: anc[i][key] = (v[i - 1] + 2 * v[i] + v[i + 1]) / 4
    for i, (f, gx, gy, pal, tr, skinm) in enumerate(raws):
        u = i / max(1, n); A = anc[i]; ln = lean[i]; R, U, F = A['axes']
        p = pose(act, u, n)
        fr = dict(o=p['o'], flap=p['flap'], glow=p['glow'], sweep=p['sweep'], tail_lift=p['lift'], fx=p['fx'], em=p['em'],
                  shoulder=tuple(A['chest']), axes=(R, U, F), horns=True, lean=ln)
        near = 1 if (R[1] * 0.32) < 0 else -1                  # the wing nearer the camera (south)
        off = np.array(P3.proj(U * -2.0)[:2])                  # the tail grows from the hips
        fr['tail_base'] = tuple(A['hip'] - off)
        if ln > 0:                                             # leaning back or down: the wings spread on the ground under him
            hb = A['head'] - np.array(P3.proj(U * -0.20)[:2])
            wl = ln if d <= 4 else (0.2 * ln if ln < 0.7 else 1.0)   # seen from behind, the wings are never edge-on
            tw = wl * math.pi / 2; _, U0, F0 = P3.facing_axes(d); WX = (R, U0 * math.cos(tw) - F0 * math.sin(tw), F0 * math.cos(tw) + U0 * math.sin(tw))
            fr.update(o=p['o'] * (1 - ln) + 0.72 * ln, flap=0.0, head=(hb[0], hb[1] - 2.5), waxes=WX, near_side=near, tail_swing=0.0,
                      wings_side=-1 if d <= 4 or ln > 0.5 else 1, flat=True, ground_z=0.35 + 3.8 * math.cos(ln * math.pi / 2),
                      tail=(1.0, 0.2, -4.2), tail_side=-1 if ln > 0.5 else 0, tail_out=near)
        else:
            wsx = {} if d in (0, 8) else {near: P3.facing_axes(P3.wing_d(d, 0.6)), -near: P3.facing_axes(P3.wing_d(d, 0.35))}
            fr.update(waxes_side=wsx, near_side=near, waxes=P3.facing_axes(P3.wing_d(d)), head=tuple(A['head']), wings_side=-1 if d <= 4 else 1,
                      tail_swing=(p['swing'] if act == 'A3' else 0.0) * near + (p['swing'] if act != 'A3' else 0.0) + {0: 0.75, 1: 0.35, 7: 0.25, 8: 0.35}.get(d, 0.0) * near,
                      tail=(p['tail'][0], p['tail'][1], -(FY - A['hip'][1] + 17.7) / P3.PXF / 0.92), tail_k={0: 0.8, 1: 0.8, 2: 0.9}.get(d, 1.0))   # seen from the front, the tail stays behind the legs
        if not WINGS: fr['no_wings'] = True
        if not TAIL: fr['tail'] = None
        L = P3.Layers(CW, CH); P3.draw(L, fr)
        back, front = L.render('back'), L.render('front')
        ox, oy = FX - gx, FY - gy; h, w = f.shape
        mask = (f != tr) & (f != 1)
        VL = np.array([c[1] for c in load(name)[5]], np.float32)
        rgb = dress(pal[f][..., :3].astype(np.float32) / 255, mask, class_map(name, f), VL[f],
                    (A['head'][0] - ox, A['head'][1] - oy, A['chest'][0] - ox, A['chest'][1] - oy, A['H']), (R, U, F), d, ln, A['c'])
        bd = np.zeros((CH, CW, 4), np.float32); shadow = np.zeros((CH, CW), bool)
        bd[oy:oy + h, ox:ox + w, :3] = rgb; bd[oy:oy + h, ox:ox + w, 3] = mask; shadow[oy:oy + h, ox:ox + w] = (f == 1)
        img = over(over(over(np.zeros((CH, CW, 4), np.float32), back), bd), front)
        out.append((img, shadow & (img[..., 3] < 0.5)))
    return out


def build(acts, d_list=range(9)):
    seqs = {}
    for d in d_list:
        carry = {}
        for act, name, cyc in acts:
            seqs[(act, d)] = sequence(act, name, cyc, d, carry)
    return seqs


def write_bams(out, resref='NYSN'):
    """G1 (8 actions x 9 directions = 72 cycles), G2 (7 x 9 = 63)"""
    import cbam
    sizes = {}
    for tag, acts in (('G1', G1), ('G2', G2)):
        frames, cycles = [], []
        for act, name, cyc in acts:
            for d in range(9):
                seq = sequence(act, name, cyc, d)
                idx = []
                for img, sh in seq:
                    idx.append(len(frames)); frames.append((img, sh, FX, FY))
                cycles.append(idx)
        sizes[tag] = cbam.write(os.path.join(out, f'{resref}{tag}.bam'.lower()), frames, cycles)
        print(tag, len(frames), len(cycles), sizes[tag], flush=True)
    return sizes


if __name__ == '__main__':
    write_bams(sys.argv[1], *sys.argv[2:3])                    # build_v4.py <out> [resref]: NYSN, NYS1 (bare), NYS2 (nowings)
