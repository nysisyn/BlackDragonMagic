"""Preview of V4. GIF: three directions (front, three quarters, side) on a dark
ground (top) and a light one (bottom), rest / walk / casting then release.
Still sheet: one row per action, four directions (the last from behind).
ACTS and DIRS choose others, OUT the files' name, Z the scale."""
import sys, os; sys.path.insert(0, '../animate_breath'); sys.path.insert(0, '.')
import numpy as np
from PIL import Image
import build_v4 as B
DARK, LIGHT = np.array([0.16, 0.17, 0.15]), np.array([0.62, 0.59, 0.50])
Z = int(os.environ.get('Z', 3)); OUT = os.environ.get('OUT', 'nysi_v4')
X0, Y0, X1, Y1 = [int(x) for x in os.environ.get('CROP', '45,33,185,185').split(',')]
acts = dict((a[0], a) for a in B.G1 + B.G2)
def pic(fr, bg):
    img, sh = fr; img = img[Y0:Y1, X0:X1]; sh = sh[Y0:Y1, X0:X1]
    a = (img[..., 3:] >= 0.5).astype(float)                    # as in the game: no half-transparency
    rgb = bg * np.ones(img.shape[:2] + (3,)); rgb[sh] = bg * 0.55
    return Image.fromarray((np.clip(rgb * (1 - a) + img[..., :3] * a, 0, 1) * 255).astype(np.uint8))
dirs = [int(x) for x in os.environ.get('DIRS', '0,2,4,8').split(',')]
seqact = os.environ.get('ACTS', 'SD,WK,SP,CA').split(',')
rep = {'SD': 2, 'WK': 3, 'SC': 2, 'TW': 2, 'GH': 2}; pick = {'SD': 0.3, 'WK': 0.25, 'SP': 0.75, 'CA': 0.6, 'A1': 0.6, 'A2': 0.62, 'A3': 0.6, 'A4': 0.62, 'A5': 0.6, 'GH': 0.5, 'DE': 0.95, 'GU': 0.45, 'SL': 0.4}
w, h = X1 - X0, Y1 - Y0; frames = []; sheet = Image.new('RGB', (w * len(dirs), h * len(seqact)))
for r, act in enumerate(seqact):
    a, name, cyc = acts[act]; S = [B.sequence(a, name, cyc, d, {}) for d in dirs]; n = len(S[0])
    for s in S:
        for k, (img, sh) in enumerate(s):
            m = img[..., 3] > 0.5; e = np.concatenate([m[:Y0].ravel(), m[Y1:].ravel(), m[:, :X0].ravel(), m[:, X1:].ravel()]).sum()
            if e: print('cut', act, k, e)
    for i in range(n * rep.get(act, 1)):
        im = Image.new('RGB', (w * 3, h * 2))
        for j in range(3):
            for q, bg in enumerate((DARK, LIGHT)): im.paste(pic(S[j][i % n], bg), (j * w, q * h))
        frames.append(im.resize((im.width * Z, im.height * Z), 0))
    for j, s in enumerate(S): sheet.paste(pic(s[int(pick.get(act, 0.5) * n)], LIGHT if j % 2 else DARK), (j * w, r * h))
pal = frames[0].copy(); mix = Image.new('RGB', (frames[0].width, frames[0].height * 3))
for q, k in enumerate((0, len(frames) * 4 // 5, len(frames) - 5)): mix.paste(frames[k], (0, q * frames[0].height))
P = mix.quantize(255, method=Image.Quantize.MAXCOVERAGE, dither=0); fr = [f.quantize(palette=P, dither=0) for f in frames]
fr[0].save(OUT + '.gif', save_all=True, append_images=fr[1:], duration=80, loop=0)
sheet.resize((sheet.width * 4, sheet.height * 4), 0).save(OUT + '.png'); print(len(frames), sheet.size)
