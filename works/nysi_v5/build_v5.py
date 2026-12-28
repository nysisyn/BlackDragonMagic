"""Nysi V5 (2026-12-28): a model of his own in three dimensions (model.py), its
own moves (motion.py), drawn large by render.c then brought to the game's size.
No game art. Same actions, cycles and counts as the V4 (type 7000).
build_v5.py <out> [resref]; NYSI_VARIANT as the V4; NYSI_PX: pixels a foot."""
import math, os, sys
import numpy as np, cv2, cairocffi as cairo
import model as M, motion, post
P3 = M.P3; PX = float(os.environ.get('NYSI_PX', 11)); K = PX / 12; CW, CH, FX, FY = int(310 * K), int(300 * K), int(155 * K), int(190 * K); SS = 5
VARIANT = os.environ.get('NYSI_VARIANT', 'full'); WINGS = VARIANT == 'full'; TAIL = VARIANT in ('full', 'nowings')
COUNT = dict(WK=10, SC=12, SD=12, GH=6, DE=19, TW=6, SL=15, GU=15, A1=14, A2=14, A3=14, A4=14, A5=14, SP=24, CA=14)
G1 = ['WK', 'SC', 'SD', 'GH', 'DE', 'TW', 'SL', 'GU']; G2 = ['A1', 'A2', 'A3', 'A4', 'A5', 'SP', 'CA']; LOOP = ('WK', 'SC', 'SD')
ACID = (.45, 1., .25); PALE = (.86, 1., .72)


def scr(p, k=1): return (FX + p[0] * PX, FY - (.92 * p[2] + .70 * p[1]) * PX)


def near_of(d): return 1 if P3.facing_axes(d)[0][1] < 0 else -1


def get(act, u, d):
    a = act if (WINGS or act != 'A4') else 'A2'; a = a if (TAIL or a != 'A3') else 'A5'; p = motion.pose(a, u, near_of(d)); p = dict(p); p['tail_out'] = near_of(d)
    if p['lift'] < .02: p['swing'] += {0: .75, 1: .35, 7: .25, 8: .35}.get(d, 0.) * near_of(d) * (1 - p['lean'])
    return p


def fig(act, u, d):
    p = get(act, u, d); F, pts = M.figure(p, d, WINGS, TAIL); return p, F, pts


def shadow(F):
    """what he throws on the ground, by a high light from the north-west"""
    m = np.zeros((CH * 2, CW * 2), np.uint8); g = lambda q: (q[0] + .12 * q[2], q[1] - .22 * q[2], 0)
    for q in F.p:
        if max(q[8], q[9]) < .05: continue
        a, b = (np.array(scr(g(q[i:i + 3]))) * 2 for i in (2, 5)); cv2.line(m, tuple(int(x) for x in a), tuple(int(x) for x in b), 255, max(1, int(max(q[8], q[9]) * 1.7 * PX * 2 * .85)))
    for t in F.t:
        v = np.stack([t[:, 0:3], t[:, 9:12], t[:, 18:21]], 1); x = FX + (v[..., 0] + .12 * v[..., 2]) * PX; y = FY - .70 * (v[..., 1] - .22 * v[..., 2]) * PX
        for a in np.round(np.stack([x, y], -1) * 2).astype(np.int32): cv2.fillConvexPoly(m, a, 255)
    return cv2.resize(m, (CW, CH), interpolation=cv2.INTER_AREA) > 110


