"""Preview: the glob flying from the caster to the target, then the splash."""
import sys, math
import numpy as np
from PIL import Image, ImageDraw
from spit import glob, splash, mouth, GX, GY, SX, SY, MX, MY
d = int(sys.argv[1]); out = sys.argv[2]
a = math.radians(d * 22.5); ux, uy = -math.sin(a) * 16, math.cos(a) * 12
W, H = 760, 560
cx0, cy0 = 380 - ux * 12, 300 - uy * 12            # caster; the target 24 ft. away
tx, ty = cx0 + ux * 24, cy0 + uy * 24
g = glob(d); s = splash(); m = mouth(d)
def base():
    im = Image.new('RGBA', (W, H), (61, 51, 38, 255)); dr = ImageDraw.Draw(im)
    for (x, y, c) in ((cx0, cy0, (120, 60, 120)), (tx, ty, (90, 90, 140))):
        dr.ellipse((x - 14, y - 6, x + 14, y + 6), outline=(60, 200, 60)); dr.rectangle((x - 7, y - 60, x + 7, y), fill=c)
    return im
frames = []
NT = 12
for i in range(NT):
    f = (i + 1) / NT; x, y = cx0 + (tx - cx0) * f, cy0 + (ty - cy0) * f
    im = base()
    if i < len(m): im.alpha_composite(Image.fromarray(m[i]), (int(cx0 - MX), int(cy0 - MY)))
    im.alpha_composite(Image.fromarray(g[i % len(g)]), (int(x - GX), int(y - GY))); frames.append(im)
for j, fr in enumerate(s):
    im = base()
    if NT + j < len(m): im.alpha_composite(Image.fromarray(m[NT + j]), (int(cx0 - MX), int(cy0 - MY)))
    im.alpha_composite(Image.fromarray(fr), (int(tx - SX), int(ty - SY))); frames.append(im)
frames = [f.convert('RGB').resize((W * 2, H * 2), Image.LANCZOS) for f in frames]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (W * 2 * 2, H * 2 * 2))
for k, i in enumerate((3, 7, NT + 4, NT + 11)):
    sheet.paste(frames[i], ((k % 2) * W * 2, (k // 2) * H * 2))
sheet.save(out.replace('.gif', '_sheet.png')); print('ok', len(frames))
