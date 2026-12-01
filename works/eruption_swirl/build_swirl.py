"""Eruption: acid swirling around the disciple (instead of the explosion).
The breaths' own puffs: the yellow explosion puffs of the Dragon Disciple's
breath (SPBDRAE2, BG2EE, drawn blended) and their black puffs NY#BDBS (the
Cone's / Ball's), each puff playing its own animation, on 3 spiral arms that
turn clockwise and spread to 20 ft.; seen in perspective (vertical radius
halved). They start R_MIN px from the disciple: he stays visible in the
middle. (First version: Malavon's Rage's blobs, IWD:EE MRAGEH, from the
disciple's feet: they hid him.)
  preview: build_swirl.py preview  -> works/eruption_swirl/preview.gif
  bam:     build_swirl.py bam      -> bam/ny#berus.bam (yellow, blended) and
                                      bam/ny#berud.bam (black layer)
  install: build_swirl.py install  -> VVCs, projectile and spell (see install())
"""
import colorsys, math, os, struct, sys
from PIL import Image, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..')
sys.path.insert(0, '/tmp')
W, H = 560, 320                      # frame; centre at the disciple's feet
CX, CY = W // 2, H // 2
NF = 24                              # frames (15 fps: 1.6 s)
ARMS = 3
R_MAX = 240                          # 20 ft. is 256 px
R_MIN = 70                           # the hole around the disciple
SPIN = -1                            # -1: clockwise on screen (y down)
YEL = (236, 232, 52)


def sprites():
    """the yellow puffs (SPBDRAE2) and the black ones (NY#BDBS), frame by frame"""
    from bamread import load
    ys, _ = load(os.path.join(HERE, 'spbdrae2_bg2ee.bam'))
    ks, _ = load(os.path.join(MOD, 'bam', 'ny#bdbs.bam'))
    n = min(len(ys), len(ks))
    return ys[:n], ks[:n]


def frame(t, sprite, dark=False):
    from PIL import ImageChops
    ys, ks = sprite
    src = ks if dark else ys
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0 if dark else 255))
    life = t / (NF - 1)                                     # 0 -> 1
    grow = min(1.0, 0.3 + life * 1.3)                       # the swirl widens
    fade = 1.0 if life < 0.7 else max(0.0, 1 - (life - 0.7) / 0.3)
    n = 8                                                   # puffs per arm
    for arm in range(ARMS):
        for k in range(n):
            u = k / (n - 1)
            ang = SPIN * (t * 0.32 + arm * 2 * math.pi / ARMS + u * 2.4) + (math.pi / ARMS if dark else 0)
            r = R_MIN + (R_MAX - R_MIN) * grow * u
            x = CX + r * math.cos(ang); y = CY + 0.5 * r * math.sin(ang)
            f = src[(t + arm * 5 + k * 3) % (len(src) - 1) + 1]            # each puff its own moment
            if f.width < 4:
                continue
            sc = (0.42 - 0.18 * u) * (0.85 + 0.3 * grow)
            s = f.resize((max(2, round(f.width * sc)), max(2, round(f.height * sc))), Image.LANCZOS)
            px, py = round(x - s.width / 2), round(y - s.height / 2)
            if dark:
                s.putalpha(s.getchannel('A').point(lambda v: int(v * fade)))
                im.alpha_composite(s, (px, py))
            else:
                rgb = Image.new('RGB', s.size, (0, 0, 0)); rgb.paste(s, (0, 0), s)
                rgb = rgb.point(lambda v: int(v * fade))
                base = im.crop((px, py, px + s.width, py + s.height)).convert('RGB')
                im.paste(ImageChops.add(base, rgb), (px, py))
    return im


def write_bam(path, frames, black_key):
    """one cycle; index 0 transparent (pure black for the blended layer)"""
    strip = Image.new('RGB', (W, H * len(frames)))
    for i, f in enumerate(frames):
        strip.paste(f.convert('RGB'), (0, i * H))
    q = strip.quantize(colors=254, dither=Image.NONE)
    pal = q.getpalette()[:254 * 3]
    out_pal = [(0, 255, 0), (0, 0, 0)] + [tuple(pal[i:i + 3]) for i in range(0, len(pal), 3)]
    out_pal += [(0, 0, 0)] * (256 - len(out_pal))
    datas = []
    if not black_key:
        # the black layer: one colour, its alpha in the palette (EE; 0 would
        # mean opaque, so 1..255): soft edges and the fade-out
        out_pal = [(0, 255, 0, 0)] + [(14, 16, 10, max(1, round(k * 255 / 254))) for k in range(1, 255)] + [(0, 0, 0, 0)]
        for f in frames:
            a = f.getchannel('A').load()
            datas.append(bytes(0 if a[x, y] < 8 else max(1, min(254, round(a[x, y] * 254 / 255)))
                               for y in range(H) for x in range(W)))
    else:
        out_pal = [(r, g, b, 0) for r, g, b in out_pal]
        for i, f in enumerate(frames):
            qi = q.crop((0, i * H, W, (i + 1) * H)).load()
            rgb = f.convert('RGB').load()
            datas.append(bytes(0 if sum(rgb[x, y]) < 12 else qi[x, y] + 2 for y in range(H) for x in range(W)))
    # each frame cropped to its pixels (centre moved accordingly); BAMC
    crops = []
    for px in datas:
        rows = [y for y in range(H) if any(px[y * W:(y + 1) * W])]
        cols = [x for x in range(W) if any(px[y * W + x] for y in rows)] if rows else []
        if not rows:
            crops.append((1, 1, 0, 0, b'\0')); continue
        x0, x1, y0, y1 = cols[0], cols[-1] + 1, rows[0], rows[-1] + 1
        crops.append((x1 - x0, y1 - y0, CX - x0, CY - y0,
                      b''.join(px[y * W + x0: y * W + x1] for y in range(y0, y1))))
    nf = len(frames)
    fo = 0x18; po = fo + nf * 12 + 4; lo = po + 1024; do = lo + nf * 2
    out = bytearray(b'BAM V1  ' + struct.pack('<HBBIII', nf, 1, 0, fo, po, lo))
    data = bytearray()
    for w, h, cx, cy, px in crops:
        out += struct.pack('<HHhhI', w, h, cx, cy, (do + len(data)) | 0x80000000); data += px
    out += struct.pack('<HH', nf, 0)
    out += b''.join(struct.pack('<BBBB', b, g, r, a) for r, g, b, a in out_pal)
    out += b''.join(struct.pack('<H', i) for i in range(nf)) + data
    import zlib
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(bytes(out), 9))


