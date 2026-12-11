"""Preview: the slow ball flying to its point, the burst, and the acid over
the creatures caught. Usage: preview_ball.py d out.gif"""
import math, os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'skull_trap'))
import burst as B
from ball import orb, coat, OX, OY, OZ, CX, CY
d = int(sys.argv[1]); out = sys.argv[2]
B.Z0 = OZ / B.PZF
a = math.radians(d * 22.5); ux, uy = -math.sin(a) * B.PXF, math.cos(a) * B.PYF
W, H = 1000, 760
px, py = W / 2 + ux * 9, H / 2 + 40 + uy * 9            # the point, 18 ft from the caster
cx0, cy0 = px - ux * 30, py - uy * 30
crea = [(px - 90, py - 30), (px + 70, py + 55), (px + 20, py - 120), (px + 290, py - 20)]   # the last one outside
inside = [((x - px) / B.RX) ** 2 + ((y - py) / B.RY) ** 2 <= 1 for x, y in crea]
O = orb(d); X = B.burst(smoky=True); C = coat()
def base():
    im = Image.new('RGBA', (W, H), (61, 51, 38, 255)); dr = ImageDraw.Draw(im)
    dr.ellipse((px - B.RX, py - B.RY, px + B.RX, py + B.RY), outline=(95, 85, 70))
    dr.ellipse((cx0 - 14, cy0 - 6, cx0 + 14, cy0 + 6), outline=(60, 200, 60)); dr.rectangle((cx0 - 7, cy0 - 60, cx0 + 7, cy0), fill=(120, 60, 120))
    for (x, y) in crea:
        dr.ellipse((x - 14, y - 6, x + 14, y + 6), outline=(200, 60, 60)); dr.rectangle((x - 7, y - 60, x + 7, y), fill=(90, 90, 140))
    return im
frames = []
NT = 30                                                  # slow
for i in range(NT):
    f = (i + 1) / NT; x, y = cx0 + (px - cx0) * f, cy0 + (py - cy0) * f
    im = base(); im.alpha_composite(Image.fromarray(O[i % len(O)]), (int(x - OX), int(y - OY))); frames.append(im)
for j, fr in enumerate(X):
    im = base()
    im.alpha_composite(Image.fromarray(fr), (int(px - B.CX), int(py - B.CY)))
    k = j - 3
    if 0 <= k < len(C):
        for (x, y), ins in zip(crea, inside):
            if ins: im.alpha_composite(Image.fromarray(C[k]), (int(x - CX), int(y - CY)))
    frames.append(im)
frames = [f.convert('RGB').resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS) for f in frames]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (W * 3, H * 3))
for k, i in enumerate((12, NT + 4, NT + 12, NT + 24)):
    sheet.paste(frames[i], ((k % 2) * W * 3 // 2, (k // 2) * H * 3 // 2))
sheet.resize((W * 3 // 2, H * 3 // 2)).save(out.replace('.gif', '_sheet.png')); print('ok', len(frames))
