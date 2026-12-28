"""Dragon Claws (monk): the icon of the old branch's Dragon Claw (NY#TCLB*, orange) in the
acid green of the mod's breath, as NY#ACLW*; the portrait icon NY#ACLWD is drawn from it."""
import struct, os
from PIL import Image
M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'bam')
def shade(r, g, b, acid):                      # orange (blue far under red) -> acid, as bright
    if r > 60 and r - b > 40 and g - b > 5:
        k = max(r, g) / 255
        return tuple(min(255, round(c * k)) for c in acid)
    return r, g, b
def recolour(src, dst, acid):
    d = bytearray(open(os.path.join(M, src), 'rb').read()); assert d[:8] == b'BAM V1  '
    p = struct.unpack_from('<I', d, 16)[0]
    for i in range(1, 256):
        b, g, r = d[p+4*i:p+4*i+3]; r, g, b = shade(r, g, b, acid); d[p+4*i:p+4*i+3] = bytes((b, g, r))
    open(os.path.join(M, dst), 'wb').write(d)
def frame(src):
    d = open(os.path.join(M, src), 'rb').read(); ci = d[11]; fo, po, lo = struct.unpack_from('<III', d, 12)
    w, h, x, y, o = struct.unpack_from('<HHhhI', d, fo); rle = not o >> 31; o &= 0x7fffffff; px = []
    while len(px) < w*h:
        v = d[o]; o += 1
        if rle and v == ci: px += [ci]*(d[o]+1); o += 1
        else: px.append(v)
    im = Image.new('RGBA', (w, h))
    im.putdata([(0, 0, 0, 0) if v == 0 else (d[po+4*v+2], d[po+4*v+1], d[po+4*v], 255) for v in px[:w*h]]); return im
def bam(im, dst):
    q = im.convert('RGB').quantize(250); pal = q.getpalette()[:750]; pal += [0]*(750-len(pal)); A = im.getchannel('A').tobytes(); I = q.tobytes()
    data = bytes(0 if A[k] < 100 else I[k]+1 for k in range(len(I)))
    P = b'\0\xff\0\0' + b''.join(bytes((pal[3*i+2], pal[3*i+1], pal[3*i], 0)) for i in range(250)) + bytes(4*5)
    out = b'BAM V1  ' + struct.pack('<HBBIII', 1, 1, 0, 24, 40, 40+1024) + struct.pack('<HHhhI', im.width, im.height, 0, 0, (1066) | 1 << 31) + struct.pack('<HH', 1, 0) + P + struct.pack('<H', 0) + data
    open(os.path.join(M, dst), 'wb').write(out)
BRIGHT, RSI = (238, 244, 58), (206, 212, 31)   # the breath's own, in each set
for s in 'bc': recolour(f'ny#tclb{s}.bam', f'ny#aclw{s}.bam', BRIGHT)
for s in 'abc': recolour(f'rsi/ny#tclb{s}.bam', f'rsi/ny#aclw{s}.bam', RSI)
im = frame('ny#aclwc.bam'); im = im.crop(im.getchannel('A').getbbox()).resize((13, 13), Image.LANCZOS)
bam(im, 'ny#aclwd.bam')
