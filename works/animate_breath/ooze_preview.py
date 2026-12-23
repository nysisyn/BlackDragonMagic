"""Meta-Breath: Animation, preview from the game's slime animation (MSLI),
recoloured as black dragon acid (black, acid-yellow shine and rim) and twice
its size (a giant ooze). The line of acid rises into it (its death played
backwards), it crawls to an enemy and strikes.
Usage: ooze_preview.py game|close out.gif"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'previews'))
import game_preview as G
import wave_preview as Wv
from ooze import frame, nframes


def paste(img, f, gx, gy, x, y, a=1.0):
    H, W = f.shape[:2]; x0, y0 = int(round(x - gx)), int(round(y - gy))
    h, w = img.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(w, x0 + W), min(h, y0 + H)
    if xa >= xb or ya >= yb: return img
    sub = f[ya - y0:yb - y0, xa - x0:xb - x0]; al = sub[..., 3:] * a
    img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - al) + sub[..., :3] * al
    return img


def direction(v):                                   # screen vector -> IE direction 0 S .. 4 N .. 6 E
    a = math.degrees(math.atan2(-v[0] / 16, v[1] / 12)) % 360
    return int(round(a / 45)) % 8


def game(out, SC=2.0):
    W, H = G.W, G.H
    NY = np.array([110.0, 400.0]); SP = np.array([330.0, 350.0]); EN = np.array([640.0, 260.0]); AL = np.array([200.0, 300.0])
    STOP = EN + np.array([-70, 22]); d_walk = direction(STOP - SP); d_att = direction(EN - STOP)
    BG = G.ground(); frames = []
    ndie = nframes('die', 2); F_RISE, F_WALK, F_ATT = 18, 18 + ndie + 8, 18 + ndie + 8 + 44
    for f in range(F_ATT + 3 * nframes('attack', d_att) + 26):
        img = G.people(BG.copy(), [(NY[0], NY[1], G.GREEN, 1), (AL[0], AL[1], G.BLUE, 1), (EN[0], EN[1], G.RED, 1)])
        s, c = Wv.surface(W, H); glow = []
        Wv.stream(c, glow, NY + np.array([12, -40]), SP + np.array([0, -10]), f, 2, 20, 1 - Wv.ease((f - 24) / 8))
        pos = SP.copy()
        if f < F_RISE: act = None
        elif f < F_RISE + ndie: act, d, k = 'die', 2, ndie - 1 - (f - F_RISE)          # its death backwards: it rises
        elif f < F_WALK: act, d, k = 'stand', 2, f
        elif f < F_ATT:
            u = (f - F_WALK) / (F_ATT - F_WALK); pos = SP + (STOP - SP) * u; act, d, k = 'walk', d_walk, f
        else:
            pos = STOP.copy(); n = nframes('attack', d_att); k = f - F_ATT
            act, d = ('attack', d_att) if k < 3 * n else ('ready', d_att)
        if act:
            fr, gx, gy = frame(act, d, k, SC)
            glow.append((pos[0], pos[1] - 18, 34, 0.35))
            img = Wv.comp(img, s, glow, W, H); img = paste(img, fr, gx, gy, pos[0], pos[1])
        else:
            img = Wv.comp(img, s, glow, W, H)
        if act == 'attack' and k % nframes('attack', d_att) == 5:
            pass
        hits = [F_ATT + 5 + j * nframes('attack', d_att) for j in range(3)]
        for j, h in enumerate(hits):
            t = f - h
            if 0 <= t < 22: img = G.text(img, EN[0] + 10, EN[1] - 85 - t, ('-7', '-9', '-6')[j], min(1, (22 - t) / 7))
        img = G.caption(img, 'Méta-souffle : animation (niveau 9)')
        frames.append(img)
    G.save(frames, out)


def close(out):
    W, H = 600, 330
    G.W, G.H = W, H
    BG = np.zeros((H, W, 3), np.float32); BG[:] = (0.16, 0.15, 0.11)
    frames = []
    seq = [('stand', 6, k) for k in range(16)] + [('walk', 6, k) for k in range(26)] + [('attack', 6, k) for k in range(16)]
    for act, d, k in seq:
        img = BG.copy()
        for x, sc in ((110, 2.0), (330, 4.0)):
            fr, gx, gy = frame(act, d, k, sc)
            img = paste(img, fr, gx, gy, x if sc == 2 else 420, 220)
        img = G.text(img, 60, 30, 'taille en jeu (x2)', 1); img = G.text(img, 360, 30, 'gros plan', 1)
        frames.append(img)
    G.W, G.H = W, H
    G.save(frames, out)


if __name__ == '__main__':
    {'game': game, 'close': close}[sys.argv[1]](sys.argv[2]); print('ok')
