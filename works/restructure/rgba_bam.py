"""write_rgba_bam: RGBA frames (PIL) -> BAM V1 with the palette alpha (EE),
index 0 transparent, RLE on index 0. Shared by the drawn effects."""
import struct
from PIL import Image


def write_rgba_bam(path, W, H, GX, GY, cycles):
    """cycles: lists of RGBA frames -> BAM V1, palette alpha (EE)."""
    allf = [f for c in cycles for f in c]
    strip = Image.new('RGBA', (W, H * len(allf)))
    for i, f in enumerate(allf): strip.paste(f, (0, i * H))
    q = strip.quantize(255, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
    pal = q.getpalette('RGBA')[:255 * 4]
    idx = bytes(0 if pal[p * 4 + 3] < 8 else p + 1 for p in q.tobytes())
    n = len(allf); fo = 0x18; po = fo + n * 12 + len(cycles) * 4; lo = po + 1024; do = lo + n * 2
    out = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cycles), 0, fo, po, lo)
    fr = bytearray(); data = bytearray(); fs = W * H
    for k in range(n):
        px = idx[k * fs:(k + 1) * fs]; enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', W, H, GX, GY, do + len(data)); data += enc
    start = 0
    for c in cycles: out_c = struct.pack('<HH', len(c), start); start += len(c); fr += out_c
    out += fr + bytes((0, 255, 0, 0))
    for i in range(255):
        r, g, b, a = pal[i * 4:i * 4 + 4]
        out += bytes((b, g, r, 255 if a >= 250 else max(a, 1)))
    out += b''.join(struct.pack('<H', i) for i in range(n)) + data
    open(path, 'wb').write(out)
