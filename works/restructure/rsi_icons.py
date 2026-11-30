"""Icons in the Remastered Spell Icons (Renegade0) format, installed instead
of ours when that mod is installed (NY#ICON_B_FROM_C, lib/ny#core.tpa):
  <spell>A.BAM  2 frames, 42 and 52 px, one cycle
  <spell>B.BAM  2 frames, 90 and 38 px, one cycle each (90, then 38)
  <spell>C.BAM  1 frame, 80 px
palettes with alpha (EE), frames not RLE-compressed, as the mod's own BAMs.
From works/icons/rsi/<spell>_A_42.png, _A_52, _B_90, _B_38, _C_80; written
to bam/rsi/.
Usage: rsi_icons.py <spell, e.g. ny#blin> [mod]
"""
import os, struct, sys
from PIL import Image
SPELL = sys.argv[1].lower()
MOD = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(__file__), '..', '..')
P = lambda *a: os.path.join(MOD, *a)


def write(path, images, cycles):
    # one palette (255 colours with alpha + transparent index 0) for all frames
    strip = Image.new('RGBA', (sum(i.width for i in images), max(i.height for i in images)))
    x = 0
    for i in images:
        strip.paste(i, (x, 0)); x += i.width
    q = strip.quantize(colors=255, method=Image.FASTOCTREE, dither=Image.NONE)
    qpal = q.getpalette('RGBA')[:255 * 4]
    pal = [(0, 255, 0, 0)] + [tuple(qpal[k:k + 4]) for k in range(0, len(qpal), 4)]
    pal += [(0, 0, 0, 0)] * (256 - len(pal))
    frames = []
    for i in images:
        qi = i.quantize(palette=q, dither=Image.NONE) if False else None
        px = []
        src = i.load()
        cache = {}
        for yy in range(i.height):
            for xx in range(i.width):
                r, g, b, a = src[xx, yy]
                if a == 0:
                    px.append(0); continue
                key = (r, g, b, a)
                if key not in cache:
                    best = min(range(1, 256), key=lambda k: (pal[k][0] - r) ** 2 + (pal[k][1] - g) ** 2
                               + (pal[k][2] - b) ** 2 + (pal[k][3] - a) ** 2)
                    cache[key] = best
                px.append(cache[key])
        frames.append((i.width, i.height, bytes(px)))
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


img = lambda s: Image.open(P('works', 'icons', 'rsi', f'{SPELL}_{s}.png')).convert('RGBA')
os.makedirs(P('bam', 'rsi'), exist_ok=True)
write(P('bam', 'rsi', SPELL + 'a.bam'), [img('A_42'), img('A_52')], [[0, 1]])
write(P('bam', 'rsi', SPELL + 'b.bam'), [img('B_90'), img('B_38')], [[0], [1]])
write(P('bam', 'rsi', SPELL + 'c.bam'), [img('C_80')], [[0]])
print('ok')
