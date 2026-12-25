import sys; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import build_v3 as B
BG = np.array([0.16, 0.17, 0.15])
acts = dict((a[0], a) for a in B.G1 + B.G2)
cells = []
for spec in sys.argv[1:]:
    act, d, i = spec.split(':'); a, name, cyc = acts[act]
    img, sh = B.sequence(a, name, cyc, int(d), {})[int(i)]
    rgb = BG * np.ones(img.shape[:2] + (3,)); rgb[sh] = BG * 0.55
    rgb = rgb * (1 - img[..., 3:]) + img[..., :3] * img[..., 3:]
    im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).crop(tuple(int(x) for x in __import__('os').environ.get('CROP','70,60,150,170').split(',')))
    cells.append(im.resize((im.width * int(__import__('os').environ.get('Z','5')), im.height * int(__import__('os').environ.get('Z','5'))), Image.NEAREST))
sheet = Image.new('RGB', (sum(c.width for c in cells), cells[0].height))
x = 0
for c in cells: sheet.paste(c, (x, 0)); x += c.width
sheet.save('/tmp/zv2.png'); print(sheet.size)
