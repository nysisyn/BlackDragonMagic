"""Slows a BAM's animation: each frame shown <factor> times in its cycles
(the frame lookup table repeated; no frame added). The original is kept as
works/slow_bam/<name>.bam the first time.
Usage: slow_bam.py <bam path> <factor>
"""
import os, shutil, struct, sys, zlib
path, k = sys.argv[1], int(sys.argv[2])
keep = os.path.join(os.path.dirname(__file__), '..', 'slow_bam', os.path.basename(path))
os.makedirs(os.path.dirname(keep), exist_ok=True)
if not os.path.exists(keep):
    shutil.copy(path, keep)
d = open(keep, 'rb').read()
packed = d[:4] == b'BAMC'
d = bytearray(zlib.decompress(d[12:]) if packed else d)
nf, nc = struct.unpack_from('<HB', d, 8); fo, po, lo = struct.unpack_from('<III', d, 12)
cyc = [struct.unpack_from('<HH', d, fo + 12 * nf + 4 * i) for i in range(nc)]
nlut = max(n + s for n, s in cyc) if cyc else 0
lut = [struct.unpack_from('<H', d, lo + 2 * i)[0] for i in range(nlut)]
new_lut, new_cyc = [], []
for n, s in cyc:
    new_cyc.append((n * k, len(new_lut)))
    for v in lut[s:s + n]:
        new_lut += [v] * k
# rebuild: header, frame entries, cycles, palette, new lut, then the frame data (offsets moved)
head = d[:fo + 12 * nf]
data_start = min(struct.unpack_from('<I', d, fo + 12 * i + 8)[0] & 0x7fffffff for i in range(nf))
old_tail = d[data_start:]
new = bytearray(d[:0x18])
fo2 = 0x18; po2 = fo2 + 12 * nf + 4 * nc; lo2 = po2 + 1024; ds2 = lo2 + 2 * len(new_lut)
struct.pack_into('<III', new, 0x0c, fo2, po2, lo2)
shift = ds2 - data_start
for i in range(nf):
    w, h, cx, cy, off = struct.unpack_from('<HHhhI', d, fo + 12 * i)
    flag = off & 0x80000000; off &= 0x7fffffff
    new += struct.pack('<HHhhI', w, h, cx, cy, (off + shift) | flag)
for n, s in new_cyc:
    new += struct.pack('<HH', n, s)
new += d[po:po + 1024]
new += b''.join(struct.pack('<H', v) for v in new_lut)
new += old_tail
out = (b'BAMCV1  ' + struct.pack('<I', len(new)) + zlib.compress(bytes(new), 9)) if packed else bytes(new)
open(path, 'wb').write(out)
print(os.path.basename(path), cyc, '->', new_cyc)
