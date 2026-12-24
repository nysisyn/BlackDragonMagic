import sys, math, os
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/previews')
import game_preview as G
import compose as C
D = int(sys.argv[1]) if len(sys.argv) > 1 else 2
stand = C.compose_seq('cemw1g1', 9 + D, D, 'stand')
walk = C.compose_seq('cemw1g11', 0 + D, D, 'walk')
G.W, G.H = 560, 380
BG = G.ground(); frames = []
def put(img, f, x, y):
    x0, y0 = int(x - C.FX), int(y - C.FY)
    a = f[..., 3:]; h, w = a.shape[:2]
    img[y0:y0 + h, x0:x0 + w] = img[y0:y0 + h, x0:x0 + w] * (1 - a) + f[..., :3] * a
    return img
for k in range(24):
    img = put(BG.copy(), stand[k % len(stand)], 400, 230); frames.append(np.clip(G.caption(img, 'Nysi : repos'), 0, 1))
a = math.radians(D * 22.5); vx, vy = -math.sin(a) * 1.0, math.cos(a) * 0.75
for k in range(40):
    x, y = 400 + vx * 4.2 * k, 230 + vy * 4.2 * k
    img = put(BG.copy(), walk[k % len(walk)], x, y); frames.append(np.clip(G.caption(img, 'Nysi : marche'), 0, 1))
G.FPS = 12
G.save(frames, f'/home/claude/nysi_model/test_d{D}.gif'); print('ok')
from PIL import Image
sheet = Image.new('RGB', (C.CW * 6, C.CH), (61, 51, 38))
for i, f in enumerate([stand[0], stand[6], walk[0], walk[2], walk[5], walk[7]]):
    t = Image.new('RGBA', (C.CW, C.CH), (61, 51, 38, 255)); t.alpha_composite(Image.fromarray((f * 255).astype(np.uint8), 'RGBA'))
    sheet.paste(t.convert('RGB'), (i * C.CW, 0))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save('/tmp/nysi_sheet.png')
