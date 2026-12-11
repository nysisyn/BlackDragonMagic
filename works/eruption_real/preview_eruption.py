"""Preview: the disciple, enemies and an ally around him; the back layer
under the creatures, the front layer over them; creatures caught pushed back
when the wave reaches them (as Wing Buffet). Usage: preview_eruption.py out.gif"""
import math, sys
from PIL import Image, ImageDraw
from eruption import eruption, W, H, CX, CY, RX, RY, PXF, PYF, _radius
out = sys.argv[1]
B, F = eruption()
WW, HH = W + 160, H + 60
ox, oy = 80, 30
# (x ft, y ft, colour, pushed)
crea = [(-9, -6, (90, 90, 140), True), (8, 5, (90, 90, 140), True), (3, -13, (90, 90, 140), False),
        (-5, 9, (70, 140, 90), True), (24, -4, (90, 90, 140), False)]
frames = []
for i in range(len(B) + 8):
    k = min(i, len(B) - 1)
    im = Image.new('RGBA', (WW, HH), (61, 51, 38, 255))
    if i < len(B): im.alpha_composite(Image.fromarray(B[k]), (ox, oy))
    d = ImageDraw.Draw(im)
    pts = [(ox + CX, oy + CY, (120, 60, 120))]
    for (fx, fy, c, pushed) in crea:
        r = math.hypot(fx, fy); dist = 0
        if pushed and r <= 20 and _radius(i) >= r:
            dist = min(12.0, (_radius(i) - r) * 1.5)
        ux, uy = fx / r, fy / r
        pts.append((ox + CX + (fx + ux * dist) * PXF, oy + CY + (fy + uy * dist) * PYF, c))
    for (x, y, c) in sorted(pts, key=lambda p: p[1]):
        d.ellipse((x - 14, y - 6, x + 14, y + 6), outline=(200, 200, 200)); d.rectangle((x - 7, y - 60, x + 7, y), fill=c)
    if i < len(B): im.alpha_composite(Image.fromarray(F[k]), (ox, oy))
    frames.append(im.convert('RGB').resize((WW * 3 // 2, HH * 3 // 2), Image.LANCZOS))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (frames[0].width * 2, frames[0].height * 2))
for n, i in enumerate((3, 8, 14, 26)):
    sheet.paste(frames[i], ((n % 2) * frames[0].width, (n // 2) * frames[0].height))
sheet.resize((frames[0].width, frames[0].height)).save(out.replace('.gif', '_sheet.png')); print('ok', len(frames))
