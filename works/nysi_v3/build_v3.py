"""Nysi V3 (2026-12-25, the user's wishes): the game's male elf (the monk,
CEMB1*) in a light monk-sorcerer's outfit, black and white, tanned, black
hair; wings after the half black dragon's (half folded at rest, open to
cast and strike), horns from the sides of the head curling forward, a
serpentine tail (parts_v3.py). Casting: the throat fills with acid (SP), then
he spits it (CA), wings open. Attacks: A1 claws, A2 bite, A3 tail, A4 wings,
A5 claws (the other hand). One walk only (the engine has no run), as a
BG2-style monster (INI type 7000, split_bams=0): NY#NYG1 (WK SC SD GH DE TW
SL GU) and NY#NYG2 (A1 A2 A3 A4 A5 SP CA), 9 directions (S to N), the
eastern ones mirrored by the engine.
Usage: build_nysi.py <out dir> [preview]"""
import math, os, sys
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath')
import bamread, charpal, parts_v3 as P3, flame
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')

CW, CH, FX, FY = 220, 200, 110, 155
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


COLV2 = {'metal': ((40, 40, 38), (226, 224, 216)),     # buckles: pale steel
         'minor': ((70, 70, 68), (240, 238, 230)),      # the kilt, the sash: white
         'major': ((3, 3, 3), (58, 58, 56)),            # the tunic: black
         'skin': ((34, 20, 13), (176, 122, 86)),        # tanned brown
         'leather': ((60, 60, 58), (226, 224, 216)),    # wraps, bracers, sandals: white linen
         'armor': ((3, 3, 3), (50, 52, 48)),
         'hair': ((2, 2, 3), (40, 40, 46))}             # black


def colour_v2(cls, v):
    dark, light = np.array(COLV2[cls][0], float), np.array(COLV2[cls][1], float)
    g = 1.1                         # the breastplate dark in its folds
    return dark + (light - dark) * min(1.0, v / 0.95) ** g


def raw_frames(name, cycle):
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
    for k in cyc[cycle]:
        f, gx, gy = fr[k]
        f2 = f.copy(); f2[f == tr] = 0
        out.append((f2, gx, gy, pal, 0, skin_lut[f]))
    return out[::-1] if rev else out


def stand_height(d):
    f, gx, gy, pal, tr, sk = raw_frames('cemb1g1', 9 + d)[0]
    ys = np.nonzero((f != tr) & (f != 1))[0]
    return gy - ys.min()


def pose(act, u, n):
    """o: 0 folded, 0.3 half folded (at rest), 1 open; sweep: the wings turned
    forward (wing strike); swing / lift: the tail brought round and raised
    (tail strike); fx: the effects"""
    s2 = math.sin(2 * math.pi * u)
    P = dict(o=0.30, flap=0.0, sweep=0.0, glow=0, tail=(1.0, 0.1), swing=0.0, lift=0.0, fx={})
    k = math.sin(math.pi * u)
    if act == 'WK': P.update(o=0.18, tail=(2 * math.pi * u, 0.25))
    elif act == 'SD': P.update(o=0.30 + 0.02 * s2, tail=(2 * math.pi * u * 0.5 + 1.0, 0.10))
    elif act == 'SC': P.update(o=0.42 + 0.04 * s2, flap=0.03 * s2, tail=(2 * math.pi * u + 0.5, 0.25))
    elif act == 'GH': P.update(o=0.30 + 0.35 * k, flap=0.15 * k, tail=(1.0 + 2 * u, 0.4))
    elif act in ('A1', 'A5'):                                  # claws
        P.update(o=0.45 + 0.25 * k, flap=0.10 * k, tail=(1.0 + 3 * u, 0.4), fx={'slash': ((u - 0.35) / 0.40, 1 if act == 'A1' else -1)})
    elif act == 'A2':                                          # bite
        P.update(o=0.45 + 0.20 * k, tail=(1.0 + 3 * u, 0.3), fx={'bite': (u - 0.30) / 0.50})
    elif act == 'A3':                                          # tail: brought round and lashed forward
        sw = _strike(u, 0.25, 0.55, 0.85)
        P.update(o=0.40 + 0.15 * k, tail=(1.0 + 2 * u, 0.2), swing=2.3 * sw, lift=0.8 * sw)
    elif act == 'A4':                                          # wings: opened, then beaten forward
        sw = _strike(u, 0.20, 0.55, 0.85)
        P.update(o=0.40 + 0.60 * min(1.0, u / 0.35) * (1 - max(0.0, u - 0.85) / 0.15 * 0.5), sweep=1.1 * sw, flap=-0.25 * sw, tail=(1.0 + 2 * u, 0.3))
    elif act == 'SP':                                          # the throat fills with acid, wings open
        w = math.sin(2 * math.pi * 4 * u)
        P.update(o=1.0, flap=0.10 + 0.05 * w, glow=0.3 + 0.2 * w, tail=(2 * math.pi * u * 2, 0.3), fx={'throat': min(1.0, 0.25 + u), 't': u})
    elif act == 'CA':                                          # spat
        P.update(o=1.0, flap=0.25 * k, glow=0.6 * (1 - u), tail=(1.0 + u, 0.3),
                 fx={'throat': max(0.0, 1 - u / 0.25), 't': u, 'spray': max(0.0, (u - 0.12) / 0.88)})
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