def effects(act, u, d, p, pts, img):
    fx = p['fx']
    if not fx: return img
    Z = 4; sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, CW * Z, CH * Z); cx = cairo.Context(sf); cx.scale(Z, Z); cx.set_line_cap(cairo.LINE_CAP_ROUND); front = pts['G'].v(0, 0, 1)[1] < .35
    def trail(L, w, a):
        L = [scr(q) for q in L]
        for lay, ww, col in ((0, 1.7, ACID), (1, .8, PALE)):
            for i in range(len(L) - 1):
                t = (i + 1) / (len(L) - 1); cx.set_source_rgba(*col, a * t ** .8 * (.95 if lay else .8)); cx.set_line_width(max(.25, w * ww * t)); cx.move_to(*L[i]); cx.line_to(*L[i + 1]); cx.stroke()
    if 'claw' in fx:
        s = fx['claw']; T = [fig(act, max(.34, u - q), d)[2]['claws', s] for q in np.linspace(.20, 0, 12)]; a = 1. if u < .62 else max(0, 1 - (u - .62) / .18)
        m = [np.mean(t, axis=0) for t in T]
        for j in range(4): trail([c + (t[j] - c) * 2.1 for t, c in zip(T, m)], .62 * K, a)
    if 'lash' in fx:
        T = [fig(act, max(.26, u - q), d)[2]['tail'] for q in np.linspace(.15, 0, 12)]; a = 1. if u < .54 else max(0, 1 - (u - .54) / .20)
        trail([t[-1] for t in T], 1.7 * K, a); trail([t[-4] for t in T], .8 * K, a * .8)
    if 'bite' in fx and 0 < fx['bite'] < 1:
        t = fx['bite']; H = pts['head']; cl = motion.sm(t / .5); a = math.sin(math.pi * t) ** .5; gap = .70 * (1 - cl) + .06
        if front:
            for up in (1, -1):
                for k in range(5):
                    x = (k - 2) * .20; b = H(x, -.16 + up * (gap + .20 - .05 * abs(k - 2)), .52 - .05 * abs(k - 2)); e = H(x * .9, -.16 + up * (gap - .10 - .04 * (abs(k - 2) == 1)), .56); b, e = scr(b), scr(e); n = (1.25 if abs(k - 2) == 1 else .95) * K
                    for col, m in (((.12, .30, .08), 1.7), ((.97, .96, .86), 1.)): cx.move_to(b[0] - n * m, b[1]); cx.line_to(b[0] + n * m, b[1]); cx.line_to(*e); cx.close_path(); cx.set_source_rgba(*col, a); cx.fill()
    if 'throat' in fx and fx['throat'] > .02:
        c = fx['throat']; H = pts['head']; q = scr(H(0, -.56, .20)); 
        if pts['G'].v(0, 0, 1)[1] < .55:
            r = (1.8 + 2.7 * c) * K; g = cairo.RadialGradient(*q, 0, *q, r)
            for o, col, al in ((0, PALE, 1.), (.30, ACID, .90), (.62, ACID, .55), (1, ACID, 0)): g.add_color_stop_rgba(o, *col, al * (.35 + .65 * c))
            cx.set_source(g); cx.arc(*q, r, 0, 7); cx.fill()
            for k in range(int(9 * c)):                                  # sparks drawn in, rising to the mouth
                ph = (k * .618 + fx['t'] * 3.) % 1.; an = k * 2.399; R = (9 * (1 - ph) + 1) * K; x, y = q[0] + math.cos(an + ph) * R, q[1] + math.sin(an + ph) * R * .8; cx.set_source_rgba(*PALE, min(1, 1.6 * ph)); cx.arc(x, y, (.35 + .45 * ph) * K, 0, 7); cx.fill()
    a = np.frombuffer(sf.get_data(), np.uint8).reshape(CH * Z, CW * Z, 4).astype(np.float32) / 255; a = cv2.resize(a, (CW, CH), interpolation=cv2.INTER_AREA); al = a[..., 3:]; rgb = a[..., [2, 1, 0]]
    if 'claw' in fx or 'lash' in fx:                                     # behind him when he strikes away from us
        if d >= 5:
            A_ = img[..., 3:]; ra = A_ + al * (1 - A_); return np.concatenate([np.where(ra > 1e-4, (img[..., :3] * A_ + rgb * (1 - A_)) / np.maximum(ra, 1e-4), 0), ra], -1).astype(np.float32)
    ra = al + img[..., 3:] * (1 - al); out = np.where(ra > 1e-4, (rgb + img[..., :3] * img[..., 3:] * (1 - al)) / np.maximum(ra, 1e-4), 0); return np.concatenate([out, ra], -1).astype(np.float32)


def frame(act, d, k, S=SS):
    n = COUNT[act]; u = k / n if act in LOOP else k / max(1, n - 1)
    if act == 'TW': u = 0.
    if act == 'SP': u = k / n
    p, F, pts = fig(act, u, d); o = M.render(F, CW, CH, FX, FY, PX, S, max(0., min(1.05, p['em']))); img = effects(act, u, d, p, pts, post.finish(o)); sh = shadow(F) & (img[..., 3] < .5)
    return img, sh


def job(a): return frame(*a)


def write(out, resref='NYSN'):
    import cbam, multiprocessing as mp
    with mp.get_context('fork').Pool(2) as pool:
        for tag, acts in (('G1', G1), ('G2', G2)):
            jobs = [(a, d, k) for a in acts for d in range(9) for k in range(COUNT[a])]; R = pool.map(job, jobs, chunksize=6); fr = [(i, s, FX, FY) for i, s in R]; cyc, z = [], 0
            for a in acts:
                for d in range(9): cyc.append(list(range(z, z + COUNT[a]))); z += COUNT[a]
            print(tag, len(fr), cbam.write(os.path.join(out, f'{resref}{tag}.bam'.lower()), fr, cyc), flush=True)


if __name__ == '__main__': write(*sys.argv[1:3])
