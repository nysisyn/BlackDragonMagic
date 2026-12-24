import sys, importlib
import numpy as np
from PIL import Image
mods = sys.argv[1].split(','); out = sys.argv[2]
spec = [('SP', 'cemw1ca', 0, 20, 0), ('SP', 'cemw1ca', 0, 28, 2), ('CA', 'cemw1ca', 9, 2, 4)]
rows = []
for m in mods:
    B = importlib.import_module(m)
    row = Image.new('RGB', (3 * 130 * 4, 130 * 4), (61, 51, 38))
    for j, (act, name, cyc, k, d) in enumerate(spec):
        seq = B.sequence(act, name, cyc, d, {})
        img = seq[k % len(seq)][0]
        a = img[..., 3:] >= 0.5
        rgb = np.where(a, img[..., :3], np.array([61, 51, 38]) / 255)
        t = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
        row.paste(t.crop((B.FX - 65, B.FY - 110, B.FX + 65, B.FY + 20)).resize((520, 520), Image.NEAREST), (j * 520, 0))
    rows.append(row)
s = Image.new('RGB', (1560, 520 * len(rows)))
for i, r in enumerate(rows): s.paste(r, (0, i * 520))
s.save(out)
