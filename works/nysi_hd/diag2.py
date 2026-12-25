import sys; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import bamread, numpy as np
from PIL import Image
from masculine import transform, hsv_pal
from recolor import recolor_palette
out = []
for name, c, k in (('nyhdsc', 0, 0), ('nyhdsc', 2, 0), ('nyhda1', 1, 7), ('nyhdwk', 2, 5), ('nyhdwk', 3, 5), ('nyhdca', 0, 8), ('nyhdwk', 0, 3)):
    frs, pal, cyc, tr = bamread.read(f'../../bam/{name}.bam'); H = hsv_pal(pal)
    f, gx, gy = frs[cyc[c][k]]
    p2 = recolor_palette(pal.astype(np.float64), 'acid')
    a = p2[f][..., :3].copy(); a[f == 0] = 40; a[f == 1] = 20
    img, sh = transform(f, pal, H)
    b = (img[..., :3] * 255); b[img[..., 3] < 0.5] = 40; b[sh] = 20
    both = np.concatenate([a, np.full((f.shape[0], 6, 3), 40), b], 1).astype(np.uint8)
    out.append(Image.fromarray(both).resize((both.shape[1] * 3, both.shape[0] * 3), Image.NEAREST))
W = sum(o.width for o in out) + 10 * len(out); Hh = max(o.height for o in out)
sheet = Image.new('RGB', (W, Hh), (40, 40, 40)); x = 0
for o in out: sheet.paste(o, (x, 0)); x += o.width + 10
sheet.save('/tmp/diag2.png'); print(sheet.size)
