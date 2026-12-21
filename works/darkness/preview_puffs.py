"""Preview of the remade Darkness clouds: the puffs scattered and restarted
in a 15-ft. area, as the engine does with a spread animation (approximation:
a fixed number of puffs, each at a random point with a random cycle)."""
import sys, math
import numpy as np
from PIL import Image
sys.path.insert(0, '.')
import puffs
cyc = puffs.cycles()
W, H, CX, CY, R = 700, 520, 350, 300, 192
rng = np.random.default_rng(1)
ground = Image.new('RGBA', (W, H), (90, 78, 58, 255))
from PIL import ImageDraw
d = ImageDraw.Draw(ground); d.rectangle((CX + 33, CY - 40, CX + 47, CY + 20), fill=(90, 90, 140)); d.rectangle((CX + 280, CY - 70, CX + 294, CY - 10), fill=(90, 90, 140))
slots = []
for k in range(26):
    a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.random()) * 0.95
    c = int(rng.integers(1, 6)); slots.append([CX + math.cos(a) * r * R, CY + math.sin(a) * r * R * 0.75, c, int(rng.integers(0, len(cyc[c])))])
frames = []
for t in range(120):
    g = ground.copy()
    for s in sorted(slots, key=lambda s: s[1]):
        x, y, c, f = s
        g.alpha_composite(cyc[c][f], (int(x - puffs.GX), int(y - puffs.GY)))
        s[3] += 1
        if s[3] >= len(cyc[c]):
            a = rng.uniform(0, 2 * math.pi); r = math.sqrt(rng.random()) * 0.95
            s[0], s[1] = CX + math.cos(a) * r * R, CY + math.sin(a) * r * R * 0.75
            s[2] = int(rng.integers(1, 6)); s[3] = 0
    frames.append(g.convert('RGB'))
frames[0].save(sys.argv[1], save_all=True, append_images=frames[1:], duration=67, loop=0)
s = Image.new('RGB', (W * 2, H)); s.paste(frames[30], (0, 0)); s.paste(frames[100], (W, 0)); s.save(sys.argv[1].replace('.gif', '.png'))
print('ok')
