"""Grasping Muck's drawings (2026-12-03), RGBA frames:
  slick(seed): a patch of black-brown muck welling up, a bubble or two
      swelling and bursting, then sinking back (28 frames, 80 x 60, ground
      point (40, 40));
  tendrils(roots): three tendrils of muck coiling round a creature's feet,
      from Entangle's tall roots (SPENTAAI) in glossy mud (36 frames,
      170 x 160, the creature's point (85, 130)): left, right, and in front."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

MUD_DARK = np.array((22, 17, 11)); MUD_LIGHT = np.array((120, 96, 62))


def slick(seed=0):
    W, H, GX, GY = 80, 60, 40, 40; N = 28
    rnd = random.Random(seed)
    noise = np.asarray(Image.effect_noise((W, H), 90).filter(ImageFilter.GaussianBlur(4)), 'float32')
    noise = (noise - noise.min()) / (noise.max() - noise.min() + 1e-6)
    bub = [(rnd.randint(4, 14), rnd.uniform(-14, 14), rnd.uniform(-4, 4), rnd.uniform(2.5, 4.5)) for _ in range(2)]
    yy, xx = np.mgrid[0:H, 0:W]
    out = []
    for f in range(N):
        grow = min(1, (f + 1) / 6); fade = 1 if f < 20 else (N - f) / 8
        rx = 30 * (0.5 + 0.5 * grow); ry = rx * 0.45
        e = ((xx - GX) / rx) ** 2 + ((yy - GY) / ry) ** 2
        a = np.clip((1 - e + (noise - 0.5) * 1.2) * 3, 0, 1) * 0.85 * fade
        sh = np.clip((noise - 0.72) * 5, 0, 1) ** 2      # thin wet gloss
        col = MUD_DARK * (0.8 + 0.4 * noise[..., None]) + (MUD_LIGHT - MUD_DARK) * sh[..., None] * 0.45
        im = Image.fromarray(np.dstack([col, a[..., None] * 255]).clip(0, 255).astype('uint8'), 'RGBA')
        d = ImageDraw.Draw(im)
        for s, bx, by, sz in bub:
            t = f - s; x = GX + bx; y = GY + by
            if 0 <= t < 5:
                r = sz * (t + 1) / 5
                d.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=(40, 31, 20, int(240 * fade)))
                d.point((x - r * 0.3, y - r * 0.4), fill=(170, 140, 95, int(255 * fade)))
            elif t == 5:
                d.ellipse([x - sz * 1.4, y - sz, x + sz * 1.4, y + sz], outline=(90, 72, 46, int(200 * fade)))
        out.append(im)
    return W, H, GX, GY, out


def mud_root(im):
    """A root of SPENTAAI (RGB, dark glow = background) -> a thick tendril of
    glossy mud, RGBA: 1.3x, thickened (the root's shape dilated), dark with
    the root's light veins as wet highlights."""
    im = im.convert('RGB'); im = im.resize((round(im.width * 1.3), round(im.height * 1.3)), Image.BICUBIC)
    a = np.asarray(im, 'float32') / 255
    l = a @ np.array([0.299, 0.587, 0.114])
    body = np.clip((l - 0.16) * 3, 0, 1)
    body = np.asarray(Image.fromarray((body * 255).astype('uint8')).filter(ImageFilter.MaxFilter(5))
                      .filter(ImageFilter.GaussianBlur(0.8)), 'float32') / 255
    alpha = body
    hl = np.clip((l - 0.55) * 2.5, 0, 1)
    col = MUD_DARK + (MUD_LIGHT - MUD_DARK) * hl[..., None]
    return Image.fromarray(np.dstack([col, alpha[..., None] * 255]).clip(0, 255).astype('uint8'), 'RGBA')


def tendrils(roots):
    """roots: list of cycles, each a list of (RGB image, cx, cy) from SPENTAAI."""
    W, H, GX, GY = 170, 160, 85, 130; N = 36
    seq = [mud_root(im) for im, cx, cy in roots[0]] ; offs = [(cx, cy) for im, cx, cy in roots[0]]
    seq2 = [mud_root(im) for im, cx, cy in roots[1]]; offs2 = [(cx, cy) for im, cx, cy in roots[1]]
    # already risen: they sway on the root's four tallest frames, looped
    def at(s, o, k):
        big = sorted(range(len(s)), key=lambda i: -s[i].height * s[i].width)[:4]
        big.sort(); hold = big + big[-2:0:-1]                  # the tallest frames, back and forth
        i = hold[(k // 3) % len(hold)]
        return s[i], o[i]
    places = [(-20, 2, False, 0, seq, offs), (20, 4, True, 5, seq2, offs2), (0, 12, False, 9, seq, offs)]
    out = []
    for f in range(N):
        im = Image.new('RGBA', (W, H))
        for dx, dy, flip, ph, s, o in sorted(places, key=lambda p: p[1]):
            fr, (cx, cy) = at(s, o, f + ph); cx = round(cx * 1.3); cy = round(cy * 1.3)
            if flip: fr = fr.transpose(Image.FLIP_LEFT_RIGHT); cx = fr.width - cx
            im.alpha_composite(fr, (int(GX + dx - cx), int(GY + dy - cy)))
        out.append(im)
    return W, H, GX, GY, out
