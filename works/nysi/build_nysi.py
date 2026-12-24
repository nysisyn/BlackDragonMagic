"""Nysi's animation (2026-12-24): the game's male elf mage (CEMW1*) in fixed
colours (charpal.py) with dragon wings, tail and horns (parts3d.py), as a
BG2-style monster (INI type 7000, split_bams=0): NY#NYG1 (WK SC SD GH DE TW
SL GU) and NY#NYG2 (A1 A2 A3 A4 A5 SP CA), 9 directions (S to N), the
eastern ones mirrored by the engine.
Usage: build_nysi.py <out dir> [preview]"""
import math, os, sys
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath')
import bamread, charpal, parts3d as P3, flame, merge
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src')

CW, CH, FX, FY = 220, 200, 110, 155
G1 = [('WK', 'cemw1g11', 0), ('SC', 'cemw1g13', 27), ('SD', 'cemw1g1', 9), ('GH', 'cemw1g14', 36),
      ('DE', 'cemw1g15', 45), ('TW', 'cemw1g16', 54), ('SL', 'cemw1g19', 81), ('GU', 'cemw1g19', -81)]
G2 = [('A1', 'cemw1a1', 0), ('A2', 'cemw1a2', 0), ('A3', 'cemw1a3', 0), ('A4', 'cemw1ca', 18),
      ('A5', 'cemw1a1', 0), ('SP', 'cemw1ca', 0), ('CA', 'cemw1ca', 9)]
_cache = {}


CUT = 0.27                     # the mage's head above this fraction of the height, the thief's body below
WAIST = 0.50                   # the trousers below this one


def load(name):
    if name not in _cache:
        fr, pal, cyc, tr = bamread.read(os.path.join(SRC, f'{name}.bam'))
        _cache[name] = (fr, pal, cyc, tr, flame.skin_lut(pal), charpal.classes(pal))   # classes from the game's own colours
    return _cache[name]


def raw_frames(name, cycle):
    """the frames of a sequence, the mage's (CEMW1) head on the thief's (CEMT1)
    body (2026-12-24: trousers instead of the robe), in fixed colours: each as
    (index frame, gx, gy, its own palette, 0, skin mask)"""
    A_ = load(name); B_ = load(name.replace('cemw1', 'cemt1'))
    rev = cycle < 0; cycle = abs(cycle)
    S_ = load('cemw1g1'); fs, gxs, gys = S_[0][S_[2][9 + cycle % 9][0]]   # standing height, this direction
    ref_h = gys - np.nonzero((fs != S_[3]) & (fs > 1))[0].min()
    out = []
    for ka, kb in zip(A_[2][cycle], B_[2][cycle]):
        fa, gxa, gya = A_[0][ka]; fb, gxb, gyb = B_[0][kb]
        A, Bf, src, sh, (gx, gy) = merge.merge(fa, (gxa, gya), fb, (gxb, gyb), A_[3], B_[3], CUT)
        H, W = A.shape
        bare = (src == 2) & A_[4][A] & ~B_[4][Bf]              # the thief's glove: the mage's bare hand there (same poses)
        src = np.where(bare, 1, src).astype(np.uint8)
        ys, xs = np.nonzero(src > 0)
        top = ys.min() if len(ys) else 0; waist = top + WAIST * max(10, gy - top)
        lower = np.arange(H)[:, None] >= waist
        if len(ys) and (gy - ys.min()) < 0.62 * ref_h:      # lying: no head / waist by height
            bodyB = (Bf != B_[3]) & (Bf > 1)
            src = np.where(bodyB, 2, 0).astype(np.uint8); sh = ((A == 1) | (Bf == 1)) & ~bodyB
            lower = np.zeros((H, W), bool)                     # the trousers plain black
        key = np.where(src == 1, A.astype(np.int32), np.where(src == 2, 256 + Bf.astype(np.int32), -1))
        key = np.where(key >= 0, key + lower * 512, -1)
        f = np.zeros((H, W), np.uint8); f[sh] = 1
        pal = np.zeros((256, 4), np.uint8); pal[0] = (0, 255, 0, 0)
        uk = np.unique(key[key >= 0])
        for j, kk in enumerate(uk[:254]):
            lo, kk2 = kk >= 512, kk % 512
            cls, v = (A_[5] if kk2 < 256 else B_[5])[kk2 % 256]
            pal[j + 2, :3] = np.clip(charpal.colour2(cls, v, lo), 0, 255)
            f[key == kk] = j + 2
        for kk in uk[254:]:                                  # (rare) more than 254 colours: the nearest
            f[key == kk] = 2
        skin = ((src == 1) & A_[4][A]) | ((src == 2) & B_[4][Bf])
        out.append((f, gx, gy, pal, 0, skin))
    return out[::-1] if rev else out


def stand_height(d):
    f, gx, gy, pal, tr, sk = raw_frames('cemw1g1', 9 + d)[0]
    ys = np.nonzero((f != tr) & (f != 1))[0]
    return gy - ys.min()


