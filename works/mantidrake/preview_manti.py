"""Preview of the black manti-drake from the built files: stand, walk, attack, hit, die (facing south-west)."""
import sys, math
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath'); sys.path.insert(0, '/home/claude/blackdragonmagic/works/previews')
import bamread, game_preview as G
OUT = sys.argv[1]; GIF = sys.argv[2]
G1 = bamread.read(OUT + '/nymdg1.bam'); G2 = bamread.read(OUT + '/nymdg2.bam')
def frame(B, c, k):
    fr, pal, cyc, tr = B; f, gx, gy = fr[cyc[c][k % len(cyc[c])]]
    rgb = pal[f][..., :3].astype(np.float32) / 255
    a = np.where(f == 0, 0, np.where(f == 1, 0.45, 1.0)).astype(np.float32); rgb[f == 1] = 0
    return rgb, a, gx, gy
def put(img, rgb, a, gx, gy, x, y):
    x0, y0 = int(x - gx), int(y - gy); h, w = a.shape
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - a[..., None]) + rgb * a[..., None]
    return img
D = 1; G.W, G.H = 640, 420; BG = G.ground(); frames = []
plan = [(G1, 8, 24, 'repos'), (G1, 0, 36, 'marche'), (G2, 0, 20, 'attaque'), (G1, 24, 8, 'touché'), (G1, 32, 14, 'mort'), (G1, 40, 10, 'mort')]
x, y = 420.0, 230.0
for B, base, n, cap in plan:
    for k in range(n):
        if base == 0 and B is G1:
            a = math.radians(D * 45); x += -math.sin(a) * 4.5; y += math.cos(a) * 3.4
        nfr = len(B[2][base + D])
        kk = min(k, nfr - 1) if base in (32, 24) else k
        img = put(BG.copy(), *frame(B, base + D, kk), x, y)
        frames.append(np.clip(G.caption(img, 'Manti-drake noir : ' + cap), 0, 1))
G.FPS = 12
G.save(frames, GIF); print('ok', len(frames))
