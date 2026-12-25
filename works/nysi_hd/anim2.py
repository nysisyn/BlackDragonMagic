"""GIF: the first step (recoloured) and the second (no sword, masculine), from
the built BAMs in out/."""
import sys; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import bamread, numpy as np
from PIL import Image
from recolor import recolor_palette
BG = (40, 44, 38)
def load(path, variant):
    frs, pal, cyc, tr = bamread.read(path)
    if variant: pal = recolor_palette(pal.astype(np.float64), variant)
    return frs, pal, cyc
def img(B, c, k):
    frs, pal, cyc = B; f, gx, gy = frs[cyc[c][k % len(cyc[c])]]
    rgb = pal[f][..., :3].astype(np.float64).copy(); rgb[f == 0] = BG; rgb[f == 1] = (25, 27, 24)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), gx, gy
seq = [('wk', 0, 16), ('sc', 0, 15), ('a1', 1, 15), ('ca', 0, 15), ('wk', 2, 16), ('a2', 2, 15), ('wk', 4, 16), ('a1', 3, 15)]
frames = []
for act, c, n in seq:
    O = load(f'../../bam/nyhd{act}.bam', 'acid'); A = load(f'out/nynd{act}.bam', None)
    for k in range(n):
        cv = Image.new('RGB', (360, 200), BG)
        for j, B in enumerate((O, A)):
            im, gx, gy = img(B, c, k); cv.paste(im, (90 + j * 180 - gx, 170 - gy))
        frames.append(cv.resize((1080, 600), Image.NEAREST))
frames[0].save('nysi_demidragon_v2.gif', save_all=True, append_images=frames[1:], duration=80, loop=0)
sel = [frames[i] for i in (5, 20, 37, 52, 66)]
sheet = Image.new('RGB', (1080, 600 * len(sel)))
for i, f in enumerate(sel): sheet.paste(f, (0, 600 * i))
sheet.resize((540, 300 * len(sel))).save('/tmp/v2sheet.png'); print(len(frames))
