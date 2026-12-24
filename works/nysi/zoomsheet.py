"""Zoomed sheet: 5 directions x (stand, attack mid, conjure, walk), x3, for comparing versions."""
import sys, importlib
import numpy as np
from PIL import Image
B = importlib.import_module(sys.argv[1] if len(sys.argv) > 1 else 'build_nysi')
out = sys.argv[2] if len(sys.argv) > 2 else '/tmp/sheet.png'
rows = []
for act, name, cyc, k in (('SD', 'cemw1g1', 9, 0), ('A1', 'cemw1a1', 0, 6), ('SP', 'cemw1ca', 0, 20), ('WK', 'cemw1g11', 0, 3)):
    row = Image.new('RGB', (5 * 150, 150), (61, 51, 38))
    for j, d in enumerate((0, 2, 4, 6, 8)):
        seq = B.sequence(act, name, cyc, d, {})
        img = seq[k % len(seq)][0]
        t = Image.new('RGBA', (B.CW, B.CH), (61, 51, 38, 255)); t.alpha_composite(Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), 'RGBA'))
        row.paste(t.convert('RGB').crop((B.FX - 75, B.FY - 125, B.FX + 75, B.FY + 25)), (j * 150, 0))
    rows.append(row)
s = Image.new('RGB', (750, 600))
for i, r in enumerate(rows): s.paste(r, (0, i * 150))
s.resize((1500, 1200), Image.NEAREST).save(out)
