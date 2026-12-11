"""Preview: the game's skull hovering (SKLT, its shadow SHSKULL: extract them
from the game into this folder first), then the
acid burst, on a ground with the 20-ft. area drawn faintly.
Usage: preview_burst.py out.gif"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'line_breath', 'source'))
from bamlib import Bam
from burst import burst, W, H, CX, CY, RX, RY, Z0, PZF
out = sys.argv[1]
sk = Bam.load(os.path.join(HERE, 'sklt.bam')); sh = Bam.load(os.path.join(HERE, 'shskull.bam'))
skf = [Image.fromarray(np.asarray(sk.rgba(i)).astype(np.uint8), 'RGBA') for i in sk.cycles[0]]
shf = Image.fromarray(np.asarray(sh.rgba(0)).astype(np.uint8), 'RGBA')
B = burst()
def base():
    im = Image.new('RGBA', (W, H), (61, 51, 38, 255)); d = ImageDraw.Draw(im)
    d.ellipse((CX - RX, CY - RY, CX + RX, CY + RY), outline=(95, 85, 70))
    for (x, y) in ((CX - 150, CY - 40), (CX + 120, CY + 70), (CX + 40, CY - 130)):   # creatures
        d.ellipse((x - 14, y - 6, x + 14, y + 6), outline=(200, 60, 60)); d.rectangle((x - 7, y - 60, x + 7, y), fill=(90, 90, 140))
    return im
frames = []
for i in range(12):
    im = base(); im.alpha_composite(shf, (CX - 5, CY - 5))
    f = skf[i % len(skf)]; im.alpha_composite(f, (CX - 12, int(CY - Z0 * PZF) - 12)); frames.append(im)
for fr in B:
    im = base(); im.alpha_composite(Image.fromarray(fr), (0, 0)); frames.append(im)
frames = [f.convert('RGB').resize((W * 2, H * 2), Image.LANCZOS) for f in frames]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (W * 4, H * 4))
for k, i in enumerate((8, 14, 20, 32)):
    sheet.paste(frames[i], ((k % 2) * W * 2, (k // 2) * H * 2))
sheet.resize((W * 2, H * 2)).save(out.replace('.gif', '_sheet.png')); print('ok', len(frames))
