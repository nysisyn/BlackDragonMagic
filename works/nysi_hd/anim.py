"""GIF: the half black dragon, original and in Nysi's colours, walking,
attacking and casting (SW and NW)."""
import sys; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import bamread, numpy as np
from PIL import Image
from recolor import recolor_palette
BG = (40, 44, 38)
def load(name, variant):
    frs, pal, cyc, tr = bamread.read(f'../../bam/{name}.bam')
    if variant: pal = recolor_palette(pal.astype(np.float64), variant)
    return frs, pal, cyc
def img(B, c, k):
    frs, pal, cyc = B; f, gx, gy = frs[cyc[c][k % len(cyc[c])]]
    rgb = pal[f][..., :3].copy(); rgb[f == 0] = BG; rgb[f == 1] = (25, 27, 24)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)), gx, gy
seq = [('nyhdwk', 1, 24), ('nyhda1', 1, 15), ('nyhdca', 1, 15), ('nyhdsp', 1, 15), ('nyhdwk', 3, 24), ('nyhda2', 3, 15)]
frames = []
for name, c, n in seq:
    O, A = load(name, None), load(name, 'acid')
    for k in range(n):
        cv = Image.new('RGB', (360, 190), BG)
        for j, B in enumerate((O, A)):
            im, gx, gy = img(B, c, k); cv.paste(im, (90 + j * 180 - gx, 160 - gy))
        frames.append(cv.resize((720, 380), Image.NEAREST))
frames[0].save('nysi_demidragon.gif', save_all=True, append_images=frames[1:], duration=80, loop=0)
print(len(frames))
