import sys, colorsys; sys.path.insert(0, '../animate_breath')
import bamread, numpy as np
from PIL import Image
def hsv_pal(pal):
    return np.array([colorsys.rgb_to_hsv(*(p[:3] / 255)) for p in pal])
out = []
for name, c, k in (('nyhdsc', 0, 0), ('nyhdsc', 1, 0), ('nyhdsc', 2, 0), ('nyhda1', 1, 7), ('nyhdwk', 3, 5)):
    frs, pal, cyc, tr = bamread.read(f'../../bam/{name}.bam'); H = hsv_pal(pal)
    f, gx, gy = frs[cyc[c][k]]
    rgb = pal[f][..., :3].copy(); rgb[f == 0] = 40; rgb[f == 1] = 20
    h, s, v = H[f][..., 0], H[f][..., 1], H[f][..., 2]
    cool = (f > 1) & (h > 0.42) & (h < 0.85) & (s > 0.05)
    pale = (f > 1) & ((h < 0.2) | (h > 0.9)) & (s < 0.40) & (v > 0.38) & ~cool
    m = rgb.copy(); m[cool] = (60, 120, 255); m[pale] = (255, 80, 200)
    both = np.concatenate([rgb, m], 1).astype(np.uint8)
    out.append(Image.fromarray(both).resize((both.shape[1] * 3, both.shape[0] * 3), Image.NEAREST))
W = sum(o.width for o in out); Hh = max(o.height for o in out)
sheet = Image.new('RGB', (W, Hh), (40, 40, 40)); x = 0
for o in out: sheet.paste(o, (x, 0)); x += o.width
sheet.save('/tmp/diag.png'); print(sheet.size)