def pose(act, u, n):
    s2 = math.sin(2 * math.pi * u)
    if act == 'WK': return dict(o=0.72, flap=0.10 * math.sin(4 * math.pi * u), glow=0, tail=(2 * math.pi * u, 0.2 * s2))
    if act == 'SD': return dict(o=0.72 + 0.05 * s2, flap=0.06 * s2, glow=0, tail=(2 * math.pi * u * 0.5 + 1.0, 0.15 * s2))
    if act == 'SC': return dict(o=0.86 + 0.04 * s2, flap=0.08 * s2, glow=0, tail=(2 * math.pi * u + 0.5, 0.25 * s2))
    if act == 'GH': return dict(o=0.75 + 0.25 * math.sin(math.pi * u), flap=0.25 * math.sin(math.pi * u), glow=0, tail=(1.0 + 2 * u, 0.4 * math.sin(math.pi * u)))
    if act in ('A1', 'A2', 'A3', 'A5', 'A4'):
        k = math.sin(math.pi * u)
        return dict(o=0.75 + 0.25 * k, flap=0.30 * k, glow=0, tail=(1.0 + 3 * u, 0.5 * k))
    if act == 'SP':
        w = math.sin(2 * math.pi * 4 * u)
        return dict(o=1.0, flap=0.15 + 0.05 * w, glow=0.5 + 0.3 * w, tail=(2 * math.pi * u * 2, 0.3 * w))
    if act == 'CA':
        return dict(o=1.0, flap=0.35 * math.sin(math.pi * u), glow=0.8 * (1 - u), tail=(1.0 + u, 0.3))
    return dict(o=0.72, flap=0.0, glow=0, tail=(1.0, 0.0))     # DE TW SL GU: by how much it lies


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
        fr = dict(o=p['o'], flap=p['flap'], glow=p['glow'])
        if act in ('DE', 'TW', 'SL', 'GU') and lie > 0.02:
            fr['o'] = p['o'] * (1 - lie); fr['flap'] = -0.25 * lie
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
        hmask, hl = flame.hand_blobs(skinm.astype(np.uint8), np.array([False, True] + [False] * 254), (hx - (FX - gx), hy - (FY - gy)), H)
        for cx_, cy_, ar in hl:                                 # claws (2026-12-24): talons from each hand
            cx_ += FX - gx; cy_ += FY - gy
            vx, vy = cx_ - shx, cy_ - shy; ln = math.hypot(vx, vy) + 1e-6; vx, vy = vx / ln, vy / ln
            if ln < 4: vx, vy = 0.0, 1.0
            r0 = 1.0 + 0.25 * math.sqrt(ar)
            for k_, a_ in enumerate((-0.75, -0.25, 0.25, 0.75)):
                c_, s_ = math.cos(a_), math.sin(a_)
                dx, dy = vx * c_ - vy * s_, vx * s_ + vy * c_
                p0 = (cx_ + dx * r0 * 0.6, cy_ + dy * r0 * 0.6); p1 = (cx_ + dx * (r0 + 2.6), cy_ + dy * (r0 + 2.6))
                p2 = (p1[0] + (-dy if a_ > 0 else dy) * 0.9 + dx * 0.6, p1[1] + (dx if a_ > 0 else -dx) * 0.9 + dy * 0.6)   # curling at the tip
                cd = 60 if (d <= 4 or lie >= 0.5) else 5             # seen from the back: under the wings
                L.items.append((cd + k_ * 0.001, 'line', (p0, p1, 0.8, P3.CLAW)))
                L.items.append((cd + 0.01 + k_ * 0.001, 'line', (p1, p2, 0.6, P3.CLAW_T)))
        back, front = L.render('back'), L.render('front')
        ox, oy = FX - gx, FY - gy; h, w = f.shape
        bd = np.zeros((CH, CW, 4), np.float32)
        bd[oy:oy + h, ox:ox + w, :3] = pal[f][..., :3].astype(np.float32) / 255
        if hmask.any():                                        # scaly hands: dark green-grey, by brightness
            hh = np.zeros((CH, CW), bool); hh[oy:oy + h, ox:ox + w] = hmask
            v = bd[..., :3][hh].mean(1, keepdims=True)
            bd[..., :3][hh] = np.array([0.16, 0.22, 0.14]) + v * np.array([0.42, 0.50, 0.36])
        bd[oy:oy + h, ox:ox + w, 3] = ((f != tr) & (f != 1))
        shadow = np.zeros((CH, CW), bool); shadow[oy:oy + h, ox:ox + w] = (f == 1)
        img = np.zeros((CH, CW, 4), np.float32)
        img = over(img, back); img = over(img, bd); img = over(img, front)
        fl = flame_size(act, u)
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
                    sequence('DE', 'cemw1g15', 45, d, carry)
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
