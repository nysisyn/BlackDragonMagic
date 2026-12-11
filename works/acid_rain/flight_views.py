import math, sys
import numpy as np
from PIL import Image, ImageDraw
import rain, orb
from flight import draw_orb, H_FLY
from stream import _stamp, GREEN, HOT, DARK, DKGREEN
def render(NX, NY, TX, TY, CW, CH):
    SS = 2
    rb, rg = rain.patch()
    rnd = np.random.default_rng(1)
    inst = []
    for i in range(16):
        a = rnd.uniform(0, 2 * math.pi); r = math.sqrt(rnd.uniform(0, 1))
        inst.append((int(TX + math.cos(a) * r * 190), int(TY + math.sin(a) * r * 140), int(rnd.integers(0, 20))))
    def paste(can, gl, b, g, x, y):
        h, w = g.shape[:2]
        ys, xs = slice(max(0, y), min(CH, y + h)), slice(max(0, x), min(CW, x + w))
        if ys.start >= ys.stop or xs.start >= xs.stop: return
        bb = b[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]
        can[ys, xs] = can[ys, xs] * (1 - bb[..., 3:]) + bb[..., :3]
        gl[ys, xs] += g[ys.start - y:ys.stop - y, xs.start - x:xs.stop - x]
    RISE, FLY = 6, 14
    burst_b, burst_g = orb.orb()
    burst_b, burst_g = burst_b[orb.RISE:], burst_g[orb.RISE:]
    B0 = RISE + FLY; START = B0 + 4
    imgs = []
    for t in range(B0 + len(burst_b) + 46):
        can = np.zeros((CH, CW, 3), np.float32); can[:] = (0.24, 0.20, 0.15); gl = np.zeros_like(can)
        cb = np.zeros((CH * SS, CW * SS, 4), np.float32); cg = np.zeros((CH * SS, CW * SS, 3), np.float32)
        if t < RISE:                                       # rises from the mouth
            k = t / (RISE - 1); z = 40 + (H_FLY - 40) * (1 - (1 - k) ** 2)
            draw_orb(cb, cg, NX * SS, (NY - z) * SS, 7 + 4 * k, t, SS)
            _stamp(cb, NX * SS, NY * SS, 9 * SS, DARK, 0.3, False, flat=2.2)
        elif t < B0:                                       # flies high to above the target
            k = (t - RISE) / FLY
            gx, gy = NX + (TX - NX) * k, NY + (TY - NY) * k
            dx, dy = TX - NX, TY - NY; n = math.hypot(dx, dy)
            draw_orb(cb, cg, gx * SS, (gy - H_FLY) * SS, 11 + 3 * k, t, SS, trail=(dx / n, dy / n))
            _stamp(cb, gx * SS, gy * SS, 10 * SS, DARK, 0.3, False, flat=2.2)          # its shadow
        a = cb.reshape(CH, SS, CW, SS, 4).mean(axis=(1, 3)); g = cg.reshape(CH, SS, CW, SS, 3).mean(axis=(1, 3))
        if t >= START:
            tr = t - START
            for x0, y0, s0 in sorted(inst, key=lambda v: v[1]):
                if tr < s0: continue
                f = ((tr - s0) // 2) % rain.N
                paste(can, gl, rb[f], rg[f], x0 - rain.GX, y0 - rain.GY)
        if B0 <= t < B0 + len(burst_b):
            # the burst drawn at the orb's height: orb.TOP above its ground point -> shift so it is H_FLY above
            paste(can, gl, burst_b[t - B0], burst_g[t - B0], TX - orb.GX, TY - orb.GY + (orb.TOP - H_FLY))
        can = can * (1 - a[..., 3:]) + a[..., :3]; gl += np.clip(g, -1, 1)
        im = Image.fromarray((np.clip(can + gl, 0, 1) * 255).astype(np.uint8))
        d = ImageDraw.Draw(im); d.ellipse((TX - 200, TY - 150, TX + 200, TY + 150), outline=(120, 100, 80))
        d.rectangle((NX - 6, NY - 50, NX + 6, NY), fill=(150, 90, 150))
        imgs.append(im)
    return imgs

if __name__ == '__main__':
    views = [('Est', 60, 380, 470, 380), ('Ouest', 640, 380, 230, 380), ('Nord', 350, 590, 350, 250),
             ('Sud', 350, 170, 350, 430), ('Nord-est', 80, 560, 470, 310), ('Sud-ouest', 620, 240, 230, 430)]
    CW, CH = 700, 620
    allf = [render(nx, ny, tx, ty, CW, CH) for _, nx, ny, tx, ty in views]
    n = min(len(f) for f in allf)
    grid = []
    for i in range(n):
        g = Image.new('RGB', (CW * 3, CH * 2))
        for j, f in enumerate(allf):
            g.paste(f[i], ((j % 3) * CW, (j // 3) * CH))
            ImageDraw.Draw(g).text(((j % 3) * CW + 10, (j // 3) * CH + 8), views[j][0], fill=(240, 240, 240), font_size=28)
        grid.append(g)
    grid = [g.resize((g.width * 3 // 4, g.height * 3 // 4), Image.LANCZOS) for g in grid]
    grid[0].save(sys.argv[1], save_all=True, append_images=grid[1:], duration=67, loop=0)
    grid[22].save(sys.argv[1].replace('.gif', '.png')); print('ok', n)
