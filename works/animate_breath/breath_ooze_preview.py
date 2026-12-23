"""Meta-Breath: Animation, preview: the monk's innate line breath (its own
VVCs NY#BLKM, dark, and NY#BLGM, glow, played as in the game: 12 frames a
second, one cycle per direction, east = west mirrored) and, where the line
ends, the recoloured game ooze, three times its size, rising (its death
backwards); it crawls to an enemy and strikes.
Usage: breath_ooze_preview.py out.gif"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
from bamread import read
from ooze import frame, nframes
from ooze_preview import paste, direction

MOD = os.path.join(HERE, '..', '..')
DK = read(os.path.join(MOD, 'bam', 'ny#blkm.bam')); GL = read(os.path.join(MOD, 'bam', 'ny#blgm.bam'))


def vvc_frame(bam, cyc, k, mirror, glow):
    frames, pal, cycles, tr = bam
    idx, gx, gy = frames[cycles[cyc][k]]
    rgba = pal[idx].astype(np.float32) / 255
    a = (idx != tr).astype(np.float32) * (rgba[..., 3] if not glow else 1)
    if mirror: rgba = rgba[:, ::-1]; a = a[:, ::-1]; gx = idx.shape[1] - gx
    return rgba[..., :3], a, gx, gy


def put(img, rgb, a, gx, gy, x, y, add):
    H, W = a.shape; x0, y0 = int(x - gx), int(y - gy); h, w = img.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + W), min(h, y0 + H)
    s = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    if add: img[ya:yb, xa:xb] += rgb[s] * a[s][..., None]
    else: img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - a[s][..., None]) + rgb[s] * a[s][..., None]
    return img


def main(out, SC=3.0):
    W, H = G.W, G.H
    NY = np.array([90.0, 330.0]); AL = np.array([170.0, 250.0]); EN = np.array([720.0, 270.0])
    # the line's reach, eastward (cycle 4 = west, mirrored)
    frames, pal, cycles, tr = DK
    reach = []
    for k in range(44):
        idx, gx, gy = frames[cycles[4][k]]; xs = np.nonzero((idx != tr).any(0))[0]
        reach.append(gx - xs.min() if len(xs) else 0)
    END = NY + np.array([max(reach) - 40, -4]); k_full = next(k for k, r in enumerate(reach) if r > 0.92 * max(reach))
    BG = G.ground(); out_frames = []
    F_RISE = int(k_full * 15 / 12) + 4; ndie = nframes('die', 6)
    STOP = EN + np.array([-95, 14]); d_walk = direction(STOP - END); d_att = direction(EN - STOP)
    F_STAND = F_RISE + ndie; F_WALK = F_STAND + 10; F_ATT = F_WALK + 30; n_att = nframes('attack', d_att)
    for f in range(F_ATT + 3 * n_att + 24):
        img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1), (EN[0], EN[1], G.RED, 1)])
        kv = int(f * 12 / 15)
        if kv < 44:                                                   # the breath
            rgb, a, gx, gy = vvc_frame(DK, 4, kv, True, False); img = put(img, rgb, a, gx, gy, NY[0] + 8, NY[1], False)
            rgb, a, gx, gy = vvc_frame(GL, 4, kv, True, True); img = put(img, rgb, a, gx, gy, NY[0] + 8, NY[1], True)
        pos = END.copy(); act = None
        if F_RISE <= f < F_STAND: act, d, k = 'die', 6, ndie - 1 - (f - F_RISE)
        elif F_STAND <= f < F_WALK: act, d, k = 'stand', 6, f
        elif F_WALK <= f < F_ATT:
            u = (f - F_WALK) / (F_ATT - F_WALK); pos = END + (STOP - END) * u; act, d, k = 'walk', d_walk, f
        elif f >= F_ATT:
            pos = STOP.copy(); k = f - F_ATT; act, d = ('attack', d_att) if k < 3 * n_att else ('ready', d_att)
        if act:
            fr, gx, gy = frame(act, d, k, SC); img = paste(img, fr, gx, gy, pos[0], pos[1])
        for j in range(3):
            t = f - (F_ATT + 5 + j * n_att)
            if 0 <= t < n_att: img = G.text(img, EN[0] + 10, EN[1] - 85 - 2 * t, ('-7', '-9', '-6')[j], min(1, (n_att - t) / 4))
        img = G.caption(img, 'Méta-souffle : animation (niveau 9)')
        out_frames.append(np.clip(img, 0, 1))
    G.save(out_frames, out)


if __name__ == '__main__':
    main(sys.argv[1]); print('ok')