def sequence(act, name, cycle, d, carry):
    """RGBA frames (float, CW x CH, feet at FX, FY) and their shadow masks"""
    raws = raw_frames(name, cycle + (d if cycle >= 0 else -d))
    n = len(raws); Hs = stand_height(d)
    out = []
    head_prev = carry.get('head') if act == 'TW' else None
    # smoothing of the standing anchors over the loop
    anc = []
    for f, gx, gy, pal, tr, sk in raws:
        body = (f != tr) & (f != 1)
        ys, xs = np.nonzero(body)
        top = ys.min(); H = max(10, gy - top)
        band = (ys >= top + 0.14 * H) & (ys <= top + 0.30 * H)
        sx = xs[band].mean() if band.any() else xs.mean()
        hb = ys <= top + 0.10 * H
        hx = xs[hb].mean() if hb.any() else sx
        anc.append([hx + FX - gx, top + FY - gy, sx + FX - gx, top + 0.22 * H + FY - gy, H, xs + FX - gx, ys + FY - gy])
    if n > 2:                                                  # steadier anchors: smoothed over the frames
        loop = act in ('WK', 'SD', 'SC', 'SP')
        for j in range(4):
            v = np.array([a[j] for a in anc]); sm = v.copy()
            for i in range(n):
                if loop: sm[i] = (v[(i - 2) % n] + 2 * v[(i - 1) % n] + 3 * v[i] + 2 * v[(i + 1) % n] + v[(i + 2) % n]) / 9
                elif 0 < i < n - 1: sm[i] = (v[i - 1] + 2 * v[i] + v[i + 1]) / 4
            for i in range(n): anc[i][j] = sm[i]
    fall_u = None
    if act in ('DE', 'SL', 'GU'):                              # where it falls: the last (or first) frame's long axis
        f, gx, gy, pal, tr, sk = raws[-1] if act != 'GU' else raws[0]
        ys_, xs_ = np.nonzero((f != tr) & (f != 1))
        pts_ = np.stack([xs_, ys_], 1).astype(np.float32); c_ = pts_.mean(0)
        w_, v_ = np.linalg.eigh(np.cov((pts_ - c_).T)); ax_ = v_[:, -1]
        t_ = (pts_ - c_) @ ax_; e1_, e2_ = c_ + ax_ * t_.min(), c_ + ax_ * t_.max()
        top_ = np.array([xs_[ys_.argmin()], ys_.min()], np.float32)
        head_ = e1_ if np.linalg.norm(e1_ - top_) < np.linalg.norm(e2_ - top_) else e2_
        hb_ = np.array([gx, gy], np.float32)
        fall_u = P3.ground_from_screen(*(head_ - (head_ + (e1_ + e2_ - 2 * head_) * 0.55))) if False else P3.ground_from_screen(*(head_ - c_))
        fall_u /= (np.linalg.norm(fall_u) + 1e-9)
    for i, (f, gx, gy, pal, tr, skinm) in enumerate(raws):
        u = i / max(1, n)
        hx, hy, shx, shy, H, xs, ys = anc[i]
        lie = float(np.clip((0.92 - H / Hs) / 0.40, 0, 1)) if act in ('DE', 'TW', 'SL', 'GU') else 0.0
        p = pose(act, u, n)
        fr = dict(o=p['o'], flap=p['flap'], glow=p['glow'], sweep=p['sweep'], tail_swing=p['swing'], tail_lift=p['lift'], fx=p['fx'])
        if act in ('DE', 'TW', 'SL', 'GU') and lie > 0.02:
            fr['o'] = p['o'] * (1 - lie) + 0.15 * lie; fr['flap'] = -0.20 * lie
        if lie < 0.5:
            R, U, F = P3.facing_axes(d)
            if lie > 0.02 and fall_u is not None:                 # falling: the body frame tilts towards the ground
                U = (1 - lie) * U + lie * fall_u; U /= np.linalg.norm(U)
                F = (1 - lie) * F + lie * np.array([0, 0, 1.0]); F -= U * (F @ U); F /= np.linalg.norm(F)
                R = np.cross(F, U)
            near = 1 if (R[1] * 0.32) < 0 else -1                 # the wing nearer the camera (south)
            if d in (0, 8): wsx = {}
            else: wsx = {near: P3.facing_axes(P3.wing_d(d, 0.6)), -near: P3.facing_axes(P3.wing_d(d, 0.35))}
            fr.update(waxes_side=wsx, near_side=near)
            fr['tail_swing'] = p['swing'] * near                  # the tail strike round the side we see
            fr.update(shoulder=(shx, shy), head=(hx, hy), axes=(R, U, F), waxes=P3.facing_axes(P3.wing_d(d)),
                      wings_side=-1 if d <= 4 else 1, horns=True,
                      tail=(p['tail'][0], p['tail'][1], -0.78 * H / P3.PXF / 0.92),
                      tail_k={0: 0.45, 1: 0.55, 2: 0.8}.get(d, 1.0))   # seen from the front, the tail stays behind the robe
            if lie > 0:
                fr['shoulder'] = (shx, shy)
            head_prev = (hx, hy)
        else:                                                  # lying: the body's long axis on the ground
            pts = np.stack([xs, ys], 1).astype(np.float32); c = pts.mean(0)
            w_, v = np.linalg.eigh(np.cov((pts - c).T)); ax = v[:, -1]
            t = (pts - c) @ ax; e1, e2 = c + ax * t.min(), c + ax * t.max()
            if head_prev is None: head_prev = (c[0], c[1] - 20)
            hp = np.array(head_prev)
            head, foot = (e1, e2) if np.linalg.norm(e1 - hp) < np.linalg.norm(e2 - hp) else (e2, e1)
            head_prev = tuple(head)
            sh = head + (foot - head) * 0.22; hip = head + (foot - head) * 0.55
            Uw = P3.ground_from_screen(*(head - hip)); Uw /= (np.linalg.norm(Uw) + 1e-9)
            Fw = np.array([0, 0, 1.0]); Rw = np.cross(Fw, Uw)
            fr.update(shoulder=tuple(sh), head=tuple(head), axes=(Rw, Uw, Fw), flat=True, ground_z=0.3,
                      wings_side=-1, horns=False, tail=(1.0 + u, 0.2, -2.2), tail_side=-1)
        L = P3.Layers(CW, CH); P3.draw(L, fr)
        back, front = L.render('back'), L.render('front')
        ox, oy = FX - gx, FY - gy; h, w = f.shape
        bd = np.zeros((CH, CW, 4), np.float32)
        bd[oy:oy + h, ox:ox + w, :3] = pal[f][..., :3].astype(np.float32) / 255
        bd[oy:oy + h, ox:ox + w, 3] = ((f != tr) & (f != 1))
        shadow = np.zeros((CH, CW), bool); shadow[oy:oy + h, ox:ox + w] = (f == 1)
        img = np.zeros((CH, CW, 4), np.float32)
        img = over(img, back); img = over(img, bd); img = over(img, front)
        fl = 0.0                                               # V3: no flame in the hands (the throat instead)
        if fl > 0:                                             # the acid flame in his hands
            hs = flame.hands(skinm.astype(np.uint8), np.array([False, True] + [False] * 254), (hx - ox, hy - oy), H)
            if hs: last_hands = hs
            elif act in carry.get('hold', ()): hs = carry.get('hands', [])
            if hs:
                carry['hands'] = hs
                img = flame.draw(img, [(x + ox, y + oy) for x, y in hs], u * (4 if act == 'SP' else 1), fl)
        out.append((img, shadow & (img[..., 3] < 0.5)))
    carry['head'] = head_prev
    return out


