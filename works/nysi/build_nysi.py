"""Nysi's animation (2026-12-24): the game's male elf mage (CEMW1*) in fixed
colours (charpal.py) with dragon wings, tail and horns (parts3d.py), as a
BG2-style monster (INI type 7000, split_bams=0): NY#NYG1 (WK SC SD GH DE TW
SL GU) and NY#NYG2 (A1 A2 A3 A4 A5 SP CA), 9 directions (S to N), the
eastern ones mirrored by the engine.
Usage: build_nysi.py <out dir> [preview]"""
import math, os, sys
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath')
import bamread, charpal, parts3d as P3

CW, CH, FX, FY = 220, 200, 110, 155
G1 = [('WK', 'cemw1g11', 0), ('SC', 'cemw1g13', 27), ('SD', 'cemw1g1', 9), ('GH', 'cemw1g14', 36),
      ('DE', 'cemw1g15', 45), ('TW', 'cemw1g16', 54), ('SL', 'cemw1g19', 81), ('GU', 'cemw1g19', -81)]
G2 = [('A1', 'cemw1a1', 0), ('A2', 'cemw1a2', 0), ('A3', 'cemw1a3', 0), ('A4', 'cemw1ca', 18),
      ('A5', 'cemw1a1', 0), ('SP', 'cemw1ca', 0), ('CA', 'cemw1ca', 9)]
_cache = {}


def load(name):
    if name not in _cache:
        fr, pal, cyc, tr = bamread.read(f'' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src') + '/{name}.bam')
        _cache[name] = (fr, charpal.apply(pal), cyc, tr)
    return _cache[name]


def raw_frames(name, cycle):
    fr, pal, cyc, tr = load(name)
    rev = cycle < 0; cycle = abs(cycle)
    out = []
    for k in cyc[cycle]:
        f, gx, gy = fr[k]
        out.append((f, gx, gy, pal, tr))
    return out[::-1] if rev else out


def stand_height(d):
    f, gx, gy, pal, tr = raw_frames('cemw1g1', 9 + d)[0]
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
    for f, gx, gy, pal, tr in raws:
        body = (f != tr) & (f != 1)
        ys, xs = np.nonzero(body)
        top = ys.min(); H = max(10, gy - top)
        band = (ys >= top + 0.14 * H) & (ys <= top + 0.30 * H)
        sx = xs[band].mean() if band.any() else xs.mean()
        hb = ys <= top + 0.10 * H
        hx = xs[hb].mean() if hb.any() else sx
        anc.append([hx + FX - gx, top + FY - gy, sx + FX - gx, top + 0.22 * H + FY - gy, H, xs + FX - gx, ys + FY - gy])
    if act in ('WK', 'SD', 'SC', 'SP') and n > 2:
        for j in range(4):
            v = np.array([a[j] for a in anc])
            sm = [(v[(i - 1) % n] + 2 * v[i] + v[(i + 1) % n]) / 4 for i in range(n)]
            for i in range(n): anc[i][j] = sm[i]
    for i, (f, gx, gy, pal, tr) in enumerate(raws):
        u = i / max(1, n)
        hx, hy, shx, shy, H, xs, ys = anc[i]
        lie = float(np.clip((0.92 - H / Hs) / 0.40, 0, 1)) if act in ('DE', 'TW', 'SL', 'GU') else 0.0
        p = pose(act, u, n)
        fr = dict(o=p['o'], flap=p['flap'], glow=p['glow'])
        if act in ('DE', 'TW', 'SL', 'GU') and lie > 0.02:
            fr['o'] = p['o'] * (1 - lie); fr['flap'] = -0.25 * lie
        if lie < 0.5:
            R, U, F = P3.facing_axes(d)
            fr.update(shoulder=(shx, shy), head=(hx, hy), axes=(R, U, F), waxes=P3.facing_axes(P3.wing_d(d)),
                      wings_side=-1 if d <= 4 else 1, horns=True,
                      tail=(p['tail'][0], p['tail'][1], -0.78 * H / P3.PXF / 0.92))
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
