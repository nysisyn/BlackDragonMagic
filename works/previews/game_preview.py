"""Previews made of the spells' own frames (2026-12-22), on a ground with the
creatures at about their size in the game: what the BAMs give, composited
as the engine does (palette alpha: over; blended: added; the black layers:
darkening). Usage: game_preview.py flight|blossom|wither out.gif"""
import math, os, sys
import numpy as np, cv2, cairocffi as cairo
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); WK = os.path.join(HERE, '..')
for d in ('dream_flight', 'emerald_blossom', 'wither_bloom', 'dream_breath'): sys.path.insert(0, os.path.join(WK, d))

W, H, FPS = 820, 480, 15
rng = np.random.default_rng(3)


def ground():
    g = np.zeros((H, W, 3), np.float32)
    n = rng.normal(0, 1, (H // 8, W // 8)).astype(np.float32)
    n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.5), (W, H), interpolation=cv2.INTER_CUBIC)
    base = np.array([0.17, 0.16, 0.12], np.float32)
    g[:] = base + 0.035 * n[..., None] * np.array([1, 1, 0.8])
    for _ in range(50):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        cv2.ellipse(g, (int(x), int(y)), (int(rng.uniform(3, 9)), int(rng.uniform(2, 5))), 0, 0, 360,
                    tuple(float(c) for c in base * rng.uniform(0.6, 1.4)), -1, cv2.LINE_AA)
    return g


BLUE = ((0.4, 0.6, 1.0), (0.22, 0.28, 0.45)); RED = ((1.0, 0.3, 0.25), (0.45, 0.16, 0.12))
GREEN = ((0.3, 1.0, 0.45), (0.20, 0.24, 0.18))


