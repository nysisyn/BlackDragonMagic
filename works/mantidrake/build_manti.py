"""Black manti-drake, the full animation (2026-12-24): BG1-style monster
(INI monster_old) as the game's wolf: NYMDG1 / NYMDG1E (walk, stand, ready,
hit, die, twitch; 8 cycles each: S SW W NW N in G1, NE E SE in G1E, those
mirrored from NW W SW) and NYMDG2 / NYMDG2E (3 attacks).
Usage: build_manti.py <out dir>"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import manti as M, cbam

G1 = [('walk', 0), ('stand', 8), ('ready', 16), ('hit', 24), ('die', 32), ('twitch', 40)]
G2 = [('a1', 0), ('a2', 8), ('a3', 16)]
MIRROR = {5: 3, 6: 2, 7: 1}


def pose(act, u):
    s2 = math.sin(2 * math.pi * u); k = math.sin(math.pi * u)
    if act == 'walk': return dict(o=0.80, flap=0.10 * math.sin(4 * math.pi * u))
    if act == 'stand': return dict(o=0.82 + 0.05 * s2, flap=0.07 * s2)
    if act == 'ready': return dict(o=0.95, flap=0.10 * s2, strike=0.15 + 0.1 * s2)
    if act == 'hit': return dict(o=0.85 + 0.15 * k, flap=0.25 * k)
    if act in ('a1', 'a2', 'a3'):                     # the stinger strikes, the wings flare
        st = {'a1': 1.0, 'a2': 0.7, 'a3': 0.85}[act]
        return dict(o=0.85 + 0.15 * k, flap=0.30 * k, strike=st * k ** 1.5)
    return dict(o=0.8, flap=0.0, can_lie=True)        # die, twitch


def ref_height(d8):
    big, sh, gx, gy = M.frames('mwlfg1', 8 + d8)[0]
    ys = np.nonzero(big[..., 3] > 0.5)[0]
    return gy - ys.min()


def seq(file, act, base, d8):
    fs = M.frames(file, base + d8); n = len(fs); rh = ref_height(d8)
    out = []
    for k, fr in enumerate(fs):
        u = k / max(1, n)
        img, sh = M.draw_frame(*fr, d8, u, pose(act, u), rh)
        out.append((img, sh, M.FX, M.FY))
    return out


def mirror(frames):
    return [(img[:, ::-1].copy(), sh[:, ::-1].copy(), M.CW - 1 - gx, gy) for img, sh, gx, gy in frames]


def build(out):
    for tag, file, acts in (('g1', 'mwlfg1', G1), ('g2', 'mwlfg2', G2)):
        cyc_w, fr_w, cyc_e, fr_e = [], [], [], []
        for act, base in acts:
            done = {}
            for d8 in range(5):
                done[d8] = seq(file, act, base, d8)
            for d in range(8):
                if d < 5:
                    idx = []
                    for f in done[d]: idx.append(len(fr_w)); fr_w.append(f)
                    cyc_w.append(idx); cyc_e.append([])
                else:
                    idx = []
                    for f in mirror(done[MIRROR[d]]): idx.append(len(fr_e)); fr_e.append(f)
                    cyc_e.append(idx); cyc_w.append([])
            print(tag, act, flush=True)
        print(cbam.write(os.path.join(out, f'nymd{tag}.bam'), fr_w, cyc_w),
              cbam.write(os.path.join(out, f'nymd{tag}e.bam'), fr_e, cyc_e), flush=True)


if __name__ == '__main__':
    os.makedirs(sys.argv[1], exist_ok=True); build(sys.argv[1])
