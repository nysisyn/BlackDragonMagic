"""Preview of Nysi's animation: stand, walk, attack, cast and die, facing
south-west, from the built BAMs (as the game draws them, shadow included)."""
import sys, math
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath'); sys.path.insert(0, '/home/claude/blackdragonmagic/works/previews')
import bamread, game_preview as G
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'; GIF = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/nysi_model/nysi_actions.gif'
G1 = bamread.read(OUT + '/nysng1.bam'); G2 = bamread.read(OUT + '/nysng2.bam')
def frame(B, c, k):
    fr, pal, cyc, tr = B; f, gx, gy = fr[cyc[c][k % len(cyc[c])]]
    rgb = pal[f][..., :3].astype(np.float32) / 255
    a = np.where(f == 0, 0, np.where(f == 1, 0.45, 1.0)).astype(np.float32)
    rgb[f == 1] = 0
    return rgb, a, gx, gy
def put(img, rgb, a, gx, gy, x, y):
    x0, y0 = int(x - gx), int(y - gy); h, w = a.shape
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - a[..., None]) + rgb * a[..., None]
    return img
D = 2; G.W, G.H = 640, 400; BG = G.ground(); frames = []
plan = [(G1, 18, 24, 'Repos'), (G1, 0, 30, 'Marche'), (G2, 0, 14, 'Attaque'), (G2, 45, 28, 'Incantation'), (G2, 54, 10, 'Incantation'),
        (G1, 36, 19, 'Mort'), (G1, 45, 12, 'Mort')]
x, y = 380.0, 230.0
for B, base, n, cap in plan:
    for k in range(n):
        if base == 0 and B is G1:
            a = math.radians(D * 22.5); x += -math.sin(a) * 3.6; y += math.cos(a) * 2.7
        img = put(BG.copy(), *frame(B, base + D, k), x, y)
        frames.append(np.clip(G.caption(img, 'Nysi : ' + cap.lower()), 0, 1))
G.FPS = 12
G.save(frames, GIF); print('ok', len(frames))
