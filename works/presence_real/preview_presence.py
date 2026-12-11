"""Preview: the aura on the disciple, enemies around (inside and outside the
10 ft.), looping 3 times. Usage: preview_presence.py out.gif"""
import sys
from PIL import Image, ImageDraw
from presence import aura, W, H, CX, CY, RX, RY
out = sys.argv[1]
A = aura()
WW, HH = W + 200, H + 80
ox, oy = 100, 40
def base():
    im = Image.new('RGBA', (WW, HH), (61, 51, 38, 255)); d = ImageDraw.Draw(im)
    for (x, y) in ((ox + CX - 95, oy + CY - 30), (ox + CX + 80, oy + CY + 45), (ox + CX + 190, oy + CY - 60)):
        d.ellipse((x - 14, y - 6, x + 14, y + 6), outline=(200, 60, 60)); d.rectangle((x - 7, y - 60, x + 7, y), fill=(90, 90, 140))
    return im
frames = []
for k in range(3 * len(A)):
    im = base(); x, y = ox + CX, oy + CY
    d = ImageDraw.Draw(im)
    d.rectangle((x - 7, y - 60, x + 7, y), fill=(120, 60, 120))
    im.alpha_composite(Image.fromarray(A[k % len(A)]), (ox, oy))
    frames.append(im.convert('RGB').resize((WW * 2, HH * 2), Image.LANCZOS))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
frames[5].save(out.replace('.gif', '_f.png')); print('ok', len(frames))
