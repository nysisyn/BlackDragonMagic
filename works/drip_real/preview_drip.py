"""Preview: Nysi bites a creature, the acid runs down it (zoomed x3).
Usage: preview_drip.py out.gif"""
import sys
from PIL import Image, ImageDraw
from drip import drip, DW, DH, DX, DY
out = sys.argv[1]
D = drip(side=-1)                    # bitten on its side towards Nysi
WW, HH = 240, 170
tx, ty = 150, 150; nx, ny = 95, 150
frames = []
for i in range(len(D) + 6):
    im = Image.new('RGBA', (WW, HH), (61, 51, 38, 255)); d = ImageDraw.Draw(im)
    for (x, y, c) in ((nx, ny, (120, 60, 120)), (tx, ty, (90, 90, 140))):
        d.ellipse((x - 14, y - 6, x + 14, y + 6), outline=(200, 200, 200)); d.rectangle((x - 8, y - 64, x + 8, y), fill=c)
    if i < len(D): im.alpha_composite(Image.fromarray(D[i]), (tx - DX, ty - DY))
    frames.append(im.convert('RGB').resize((WW * 3, HH * 3), Image.LANCZOS))
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (WW * 6, HH * 6))
for n, i in enumerate((2, 8, 16, 24)):
    sheet.paste(frames[i], ((n % 2) * WW * 3, (n // 2) * HH * 3))
sheet.resize((WW * 3, HH * 3)).save(out.replace('.gif', '_sheet.png')); print('ok')
