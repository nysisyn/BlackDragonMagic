import sys, glob; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import bamread, numpy as np
from PIL import Image
from recolor import recolor_palette
BG = (40, 44, 38)
def cells(bam, variant, k=0):
    frs, pal, cyc, tr = bamread.read(bam)
    if variant: pal = recolor_palette(pal.astype(np.float64), variant)
    out = []
    for c in range(len(cyc)):
        f, gx, gy = frs[cyc[c][k % len(cyc[c])]]
        rgb = pal[f][..., :3].copy(); rgb[f == 0] = BG; rgb[f == 1] = (25, 27, 24)
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)); cv = Image.new('RGB', (170, 170), BG)
        cv.paste(im, (85 - gx, 145 - gy)); out.append(cv.crop((15, 25, 155, 165)))
    return out
rows = [cells('../../bam/nyhdsc.bam', v) for v in (None, 'bone', 'acid')]
W, H = 140, 140
sheet = Image.new('RGB', (W * 5, H * 3), BG)
for j, r in enumerate(rows):
    for i, c in enumerate(r): sheet.paste(c, (i * W, j * H))
sheet.resize((W * 5 * 3, H * 3 * 3), Image.NEAREST).save('variantes.png'); print('ok')
