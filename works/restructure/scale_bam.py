"""Scales a BAM V1 (or BAMC): every frame resized by FACTOR, its centre with
it; palette, cycles and lookup table kept as they are (nearest-neighbour on
the palette indices, so the palette's colours and alpha stay exact).
Used for the Cloud (2026-12-01): 15 ft. instead of 20 ft., so its explosion
animations at 75 %:
  scale_bam.py <in.bam> <out.bam> 0.75
"""
import struct, sys, zlib
from PIL import Image


def scale(src, dst, factor):
    d = open(src, 'rb').read()
    if d[:4] == b'BAMC':
        d = zlib.decompress(d[12:])
    nf, nc, ck = struct.unpack_from('<HBB', d, 8)
    fo, po, lo = struct.unpack_from('<III', d, 12)
    cycles = d[fo + nf * 12: fo + nf * 12 + nc * 4]
    pal = d[po:po + 1024]
    nl = max([struct.unpack_from('<HH', cycles, 4 * c)[0] + struct.unpack_from('<HH', cycles, 4 * c)[1] for c in range(nc)] + [0])
    lookup = d[lo:lo + nl * 2]
    frames = []
    for i in range(nf):
        w, h, cx, cy, off = struct.unpack_from('<HHhhI', d, fo + 12 * i)
        rle = not (off & 0x80000000); off &= 0x7fffffff
        px = bytearray(); p = off
        while len(px) < w * h:
            b = d[p]; p += 1
            if rle and b == ck:
                px += bytes([b]) * (d[p] + 1); p += 1
            else:
                px.append(b)
        if w * h <= 1:
            frames.append((w, h, cx, cy, bytes(px[:w * h]))); continue
        im = Image.frombytes('P', (w, h), bytes(px[:w * h]))
        nw, nh = max(1, round(w * factor)), max(1, round(h * factor))
        im = im.resize((nw, nh), Image.NEAREST)
        frames.append((nw, nh, round(cx * factor), round(cy * factor), im.tobytes()))
    fo2 = 0x18; co2 = fo2 + nf * 12; po2 = co2 + nc * 4; lo2 = po2 + 1024; do2 = lo2 + len(lookup)
    out = bytearray(b'BAM V1  ' + struct.pack('<HBBIII', nf, nc, ck, fo2, po2, lo2))
    data = bytearray()
    for w, h, cx, cy, px in frames:
        out += struct.pack('<HHhhI', w, h, cx, cy, (do2 + len(data)) | 0x80000000); data += px
    out += cycles + pal + lookup + data
    open(dst, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(bytes(out), 9))


if __name__ == '__main__':
    scale(sys.argv[1], sys.argv[2], float(sys.argv[3]))
