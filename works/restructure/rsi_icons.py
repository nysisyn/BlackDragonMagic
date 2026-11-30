"""Icons in the Remastered Spell Icons (Renegade0) format, installed instead
of ours when that mod is installed (NY#ICON_B_FROM_C, lib/ny#core.tpa):
  <spell>A.BAM  2 frames, 42 and 52 px, one cycle
  <spell>B.BAM  2 frames, 90 and 38 px, one cycle each (90, then 38)
  <spell>C.BAM  1 frame, 80 px
palettes with alpha (EE), frames not RLE-compressed, as the mod's own BAMs.
From works/icons/rsi/<spell>_A_42.png, _A_52, _B_90, _B_38, _C_80; written
to bam/rsi/.
Usage: rsi_icons.py <spell, e.g. ny#blin> [mod] [scale, e.g. 0.75: shrinks the
  motif and centres it; RSI motifs are about 55-62 px wide in the 90 frame]
"""
import os, struct, sys
from PIL import Image
SPELL = sys.argv[1].lower()
MOD = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', '..')
P = lambda *a: os.path.join(MOD, *a)


def reduce(images, n):
    import numpy as np
    from collections import Counter
    cnt = Counter(p for i in images for p in i.get_flattened_data() if p[3] > 0)
    uniq = np.array(list(cnt), float); w = np.array([cnt[tuple(int(v) for v in c)] for c in uniq], float)
    cen = uniq[np.argsort(-w)[:n]].copy()
    for _ in range(25):
        lab = np.argmin(((uniq[:, None, :] - cen[None]) ** 2).sum(2), 1)
        for k in range(len(cen)):
            m = lab == k
            if m.any():
                cen[k] = (uniq[m] * w[m, None]).sum(0) / w[m].sum()
    lab = np.argmin(((uniq[:, None, :] - cen[None]) ** 2).sum(2), 1)
    cols = [tuple(int(round(v)) for v in c[:3]) + (max(1, int(round(c[3]))),) for c in cen]
    idx = {tuple(int(v) for v in u): int(l) + 1 for u, l in zip(uniq, lab)}
    return cols, idx


def write(path, images, cycles):
    # exact palette: every distinct RGBA of the frames (no quantising: mixing
    # with the transparent pixels darkened the edges); index 0 = transparent.
    # In EE a palette alpha of 0 means opaque, so real alphas are kept >= 1.
    cols = sorted({p for i in images for p in i.get_flattened_data() if p[3] > 0})
    if len(cols) > 255:
        # too many: 255 colours chosen among the visible pixels only
        # (k-means in RGBA; the transparent ones would darken the edges)
        cols, idx = reduce(images, 255)
    else:
        idx = {c: k + 1 for k, c in enumerate(cols)}
    pal = [(0, 255, 0, 0)] + cols + [(0, 0, 0, 0)] * (255 - len(cols))
    frames = [(i.width, i.height, bytes(idx[p] if p[3] > 0 else 0 for p in i.get_flattened_data()))
              for i in images]
    nf, nc = len(frames), len(cycles)
    lut = [k for c in cycles for k in c]
    fo = 0x18; po = fo + nf * 12 + nc * 4; lo = po + 1024; do = lo + len(lut) * 2
    out = bytearray(b'BAM V1  ' + struct.pack('<HBBIII', nf, nc, 0, fo, po, lo))
    data = bytearray()
    for w, h, px in frames:
        out += struct.pack('<HHhhI', w, h, 0, 0, (do + len(data)) | 0x80000000); data += px
    start = 0
    for c in cycles:
        out += struct.pack('<HH', len(c), start); start += len(c)
    out += b''.join(struct.pack('<BBBB', b, g, r, a) for r, g, b, a in pal)
    out += b''.join(struct.pack('<H', v) for v in lut) + data
    open(path, 'wb').write(out)


SCALE = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0


def img(s):
    im = Image.open(P('works', 'icons', 'rsi', f'{SPELL}_{s}.png')).convert('RGBA')
    if SCALE == 1.0:
        return im
    # single-colour motif: resample the alpha only, keep the colour exact
    box = im.getchannel('A').getbbox()
    a = im.getchannel('A').crop(box)
    w, h = max(1, round(a.width * SCALE)), max(1, round(a.height * SCALE))
    a = a.resize((w, h), Image.LANCZOS)
    r, g, b, _ = max(im.get_flattened_data(), key=lambda p: p[3])
    out = Image.new('RGBA', im.size, (0, 0, 0, 0))
    motif = Image.new('RGBA', (w, h), (r, g, b, 255)); motif.putalpha(a)
    out.paste(motif, ((im.width - w) // 2, (im.height - h) // 2))
    return out
# the RSI files overwrite any mod file of the same name (NY#BRAIA was the
# Rain's rain animation): refuse if one exists
for s in 'abc':
    for d in os.listdir(P()):
        if os.path.isdir(P(d)) and d not in ('works', '.git') and \
                os.path.exists(P(d, SPELL + s + '.bam')) and d != 'bam':
            sys.exit(f'{d}/{SPELL}{s}.bam exists')
    if s == 'a' and os.path.exists(P('bam', SPELL + 'a.bam')):
        sys.exit(f'bam/{SPELL}a.bam exists: it would be overwritten by the RSI icon')
os.makedirs(P('bam', 'rsi'), exist_ok=True)
write(P('bam', 'rsi', SPELL + 'a.bam'), [img('A_42'), img('A_52')], [[0, 1]])
write(P('bam', 'rsi', SPELL + 'b.bam'), [img('B_90'), img('B_38')], [[0], [1]])
write(P('bam', 'rsi', SPELL + 'c.bam'), [img('C_80')], [[0]])
print('ok')
