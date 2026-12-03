"""Plant Growth (NY#SPLG), level 3, Alteration, 2026-12-02: roots burst
around the caster, 20 ft., for 1 turn (Entangle's ENTANG2.PRO, works/pool/
entang2_bg2ee.pro: centred on the caster, 10 pulses, one a round; darker:
colour 0x218 = gradient 54, a dark swamp green, instead of 65). Each pulse,
every creature in the roots, ally or enemy, the caster too: movement 50%
(opcode 126, type 2) for 7 seconds, renewed while it stays (opcode 321
first); no save, no damage, magic resistance ignored (it is the ground).
Swamp Stride makes the disciple immune (opcode 206 NY#SPLG, tpa/
transformations.tpa).
Visual (2026-12-03, distinct from Entangle with Entangle's own roots): the
projectile draws no Entangle burst any more (explosion effect 0xFE, as the
Darkness) but
  - a ring of tall roots NY#SPLGR (ring animation 0x230): Entangle's
    SPENTAAI.BAM 1.5x, bursting out to the edge, a palisade;
  - a carpet of small roots NY#SPLGS (spread animation 0x228): SPENTACI.BAM,
    sprouting scattered and again elsewhere, at random speeds (extended
    flags 0x16: random speed, start scattered, repeat scattering);
  - no bush in the centre (the disciple stands there);
  - peat brown-black: the BAMs' green made brown, their dark glow made
    see-through with the palette alpha (EE), so they need no blending and
    stay visible on dark ground. Sources works/plant/spentaa?.bam (BG2EE). Icons NY#SPLGB / C (RSI art, works/icons/rsi/
ny#splg_*; ordinary ones by works/restructure/art_icons.py).
Usage: build_plant_growth.py [mod]
"""
import os, struct, sys, zlib
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import mk_eff
P = lambda *a: os.path.join(MOD, *a)

p = bytearray(open(P('works', 'pool', 'entang2_bg2ee.pro'), 'rb').read())
p[0x218] = 54; p[0x216] = 10; struct.pack_into('<H', p, 0x210, 90)
p[0x217] = 0xFE
p[0x21c:0x224] = bytes(8)
p[0x228:0x230] = b'NY#SPLGS'; p[0x230:0x238] = b'NY#SPLGR'
struct.pack_into('<I', p, 0x240, 0x16)
open(P('pro', 'ny#splgp.pro'), 'wb').write(p)

s = bytearray(open(P('spl', 'ny#sdrk.spl'), 'rb').read())      # a level 2 Alteration (Darkness)
ho = struct.unpack_from('<I', s, 0x64)[0]
h = bytearray(s[ho:ho + 0x28]); base = bytearray(s[:ho])
struct.pack_into('<I', base, 0x34, 3); struct.pack_into('<I', base, 0x18, 0x400)
base[0x3a:0x42] = b'NY#SPLGC'; h[0x04:0x0c] = b'NY#SPLGB'
h[0x0c] = 5; struct.pack_into('<H', h, 0x0e, 0); struct.pack_into('<H', h, 0x10, 1)
struct.pack_into('<H', h, 0x12, 3); struct.pack_into('<H', h, 0x26, 3030)
def eff(op, **kw):
    e = mk_eff(op, **kw); e[0x0d] = 0; return e
fx = [eff(321, tg=2, tm=1, res='NY#SPLG'), eff(126, tg=2, p1=50, p2=2, du=7)]
struct.pack_into('<HH', h, 0x1e, len(fx), 0)
struct.pack_into('<HI', base, 0x68, 1, ho + 0x28)
open(P('spl', 'ny#splg.spl'), 'wb').write(bytes(base) + bytes(h) + b''.join(bytes(e) for e in fx))


def read_bam(path):
    d = open(path, 'rb').read()
    if d[:4] == b'BAMC': d = zlib.decompress(d[12:])
    nf, nc, tr, fo, po, lo = struct.unpack_from('<HBBIII', d, 8)
    pal = [struct.unpack_from('<BBBB', d, po + i * 4) for i in range(256)]
    cyc = [struct.unpack_from('<HH', d, fo + nf * 12 + c * 4) for c in range(nc)]
    nl = max(n + s for n, s in cyc)
    lut = [struct.unpack_from('<H', d, lo + i * 2)[0] for i in range(nl)]
    frames = []
    for f in range(nf):
        w, h, cx, cy, dat = struct.unpack_from('<HHhhI', d, fo + f * 12)
        rle = not (dat >> 31); i = dat & 0x7fffffff; px = bytearray()
        while len(px) < w * h:
            b = d[i]; i += 1
            if rle and b == tr: px += bytes([tr]) * (d[i] + 1); i += 1
            else: px.append(b)
        frames.append([w, h, cx, cy, bytes(px[:w * h])])
    return tr, pal, cyc, lut, frames


def write_bam(path, pal, cyc, lut, frames):
    n = len(frames); fo = 0x18; po = fo + n * 12 + len(cyc) * 4; lo = po + 1024
    do = lo + len(lut) * 2
    hdr = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, len(cyc), 0, fo, po, lo)
    fr = bytearray(); data = bytearray()
    for w, h, cx, cy, px in frames:
        enc = bytearray(); i = 0
        while i < len(px):
            if px[i] == 0:
                j = i
                while j < len(px) and px[j] == 0 and j - i < 256: j += 1
                enc += bytes((0, j - i - 1)); i = j
            else: enc.append(px[i]); i += 1
        fr += struct.pack('<HHhhI', w, h, cx, cy, do + len(data)); data += enc
    out = hdr + fr + b''.join(struct.pack('<HH', *c) for c in cyc)
    out += b''.join(bytes((b, g, r, a)) for b, g, r, a in pal) + b''.join(struct.pack('<H', x) for x in lut) + data
    open(path, 'wb').write(out)


def peat(path, out, scale=1.0):
    tr, pal, cyc, lut, frames = read_bam(path)
    newpal = [(0, 255, 0, 0)] * 256; remap = list(range(256))
    for i, (b, g, r, _) in enumerate(pal):
        if i == tr: remap[i] = 0; continue
        l = (r * 299 + g * 587 + b * 114) / 1000 / 255
        a = int(255 * min(1, max(0, (l - 0.12) * 1.9)) ** 1.2)
        if a < 10 or i == 0: remap[i] = 0; continue
        newpal[i] = (int(8 + l * 34), int(15 + l * 80), int(18 + l * 95), 255 if a >= 250 else a)
    newpal[0] = (0, 255, 0, 0)
    res = []
    for w, h, cx, cy, px in frames:
        px = bytes(remap[p] for p in px)
        if scale != 1.0 and w * h:
            im = Image.frombytes('L', (w, h), px)
            w2, h2 = max(1, round(w * scale)), max(1, round(h * scale))
            px = im.resize((w2, h2), Image.NEAREST).tobytes(); w, h = w2, h2
            cx, cy = round(cx * scale), round(cy * scale)
        res.append([w, h, cx, cy, px])
    write_bam(out, newpal, cyc, lut, res)


peat(os.path.join(HERE, 'spentaci.bam'), P('bam', 'ny#splgs.bam'))
peat(os.path.join(HERE, 'spentaai.bam'), P('bam', 'ny#splgr.bam'), 1.5)
print('ok')
