import math, sys
import numpy as np
from PIL import Image, ImageDraw
import rain, orb
rb, rg = rain.patch(); ob, og = orb.orb()
rnd = np.random.default_rng(1)
CW, CH = 560, 520; cx0, cy0 = 280, 360
inst = []
for i in range(16):
    a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.uniform(0, 1))
    inst.append((int(cx0 + math.cos(a) * r * 190), int(cy0 + math.sin(a) * r * 140), int(rnd.integers(0, 20))))
def paste(can, gl, b, g, x, y):
    h, w = g.shape[:2]
    ys, xs = slice(max(0, y), min(CH, y + h)), slice(max(0, x), min(CW, x + w))
    bb = b[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]
    can[ys, xs] = can[ys, xs] * (1 - bb[..., 3:]) + bb[..., :3]
    gl[ys, xs] += g[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]
NO = len(ob); START = orb.RISE + 4
imgs = []
for t in range(NO + 50):
    can = np.zeros((CH, CW, 3), np.float32); can[:] = (0.24, 0.20, 0.15); gl = np.zeros_like(can)
    if t >= START:
        tr = t - START
        for x0, y0, s0 in sorted(inst, key=lambda v: v[1]):
            if tr < s0: continue
            f = ((tr - s0) // 2) % rain.N
            paste(can, gl, rb[f], rg[f], x0 - rain.GX, y0 - rain.GY)
    if t < NO:
        paste(can, gl, ob[t], og[t], cx0 - orb.GX, cy0 - orb.GY)
    im = Image.fromarray((np.clip(can + gl, 0, 1) * 255).astype(np.uint8))
    d = ImageDraw.Draw(im); d.ellipse((cx0 - 200, cy0 - 150, cx0 + 200, cy0 + 150), outline=(120, 100, 80))
    d.rectangle((cx0 + 120 - 6, cy0 - 50, cx0 + 120 + 6, cy0), fill=(120, 110, 140))
    imgs.append(im.resize((CW * 2, CH * 2), Image.LANCZOS))
imgs[0].save(sys.argv[1], save_all=True, append_images=imgs[1:], duration=67, loop=0)
sh = Image.new('RGB', (CW * 2 * 4, CH * 2))
for j, i in enumerate((6, 13, 17, 40)): sh.paste(imgs[i], (j * CW * 2, 0))
sh.thumbnail((1600, 500)); sh.save(sys.argv[1].replace('.gif', '.png')); print('ok')
