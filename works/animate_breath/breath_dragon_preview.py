"""Meta-Breath: Animation, preview, dragon version: the monk's line breath
(NY#BLKM / NY#BLGM) and, where it ends, the game's black dragon animation as
living liquid acid (black, acid-yellow shine and rim, a third of its size),
rising (its death backwards), dripping; it walks to an enemy and bites.
Usage: breath_dragon_preview.py out.gif"""
import math, os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from breath_ooze_preview import DK, GL, vvc_frame, put
from ooze_preview import paste
from dragon import living
from burst import Burst

rng = np.random.default_rng(4)


def main(out, SC=0.33):
    W, H = G.W, G.H
    NY = np.array([80.0, 350.0]); AL = np.array([160.0, 270.0]); EN = np.array([730.0, 300.0])
    frames, pal, cycles, tr = DK
    reach = []
    for k in range(44):
        idx, gx, gy = frames[cycles[4][k]]; xs = np.nonzero((idx != tr).any(0))[0]
        reach.append(gx - xs.min() if len(xs) else 0)
    END = NY + np.array([max(reach) - 30, -4]); k_full = next(k for k, r in enumerate(reach) if r > 0.92 * max(reach))
    STOP = EN + np.array([-120, 6])
    F_RISE = int(k_full * 15 / 12) + 2; NDIE = 11
    F_STAND = F_RISE + NDIE * 2; F_WALK = F_STAND + 10; F_ATT = F_WALK + 36; NATT = 13
    BG = G.ground(); outf = []; drops = []; burst = None
    for f in range(F_ATT + 2 * NATT + 12 + 52):
        img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1), (EN[0], EN[1], G.RED, 1)])
        kv = int(f * 12 / 15)
        if kv < 44:
            rgb, a, gx, gy = vvc_frame(DK, 4, kv, True, False); img = put(img, rgb, a, gx, gy, NY[0] + 8, NY[1], False)
            rgb, a, gx, gy = vvc_frame(GL, 4, kv, True, True); img = put(img, rgb, a, gx, gy, NY[0] + 8, NY[1], True)
        pos = END.copy(); fr = None
        if F_RISE <= f < F_STAND:                                    # it rises from the pool, bottom up
            u = (f - F_RISE) / (F_STAND - F_RISE); u = u * u * (3 - 2 * u)
            fr, gx, gy = living(2, 4, 4, f, f / 15, SC); fr = fr.copy(); h = fr.shape[0]
            line = h * (1 - u); yy = np.arange(h)[:, None]
            fr[..., 3] *= np.clip((yy - line) / 8 + 0.5, 0, 1)
            sq = 0.35 + 0.65 * u                                     # and stretches up from it
            fr = cv2.resize(fr, (fr.shape[1], max(1, int(h * sq)))); gy = gy * sq
        elif F_STAND <= f < F_WALK: fr, gx, gy = living(2, 4, 4, f, f / 15, SC)
        elif F_WALK <= f < F_ATT:
            u = (f - F_WALK) / (F_ATT - F_WALK); pos = END + (STOP - END) * u; fr, gx, gy = living(1, 4, 4, f, f / 15, SC)
        elif f >= F_ATT:
            pos = STOP.copy(); k = f - F_ATT
            if k < 2 * NATT: fr, gx, gy = living(3, 4, 4, k, f / 15, SC)
            elif k < 2 * NATT + 12: fr, gx, gy = living(2, 4, 4, k, f / 15, SC)
            else:                                                      # its time is over: it bursts
                if burst is None: burst = Burst(*living(2, 4, 4, 0, f / 15, SC), pos[0], pos[1])
        if fr is not None:
            img = paste(img, fr, gx, gy, pos[0], pos[1])
            if rng.random() < 0.7:                                   # it drips
                ys, xs = np.nonzero(fr[..., 3] > 0.5)
                if len(xs):
                    j = rng.integers(len(xs)); drops.append([pos[0] - gx + xs[j], pos[1] - gy + ys[j], pos[1] + rng.uniform(-6, 6)])
        if burst is not None: img = burst.draw(img, f - (F_ATT + 2 * NATT + 12))
        for d in drops:
            if d[1] >= d[2]: continue
            d[1] += 3.5
            cv2.circle(img, (int(d[0]), int(d[1])), 1, (0.95, 0.82, 0.2), -1, cv2.LINE_AA)
        for j in range(2):
            t = f - (F_ATT + 7 + j * NATT)
            if 0 <= t < NATT: img = G.text(img, EN[0] + 10, EN[1] - 85 - 2 * t, ('-12', '-10')[j], min(1, (NATT - t) / 4))
        img = G.caption(img, 'Méta-souffle : animation (niveau 9)')
        outf.append(np.clip(img, 0, 1))
    G.save(outf, out)


if __name__ == '__main__':
    main(sys.argv[1]); print('ok')
