"""Acid death (2026-12-03): the visual of a creature killed by Nysi's acid.

The game's acid death (opcode 13 type 0, given by lethal acid damage) has no
visual. So the acid spells put on their target, for as long as they burn, a
contingency (opcode 232, condition 16 Die()) casting NY#ACDD when it dies:
  - NY#ACDD.SPL: plays the VVC NY#ACDD on the spot (opcode 215, mode 1);
  - NY#ACDD.VVC: the game's acid splash SHACID.VVC (blended, its sizzling
    sound EFF_M68) with the BAM NY#ACDD;
  - NY#ACDD.BAM: drawn here - a pool of acid spreading under the body,
    bubbles bursting in it, green fumes rising, then fading (36 frames,
    15 fps: 2.4 s).
The contingency itself is added at install (tpa/breath.tpa), first on Acid
Spit only (prototype).
Usage: build_acid_death.py [mod]
"""
import os, sys, struct, random, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from iemodel import Res, mk_eff
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)

W, H, CX, CY = 140, 110, 70, 84        # CY: the ground under the body
N = 36
ACID = (206, 212, 31)                  # the breaths' acid yellow
FUME = (70, 120, 25)


def frames():
    rnd = random.Random(13)
    bubbles = []                       # (start, x, y, size)
    for f in range(3, 26):
        for _ in range(3):
            a = rnd.random() * 2 * math.pi; d = rnd.random() ** 0.6
            bubbles.append((f, math.cos(a) * d * 0.8, math.sin(a) * d * 0.8, rnd.uniform(1.5, 4.0)))
    fumes = []                         # (start, x, drift, size)
    for f in range(2, 28):
        for _ in range(2):
            fumes.append((f, rnd.uniform(-0.8, 0.8), rnd.uniform(-0.4, 0.4), rnd.uniform(5, 10)))
    noise = Image.effect_noise((W, H), 60).filter(ImageFilter.GaussianBlur(2))
    out = []
    for f in range(N):
        grow = min(1.0, (f + 1) / 9.0)
        fade = 1.0 if f < 24 else max(0.0, (N - f) / 12.0)
        rx = 44 * (1 - (1 - grow) ** 2); ry = rx * 0.42
        im = Image.new('RGB', (W, H)); dr = ImageDraw.Draw(im)
        # the pool: brighter at its rim (the acid eating the ground)
        if rx > 1:
            pool = Image.new('L', (W, H)); pd = ImageDraw.Draw(pool)
            for k in range(8, 0, -1):
                v = int((60 + 18 * (8 - k) if k > 2 else 150) * fade)
                pd.ellipse([CX - rx * k / 8, CY - ry * k / 8, CX + rx * k / 8, CY + ry * k / 8], fill=v)
            pool = pool.filter(ImageFilter.GaussianBlur(1.5))
            pool = Image.composite(pool, Image.new('L', (W, H)),
                                   noise.point(lambda p: 255 if p > 95 else 170))
            im.paste(Image.new('RGB', (W, H), ACID), mask=pool)
            dr = ImageDraw.Draw(im)
        # fumes
        for s, x, dx, sz in fumes:
            t = f - s
            if 0 <= t < 14:
                life = t / 14.0
                fx = CX + x * rx + dx * t * 2; fy = CY - 4 - t * 3.2
                r = sz * (0.6 + life)
                v = (1 - life) * min(1, t / 3) * 0.9 * fade
                blob = Image.new('L', (W, H)); ImageDraw.Draw(blob).ellipse([fx - r, fy - r * 0.8, fx + r, fy + r * 0.8], fill=int(255 * v))
                blob = blob.filter(ImageFilter.GaussianBlur(3))
                im = Image.fromarray(np.clip(np.asarray(im, 'int32') + np.asarray(FUME, 'int32') *
                                             np.asarray(blob, 'int32')[..., None] // 255, 0, 255).astype('uint8'))
        dr = ImageDraw.Draw(im)
        # bubbles: they swell, then burst into a ring
        for s, x, y, sz in bubbles:
            t = f - s
            bx = CX + x * rx; by = CY + y * ry
            if 0 <= t < 4:
                r = sz * (t + 1) / 4
                c = tuple(int(v * fade) for v in (150, 170, 30))
                dr.ellipse([bx - r, by - r * 0.8, bx + r, by + r * 0.8], fill=c)
                dr.point((bx - r * 0.3, by - r * 0.4), fill=tuple(int(v * fade) for v in (255, 255, 160)))
            elif t == 4:
                r = sz * 1.4
                dr.ellipse([bx - r, by - r * 0.8, bx + r, by + r * 0.8], outline=tuple(int(v * fade) for v in (240, 250, 90)))
        out.append(im)
    return out


def quantize(ims):
    strip = Image.new('RGB', (W, H * len(ims)))
    for i, im in enumerate(ims): strip.paste(im, (0, i * H))
    q = strip.quantize(255, dither=Image.Dither.NONE)
    pal = q.getpalette()[:255 * 3]
    idx = bytes(p + 1 for p in q.tobytes())
    # near-black -> transparent index 0
    dark = {i + 1 for i in range(255) if sum(pal[i * 3:i * 3 + 3]) < 18}
    idx = bytes(0 if p in dark else p for p in idx)
    pal = [(0, 0, 0)] + [tuple(pal[i * 3:i * 3 + 3]) for i in range(255)]
    return pal, [idx[i * W * H:(i + 1) * W * H] for i in range(len(ims))]


def rle(px):
    o = bytearray(); i = 0
    while i < len(px):
        if px[i] == 0:
            j = i
            while j < len(px) and px[j] == 0 and j - i < 256: j += 1
            o += bytes((0, j - i - 1)); i = j
        else:
            o.append(px[i]); i += 1
    return bytes(o)


def write_bam(path, pal, data):
    n = len(data)
    fo = 0x18; co = fo + n * 12; po = co + 4; lo = po + 1024; do = lo + n * 2
    b = bytearray(b'BAM V1  ') + struct.pack('<HBBIII', n, 1, 0, fo, po, lo)
    blobs = bytearray(); fr = bytearray()
    for d in data:
        fr += struct.pack('<HHhhI', W, H, CX, CY, (do + len(blobs)) & 0x7fffffff)
        blobs += rle(d)
    b += fr + struct.pack('<HH', n, 0)
    for r, g, bl in pal: b += bytes((bl, g, r, 0))
    b += b''.join(struct.pack('<H', i) for i in range(n)) + blobs
    open(path, 'wb').write(b)


def main():
    ims = frames()
    pal, data = quantize(ims)
    write_bam(P('bam', 'ny#acdd.bam'), pal, data)
    v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
    v[0x20] &= ~4                             # drawn at the creature's feet, not raised by its height
    v[0x08:0x10] = b'NY#ACDD\0'
    open(P('vvc', 'ny#acdd.vvc'), 'wb').write(v)
    r = Res(P('spl', 'ny#km4.spl'))
    r.base[0x08:0x0c] = struct.pack('<i', -1); r.base[0x50:0x54] = struct.pack('<i', -1)
    r.glob = []
    hb = r.heads[0][0]
    r.heads = [[hb, [mk_eff(215, tg=1, p2=1, tm=1, res='NY#ACDD')]]]
    r.save(P('spl', 'ny#acdd.spl'))
    # NY#ACDC (2026-12-03): the contingency itself, cast by the target on
    # itself (opcode 146 at level h in Acid Reflux's header h): header h lasts
    # 6 s per 3 levels (+ 2 s margin); the previous one removed first, so a
    # second spit refreshes it instead of failing ("cannot cast multiple
    # instances of the same contingency"), and a failure no more blocks the spit
    r = Res(P('spl', 'ny#km4.spl'))
    r.base[0x08:0x0c] = struct.pack('<i', -1); r.base[0x50:0x54] = struct.pack('<i', -1)
    r.glob = []
    h0 = r.heads[0][0]; r.heads = []
    for h in range(1, 8):
        hb = bytearray(h0); struct.pack_into('<H', hb, 0x10, h)
        r.heads.append([hb, [mk_eff(321, tg=1, tm=1, res='NY#ACDC'),
                             mk_eff(232, tg=1, tm=0, du=6 * h + 2, p2=16, res='NY#ACDD')]])
    r.save(P('spl', 'ny#acdc.spl'))
    # preview on a dark ground
    prev = []
    for im in ims:
        g = Image.new('RGB', (W, H), (52, 46, 38))
        prev.append(Image.fromarray(np.clip(np.asarray(g, 'int32') + np.asarray(im, 'int32'), 0, 255).astype('uint8')))
    return prev


if __name__ == '__main__':
    prev = main()
    if os.environ.get('PREVIEW'):
        d = os.environ['PREVIEW']; os.makedirs(d, exist_ok=True)
        for i, im in enumerate(prev): im.resize((W * 3, H * 3), Image.LANCZOS).save(f'{d}/f{i:02d}.png')
