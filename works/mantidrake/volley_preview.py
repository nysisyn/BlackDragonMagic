"""Preview: the black manti-drake looses its Spike Volley at an enemy (built files)."""
import sys, math
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath'); sys.path.insert(0, '/home/claude/blackdragonmagic/works/previews')
import bamread, game_preview as G
from breath_ooze_preview import vvc_frame, put as vput
MOD = '/home/claude/blackdragonmagic'
G1 = bamread.read(MOD + '/bam/nymdg1.bam'); G2 = bamread.read(MOD + '/bam/nymdg2.bam'); SP = bamread.read(MOD + '/bam/ny#mdksp.bam')
def frame(B, c, k):
    fr, pal, cyc, tr = B; f, gx, gy = fr[cyc[c][k % len(cyc[c])]]
    rgb = pal[f][..., :3].astype(np.float32) / 255
    a = np.where(f == 0, 0, np.where(f == 1, 0.45, 1.0)).astype(np.float32); rgb[f == 1] = 0
    return rgb, a, gx, gy
def put(img, rgb, a, gx, gy, x, y):
    x0, y0 = int(x - gx), int(y - gy); h, w = a.shape
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - a[..., None]) + rgb * a[..., None]
    return img
G.W, G.H = 720, 400; BG = G.ground(); frames = []
MD = np.array([560.0, 260.0]); EN = np.array([150.0, 220.0])
D = 2                                                     # facing west
for f in range(56):
    img = G.people(BG.copy(), [(EN[0], EN[1], G.RED, 1)])
    if f < 14:
        img = put(img, *frame(G1, 16 + D, f), MD[0], MD[1])           # ready
    elif f < 28:
        img = put(img, *frame(G2, 0 + D, f - 14), MD[0], MD[1])       # the strike: the volley flies
    else:
        img = put(img, *frame(G1, 8 + D, f), MD[0], MD[1])
    for v in range(2):                                    # two volleys in the preview
        t0 = 18 + v * 0
        k = f - t0
        if 0 <= k < 9 and v == 0:
            u = k / 8; p = MD + np.array([-20, -40]) + (EN + np.array([0, -30]) - MD - np.array([-20, -40])) * u
            rgb, a, gx, gy = vvc_frame(SP, 4, 0, False, False); img = vput(img, rgb, a, gx, gy, p[0], p[1] + 10, False)
    if 27 <= f < 31:
        img = G.caption(img, 'Volée de piques : 6d6')
    else:
        img = G.caption(img, 'Manti-drake noir : volée de piques')
    frames.append(np.clip(img, 0, 1))
G.FPS = 12
G.save(frames, '/home/claude/mantidrake/volee.gif'); print('ok')