def build(acts, d_list=range(9)):
    seqs = {}
    for d in d_list:
        carry = {}
        for act, name, cyc in acts:
            seqs[(act, d)] = sequence(act, name, cyc, d, carry)
    return seqs


if __name__ == "__old__":
    import pickle
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for tag, acts in (('g1', G1), ('g2', G2)):
        seqs = build(acts)
        pickle.dump(seqs, open(os.path.join(out, f'{tag}.pkl'), 'wb'))
        print(tag, sum(len(v) for v in seqs.values()), flush=True)


def write_bams(out, resref='NYSN'):
    """G1 (8 actions x 9 directions = 72 cycles), G2 (7 x 9 = 63)"""
    import cbam
    sizes = {}
    for tag, acts in (('G1', G1), ('G2', G2)):
        frames, cycles = [], []
        for act, name, cyc in acts:
            carry = {}
            for d in range(9):
                if act == 'TW':
                    sequence('DE', 'cemb1g15', 45, d, carry)
                seq = sequence(act, name, cyc, d, carry)
                idx = []
                for img, sh in seq:
                    idx.append(len(frames)); frames.append((img, sh, FX, FY))
                cycles.append(idx)
        sizes[tag] = cbam.write(os.path.join(out, f'{resref}{tag}.bam'.lower()), frames, cycles)
        print(tag, len(frames), len(cycles), sizes[tag], flush=True)
    return sizes


if __name__ == '__main__':
    write_bams(sys.argv[1])