if __name__ == '__main__':
    sp = sprites()
    ys = [frame(t, sp) for t in range(NF)]
    ks = [frame(t, sp, dark=True) for t in range(NF)]
    if sys.argv[1:] == ['install']:
        pass
    elif sys.argv[1:] == ['preview']:
        imgs = []
        for y, k in zip(ys, ks):
            g = Image.new('RGB', (W, H), (92, 84, 66))
            # the disciple's spot
            from PIL import ImageDraw
            d = ImageDraw.Draw(g); d.ellipse((CX - 14, CY - 40, CX + 14, CY + 4), fill=(30, 30, 34))
            g.paste(k, (0, 0), k)
            from PIL import ImageChops
            g = ImageChops.add(g, y.convert('RGB'))     # blended: added to the scene
            imgs.append(g.convert('P', palette=Image.ADAPTIVE))
        imgs[0].save(os.path.join(HERE, 'preview.gif'), save_all=True, append_images=imgs[1:], duration=66, loop=0)
        print('preview ok')
    else:
        write_bam(os.path.join(MOD, 'bam', 'ny#berus.bam'), ys, True)
        write_bam(os.path.join(MOD, 'bam', 'ny#berud.bam'), ks, False)
        print('bam ok')


def install():
    """the swirl in the mod: VVCs NY#BERUS (yellow, blended as Malavon's
    Rage's MRAGEH) and NY#BERUD (black layer); NY#BERU's explosion and spread
    removed (the damage area stays); the spell plays both VVCs on the
    disciple (opcode 215) instead of casting the black puffs NY#BERUK."""
    src = open(os.path.join(HERE, 'mrageh_iwdee.vvc'), 'rb').read()
    for name, disp in (('NY#BERUS', None), ('NY#BERUD', 0)):
        v = bytearray(src)
        v[0x08:0x10] = name.encode().ljust(8, b'\0')
        if disp is not None:
            struct.pack_into('<HH', v, 0x18, disp, 0)          # drawn as it is
        open(os.path.join(MOD, 'vvc', name.lower() + '.vvc'), 'wb').write(v)
    p = bytearray(open(os.path.join(MOD, 'pro', 'ny#beru.pro'), 'rb').read())
    p[0x21c:0x224] = b'\0' * 8; p[0x228:0x230] = b'\0' * 8
    open(os.path.join(MOD, 'pro', 'ny#beru.pro'), 'wb').write(p)
    s = bytearray(open(os.path.join(MOD, 'spl', 'ny#beru.spl'), 'rb').read())
    ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
    eo = struct.unpack_from('<I', s, 0x6a)[0]

    def vvc(res):
        e = bytearray(0x30)
        struct.pack_into('<HBBIIBBI', e, 0, 215, 1, 0, 0, 0, 0, 0, 2)   # 2 s on the disciple
        e[0x12] = 100; e[0x14:0x1c] = res.encode().ljust(8, b'\0')
        return bytes(e)
    heads, fx = [], []
    for h in range(nh):
        hd = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28])
        n, i = struct.unpack_from('<HH', hd, 0x1e)
        mine = [bytes(s[eo + e * 0x30: eo + (e + 1) * 0x30]) for e in range(i, i + n)]
        mine = [e for e in mine if struct.unpack_from('<H', e, 0)[0] != 148 and e[0x14:0x1c].rstrip(b'\0') not in (b'NY#BERUS', b'NY#BERUD', b'NY#BERUB')]
        mine = [vvc('NY#BERUD'), vvc('NY#BERUS')] + mine
        struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
        heads.append(bytes(hd)); fx += mine
    out = s[:ho] + b''.join(heads)
    struct.pack_into('<I', out, 0x6a, len(out))
    out += b''.join(fx)
    open(os.path.join(MOD, 'spl', 'ny#beru.spl'), 'wb').write(out)
    print('install ok')


if __name__ == '__main__' and sys.argv[1:] == ['install']:
    install()
