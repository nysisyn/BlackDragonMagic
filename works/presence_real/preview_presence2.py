"""Preview of the vapour in volume: the back layer under the creatures, then
the creatures, the drips and puddle (aura's liquid), the front layer.
Usage: preview_presence2.py out.gif"""
import sys
from PIL import Image, ImageDraw
from presence import vapour, aura, W, H, CX, CY
out = sys.argv[1]
B, F = vapour()
L = aura(mist=False)                     # the drips and the puddle
WW, HH = W + 200, H + 80
ox, oy = 100, 40
crea = [(ox + CX - 95, oy + CY - 30), (ox + CX + 80, oy + CY + 45), (ox + CX + 190, oy + CY - 60)]
frames = []
for k in range(3 * len(B)):
    i = k % len(B)
    im = Image.new('RGBA', (WW, HH), (61, 51, 38, 255)); d = ImageDraw.Draw(im)
    im.alpha_composite(Image.fromarray(B[i]), (ox, oy)); d = ImageDraw.Draw(im)
    x, y = ox + CX, oy + CY
    for (cx, cy) in sorted(crea + [(x, y)], key=lambda p: p[1]):
        d.ellipse((cx - 14, cy - 6, cx + 14, cy + 6), outline=(200, 60, 60) if (cx, cy) != (x, y) else (60, 200, 60))
        d.rectangle((cx - 7, cy - 60, cx + 7, cy), fill=(90, 90, 140) if (cx, cy) != (x, y) else (120, 60, 120))
    im.alpha_composite(Image.fromarray(L[i]), (ox, oy))
    im.alpha_composite(Image.fromarray(F[i]), (ox, oy))
    frames.append(im.convert('RGB').resize((WW * 2, HH * 2), Image.LANCZOS))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
frames[6].save(out.replace('.gif', '_f.png')); print('ok', len(frames))