def people(img, folks):
    """folks: [(x, y, (ring, cloak), alpha)] drawn over img (float RGB)."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    for fk in sorted(folks, key=lambda q: q[1]):
        x, y, (ring, cloak), a = fk[:4]; lying = len(fk) > 4 and fk[4]
        if a <= 0: continue
        c.save(); c.translate(x, y); c.scale(1.5, 1.5)
        if lying:                                     # asleep: lying on the ground
            c.save(); c.scale(1, 0.72); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
            c.set_source_rgba(*ring, 0.9 * a); c.set_line_width(2.0); c.stroke()
            c.save(); c.translate(-4, -2); c.rotate(-1.35); c.scale(1, 0.85)
            c.move_to(-8, 0); c.curve_to(-9, -20, -6, -30, 0, -32); c.curve_to(6, -30, 9, -20, 8, 0); c.close_path()
            c.set_source_rgba(*cloak, a); c.fill()
            c.arc(0, -36, 6, 0, 2 * math.pi); c.set_source_rgba(*[min(1, q * 1.4) for q in cloak], a); c.fill()
            c.restore(); c.restore(); continue
        c.save(); c.scale(1, 0.72); c.arc(0, 0, 15, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*ring, 0.9 * a); c.set_line_width(2.0); c.stroke()
        c.move_to(-8, 0); c.curve_to(-9, -20, -6, -30, 0, -32); c.curve_to(6, -30, 9, -20, 8, 0); c.close_path()
        c.set_source_rgba(*cloak, a); c.fill()
        c.arc(0, -36, 6, 0, 2 * math.pi); c.set_source_rgba(*[min(1, q * 1.4) for q in cloak], a); c.fill()
        c.restore()
    s.flush()
    l = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255
    return img * (1 - l[..., 3:]) + l[..., :3]


def caption(img, t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.select_font_face('Sans', cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD); c.set_font_size(26)
    c.move_to(24, 40); c.text_path(t)
    c.set_source_rgba(0, 0, 0, 0.9); c.set_line_width(4); c.stroke_preserve(); c.set_source_rgba(1, 1, 0.9, 1); c.fill(); s.flush()
    l = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255
    return img * (1 - l[..., 3:]) + l[..., :3]


def text(img, x, y, t, a):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.select_font_face('Sans', cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(22)
    c.move_to(x - 16, y); c.text_path(t)
    c.set_source_rgba(0.1, 0.25, 0.12, a); c.set_line_width(3); c.stroke_preserve()
    c.set_source_rgba(0.75, 1.0, 0.8, a); c.fill(); s.flush()
    l = np.ndarray((H, W, 4), np.uint8, s.get_data())[..., [2, 1, 0, 3]].astype(np.float32) / 255
    return img * (1 - l[..., 3:]) + l[..., :3]


def _place(img, layer, x, y, gx, gy, mode):
    h, w = layer.shape[:2]; x0, y0 = int(round(x - gx)), int(round(y - gy))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xa >= xb or ya >= yb: return img
    L = layer[ya - y0:yb - y0, xa - x0:xb - x0]; R_ = img[ya:yb, xa:xb]
    if mode == 'add':
        R_ += L[..., :3]
    elif mode == 'over':                         # straight RGBA
        R_[:] = R_ * (1 - L[..., 3:]) + L[..., :3] * L[..., 3:]
    elif mode == 'dark':                         # an alpha that darkens
        R_ *= 1 - L[..., 3:]
    return img


def pil2f(im): return np.asarray(im, np.float32) / 255


def save(frames, out):
    frames = [Image.fromarray((np.clip(f, 0, 1) * 255).astype(np.uint8)) for f in frames]
    frames += [frames[-1]] * 6
    pal = frames[len(frames) // 2].quantize(colors=255, method=Image.Quantize.MEDIANCUT)
    q = [f.quantize(palette=pal, dither=Image.Dither.NONE) for f in frames]
    q[0].save(out, save_all=True, append_images=q[1:], duration=int(1000 / FPS), loop=0, optimize=False)


def flight(out):
    import df_render as D
    START, END = np.array([150.0, 380.0]), np.array([640.0, 170.0])
    v = (END - START) / np.linalg.norm(END - START); n = np.array([-v[1], v[0]])
    allies = [START + (END - START) * t + n * o for t, o in ((0.3, 26), (0.52, -30), (0.75, 20))]
    enemy = START + (END - START) * 0.6 + n * 110
    ang = math.degrees(math.atan2(-(v[0] / 16), v[1] / 12)) % 360   # the IE direction of the flight
    dirn = int(round(ang / 22.5)) % 16
    cyc = dirn if dirn <= 8 else 16 - dirn; flip = dirn > 8
    W_, H_, GX, GY, dfr = D.dragon_glow(cyc)
    dfr = [f[:, ::-1] if flip else f for f in dfr]
    if flip: GX = W_ - GX
    _, _, xg, yg, xf = D.dissolve(); _, _, rg, ryg, rf = D.reform(); _, _, mg, myg, mf = D.motes()
    xf = [pil2f(f) for f in xf]; rf = [pil2f(f) for f in rf]; mf = [pil2f(f) for f in mf]
    T0, FLY = 4, 34                                   # the flight: 34 frames (2.3 s), slower than before
    TP = T0 + 30                                      # teleported 2 s after the casting
    BG = ground(); frames = []
    hit = [int(T0 + FLY * np.dot(a - START, END - START) / np.dot(END - START, END - START)) for a in allies]
    for f in range(T0 + 80):
        img = BG.copy()
        nysi_at = START if f < TP else END
        nysi_a = 1.0 if f < T0 else (0.0 if f < T0 + 45 else min(1, (f - T0 - 45) / 4))  # visible again at 3 s
        folks = [(a[0], a[1], BLUE, 1) for a in allies] + [(enemy[0], enemy[1], RED, 1), (nysi_at[0], nysi_at[1], GREEN, nysi_a)]
        img = people(img, folks)
        if T0 <= f < T0 + len(xf): img = _place(img, xf[f - T0], START[0], START[1], xg, yg, 'over')
        if TP <= f < TP + len(rf): img = _place(img, rf[f - TP], END[0], END[1], rg, ryg, 'over')
        u = (f - T0) / FLY
        if 0 <= u <= 1:
            p = START + (END - START) * u
            img = _place(img, dfr[f % 12], p[0], p[1], GX, GY, 'add')
        for a, h in zip(allies + [END], hit + [TP]):
            t = f - h
            if 0 <= t < 24:
                img = text(img, a[0], a[1] - 70 - t, '+%d' % (7 + (int(a[0]) % 5)), min(1, (24 - t) / 8))
            if t >= 8:
                img = _place(img, mf[(t - 8) % len(mf)], a[0], a[1], mg, myg, 'over')
        frames.append(img)
    save(frames, out)


def blossom(out):
    import eb_render as E
    CASTER, SPOT = np.array([110.0, 400.0]), np.array([480.0, 240.0]); R = E.R
    at = lambda a, r: SPOT + np.array([math.cos(a) * r, math.sin(a) * r * 0.75])
    allies = [at(2.9, 140), at(-0.3, 150), at(4.2, 110), at(1.9, 80)]
    enemy = at(0.8, 120); far = at(5.5, 230)
    _, _, fg, fgy, ff = E.flower(); ff = [pil2f(f) for f in ff]
    _, _, wg, wgy, wf = E.wave(); wf = [pil2f(f) for f in wf]
    _, _, sg, sgy, sf = E.seed_glow()
    T0, SEEDT = 4, 7; LAND = T0 + SEEDT; HEAL = T0 + 30
    BG = ground(); frames = []
    for f in range(LAND + len(ff) + 4):
        img = BG.copy()
        img = people(img, [(a[0], a[1], BLUE, 1) for a in allies] + [(enemy[0], enemy[1], RED, 1), (far[0], far[1], BLUE, 1), (CASTER[0], CASTER[1], GREEN, 1)])
        if LAND <= f < LAND + len(ff): img = _place(img, ff[f - LAND], SPOT[0], SPOT[1], fg, fgy, 'over')
        if T0 <= f < LAND:
            u = (f - T0) / SEEDT; p = CASTER + (SPOT - CASTER) * u - np.array([0, 40])
            img = _place(img, sf[f % len(sf)], p[0], p[1], sg, sgy, 'add')
        if HEAL <= f < HEAL + len(wf): img = _place(img, wf[f - HEAL], SPOT[0], SPOT[1], wg, wgy, 'over')
        for a in allies:
            t = f - HEAL - 2
            if 0 <= t < 24: img = text(img, a[0], a[1] - 70 - t, '+%d' % (3 + int(a[0]) % 6), min(1, (24 - t) / 8))
        frames.append(img)
    save(frames, out)


def wither(out):
    import wb_render as B
    CASTER, ALLY = np.array([130.0, 390.0]), np.array([470.0, 240.0])
    at = lambda a, r: ALLY + np.array([math.cos(a) * r, math.sin(a) * r * 0.75])
    enemies = [at(0.4, 62), at(3.6, 70)]; other = at(2.0, 55)
    ik, ig, icx, icy = B.implosion(); fk, fg, fcx, fcy = B.flower(); wk, wg, wcx, wcy = B.wither()
    T0 = 6; BG = ground(); frames = []
    for f in range(T0 + len(fg) + 4):
        img = BG.copy()
        img = people(img, [(ALLY[0], ALLY[1], BLUE, 1), (other[0], other[1], BLUE, 1), (CASTER[0], CASTER[1], GREEN, 1)] +
                     [(e[0], e[1], RED, 1) for e in enemies])
        t = f - T0
        if 0 <= t < len(ig): img = _place(img, ig[t], ALLY[0], ALLY[1], icx, icy, 'add')
        if 0 <= t < len(fg):
            img = _place(img, fk[t], ALLY[0], ALLY[1], fcx, fcy, 'dark'); img = _place(img, fg[t], ALLY[0], ALLY[1], fcx, fcy, 'add')
        for e in enemies:
            if 0 <= t < len(wg):
                img = _place(img, wk[t], e[0], e[1], wcx, wcy, 'dark'); img = _place(img, wg[t], e[0], e[1], wcx, wcy, 'add')
        frames.append(img)
    save(frames, out)


def breath(out):
    """Dream Breath (2026-12-22 proposal): its cone at 256 (30 ft. by the
    game's scale); enemies in it fall asleep 2 rounds unless they save (one
    does), allies and Nysi healed a little."""
    import dream_cone as C, sleep_render as SR
    C.LEN = 16.0                                           # 256 px at 16 px a foot
    k, g, cx, cy = C.render_layers(6)                      # north-west, mirrored: north-east
    k = [f[:, ::-1] for f in k]; g = [f[:, ::-1] for f in g]; cx = k[0].shape[1] - cx
    hf, hx, hy = C.heal_frames(); sf, sx, sy = SR.sleep_frames()
    NY = np.array([170.0, 390.0]); v = np.array([0.8, -0.6]); n = np.array([0.6, 0.8])
    allies = [NY + v * 120 + n * 25, NY + v * 215 - n * 40]
    enemies = [NY + v * 160 - n * 20, NY + v * 235 + n * 45, NY + v * 190 + n * 5]
    saves = [False, False, True]
    outside = NY + v * 200 + n * 170
    T0 = 4; BG = ground(); frames = []
    reach = lambda p: T0 + int(4 + 12 * np.dot(p - NY, v) / 256)
    for f in range(T0 + 100):
        img = BG.copy()
        folks = [(NY[0], NY[1], GREEN, 1), (outside[0], outside[1], RED, 1)] + [(a[0], a[1], BLUE, 1) for a in allies]
        for e, sv in zip(enemies, saves):
            folks.append((e[0], e[1], RED, 1, (not sv) and f >= reach(e)))
        img = people(img, folks)
        t = f - T0
        if 0 <= t < len(g):
            img = _place(img, np.dstack([np.zeros(k[t].shape[:2] + (3,), np.float32), k[t][..., 3:]]), NY[0], NY[1], cx, cy, 'dark')
            img = _place(img, g[t], NY[0], NY[1], cx, cy, 'add')
        for e, sv in zip(enemies, saves):
            ts = f - reach(e)
            if ts >= 0 and not sv: img = _place(img, sf[ts % len(sf)], e[0], e[1], sx, sy, 'add')
            if 0 <= ts < 20 and sv: img = text(img, e[0], e[1] - 75 - ts, 'Résiste', min(1, (20 - ts) / 6))
        for a in allies + [NY]:
            ts = f - (reach(a) if a is not NY else T0 + 2)
            if 0 <= ts < len(hf): img = _place(img, hf[ts], a[0], a[1], hx, hy, 'add')
            if 0 <= ts < 24: img = text(img, a[0], a[1] - 75 - ts, '+%d' % (4 + int(a[0]) % 3), min(1, (24 - ts) / 8))
        frames.append(img)
    save(frames, out)


def blossom2(out):
    """Emerald Blossom (2026-12-22 proposal): the flower stays 1 turn, a wave
    of regeneration every round (+2 to the allies in its 20 ft.); shown: the
    growth, 2 rounds, then its end 10 rounds later."""
    import eb_render as E
    CASTER, SPOT = np.array([110.0, 400.0]), np.array([480.0, 240.0])
    at = lambda a, r: SPOT + np.array([math.cos(a) * r, math.sin(a) * r * 0.75])
    allies = [at(2.9, 140), at(-0.3, 150), at(4.2, 110), at(1.9, 80)]
    enemy = at(0.8, 120); far = at(5.5, 230)
    _, _, gg, ggy, gf = E.grow(); gf = [pil2f(f) for f in gf]
    _, _, ig, igy, idf = E.idle(); idf = [pil2f(f) for f in idf]
    _, _, fg, fgy, ff = E.fade(); ff = [pil2f(f) for f in ff]
    _, _, sg, sgy, sf = E.seed_glow()
    T0, SEEDT = 4, 7; LAND = T0 + SEEDT; OPEN = LAND + len(gf); ROUNDS = 2
    END = OPEN + ROUNDS * len(idf)
    BG = ground(); frames = []
    for f in range(END + len(ff) + 6):
        img = BG.copy()
        img = people(img, [(a[0], a[1], BLUE, 1) for a in allies] + [(enemy[0], enemy[1], RED, 1), (far[0], far[1], BLUE, 1), (CASTER[0], CASTER[1], GREEN, 1)])
        if T0 <= f < LAND:
            u = (f - T0) / SEEDT; p = CASTER + (SPOT - CASTER) * u - np.array([0, 40])
            img = _place(img, sf[f % len(sf)], p[0], p[1], sg, sgy, 'add')
        if LAND <= f < OPEN: img = _place(img, gf[f - LAND], SPOT[0], SPOT[1], gg, ggy, 'over')
        if OPEN <= f < END:
            t = (f - OPEN) % len(idf)
            img = _place(img, idf[t], SPOT[0], SPOT[1], ig, igy, 'over')
            for a in allies:
                if 3 <= t < 27: img = text(img, a[0], a[1] - 70 - (t - 3), '+2', min(1, (27 - t) / 8))
            img = caption(img, 'Round %d / 10' % ((f - OPEN) // len(idf) + 1))
        if END <= f < END + len(ff):
            img = _place(img, ff[f - END], SPOT[0], SPOT[1], fg, fgy, 'over')
        if f >= END: img = caption(img, '... 10 rounds plus tard : la fleur se fane')
        frames.append(img)
    save(frames, out)


if __name__ == '__main__':
    {'flight': flight, 'blossom': blossom, 'wither': wither, 'breath': breath, 'blossom2': blossom2}[sys.argv[1]](sys.argv[2])
    print('ok')
