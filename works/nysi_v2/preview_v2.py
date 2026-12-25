"""Preview of V2: stand (SD), guard (SC), walk (WK), cast (SP, CA), attack
(A1) in directions S, SW, W, NW; GIF and a still sheet."""
import sys, os; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import build_v2 as B
BG = np.array([0.16, 0.17, 0.15])
acts = dict((a[0], a) for a in B.G1 + B.G2)
CX0, CY0, CX1, CY1 = 30, 45, 190, 185                          # around the character
def to_img(img, sh):
    img = img[CY0:CY1, CX0:CX1]; sh = sh[CY0:CY1, CX0:CX1]
    rgb = BG * np.ones(img.shape[:2] + (3,))
    rgb[sh] = BG * 0.55
    rgb = rgb * (1 - img[..., 3:]) + img[..., :3] * img[..., 3:]
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
dirs = [int(x) for x in os.environ.get('DIRS', '0,2,4,6').split(',')]
seqact = os.environ.get('ACTS', 'SD,WK,SC,SP,A1').split(',')
frames = []; still = []
for act in seqact:
    a, name, cyc = acts[act]
    seqs = [B.sequence(a, name, cyc, d, {}) for d in dirs]
    n = max(len(s) for s in seqs)
    for i in range(n):
        row = Image.new('RGB', ((CX1 - CX0) * len(dirs), CY1 - CY0))
        for j, s in enumerate(seqs):
            img, sh = s[i % len(s)]; row.paste(to_img(img, sh), (j * (CX1 - CX0), 0))
        frames.append(row.resize((row.width * 3, row.height * 3), Image.NEAREST))
        if i == n // 3: still.append(row)
    print(act, n, flush=True)
frames[0].save('nysi_v2.gif', save_all=True, append_images=frames[1:], duration=90, loop=0)
sh = Image.new('RGB', (still[0].width, still[0].height * len(still)))
for k, r in enumerate(still): sh.paste(r, (0, k * r.height))
sh.resize((sh.width * 3, sh.height * 3), Image.NEAREST).save('nysi_v2.png')
