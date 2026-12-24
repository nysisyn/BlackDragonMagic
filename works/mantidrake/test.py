import sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, '/home/claude/blackdragonmagic/works/previews')
import manti as M
tiles = []
for d8 in (0, 1, 2, 3, 4):
    fs = M.frames('mwlfg1', 8 + d8)            # stand
    img, sh = M.draw_frame(*fs[0], d8, 0.0)
    a = img[..., 3:] >= 0.5; rgb = np.where(a, img[..., :3], np.array([61, 51, 38]) / 255)
    rgb[sh] = rgb[sh] * 0.55
    tiles.append(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).crop((40, 30, 260, 230)))
s = Image.new('RGB', (220 * 5, 200))
for i, t in enumerate(tiles): s.paste(t, (i * 220, 0))
s.resize((s.width * 2, s.height * 2), Image.NEAREST).save('/tmp/manti.png')
