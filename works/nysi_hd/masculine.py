"""Nysi, half black dragon variant, second step (2026-12-25, the user's wish):
no sword, a more masculine body, in Nysi's colours.

Per frame, from the game's palette:
  - the sword: its cool steel pixels (blue-grey), grown into the neutral greys
    and whites around them (the blade's light) and one pixel of its outline;
    out of the body it becomes transparent, over the body it is inpainted
    from the pixels around; its thin shadow on the ground is erased;
  - the body: the pale skin below the head (chest, belly, hips) becomes Nysi's
    black jerkin, green on its brightest folds, and its outline is pulled in
    by a pixel where it meets the background (flatter chest, narrower hips);
    the face (between the horns, above their lowest point) is kept;
  - then the colours of the first step (recolor.py, 'acid')."""
import colorsys
import numpy as np, cv2

def hsv_pal(pal):
    return np.array([colorsys.rgb_to_hsv(*(p[:3] / 255.0)) for p in pal], np.float32)

K3 = np.ones((3, 3), np.uint8)
LAST = {}                                                       # the last frame's masks (checks)

def recolor_img(rgb):
    """recolor.recolor_rgb, vectorised (rgb float 0..1, HxWx3)"""
    from recolor import recolor_rgb
    flat = rgb.reshape(-1, 3); uniq, inv = np.unique((flat * 255).round().astype(np.int32), axis=0, return_inverse=True)
    mapped = np.array([recolor_rgb(*(u / 255.0), 'acid') for u in uniq], np.float32)
    return mapped[inv.ravel()].reshape(rgb.shape)

def head_box(gold):
    g = cv2.dilate(gold.astype(np.uint8), np.ones((5, 5), np.uint8))       # the horns' fragments joined
    n, lab, st, cen = cv2.connectedComponentsWithStats(g, connectivity=8)
    if n <= 1:
        return None
    H = gold.shape[0]
    ys = np.nonzero(gold.any(1))[0]
    top = ys.min()
    comps = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 30 and cen[i][1] < 0.6 * H]
    if not comps:
        return None
    comps = sorted(comps, key=lambda i: -st[i, cv2.CC_STAT_AREA])[:2]
    x0 = min(st[i, 0] for i in comps); y0 = min(st[i, 1] for i in comps)
    x1 = max(st[i, 0] + st[i, 2] for i in comps); y1 = max(st[i, 1] + st[i, 3] for i in comps)
    return x0, y0, x1, y1 - 1

def transform(f, pal, H, ystart_rel=None, lying=False):
    """f: index frame; returns RGBA float image and shadow mask"""
    LAST.clear()
    h, s, v = H[f][..., 0], H[f][..., 1], H[f][..., 2]
    op = f > 1; sh = f == 1
    rgb = pal[f][..., :3].astype(np.float32) / 255.0
    warm = (h < 0.2) | (h > 0.9)
    # the sword
    seed = op & (((h > 0.42) & (h < 0.85) & (s > 0.05)) | ((s < 0.03) & (v > 0.12) & (v < 0.7)))
    n, lab, st, _ = cv2.connectedComponentsWithStats(seed.astype(np.uint8), connectivity=8)
    keep = np.zeros(n, bool)
    for i in range(1, n):                                       # the blade: long and thin, not the hair's dark blue
        L = max(st[i, 2], st[i, 3]); a = st[i, cv2.CC_STAT_AREA]
        bright = v[lab == i].mean() > 0.30                      # the blade seen end-on: short, wide, light steel
        keep[i] = (L >= 12 and L * L >= 5 * a) or (bright and a >= 12)
    seed &= keep[lab]
    grow_ok = op & ((s < 0.07) | (~warm & (s < 0.25)) | ((s < 0.16) & (v > 0.45)))   # steel, its cream light
    hbs = head_box(op & (h > 0.075) & (h < 0.16) & (s > 0.42) & (v > 0.42))
    if hbs is not None:                                         # not into the face
        grow_ok[max(0, hbs[1] - 2):hbs[3] + 6, max(0, hbs[0] - 2):hbs[2] + 2] = False
    sword = seed.copy()
    for _ in range(20):
        sword = cv2.dilate(sword.astype(np.uint8), K3).astype(bool) & (grow_ok | seed) | sword
    sword |= cv2.dilate(sword.astype(np.uint8), K3).astype(bool) & op & (v < 0.22)      # its dark outline
    body = op & ~sword
    closed = cv2.morphologyEx(body.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    fill = sword & closed
    if fill.any():
        img8 = (rgb * 255).astype(np.uint8)
        img8 = cv2.inpaint(img8, fill.astype(np.uint8), 2, cv2.INPAINT_TELEA)
        rgb = img8.astype(np.float32) / 255.0
    op = body | fill
    hilt = cv2.dilate(sword.astype(np.uint8), np.ones((9, 9), np.uint8)).astype(bool) & body & warm & (s > 0.30)
    hb0 = head_box(op & (h > 0.075) & (h < 0.16) & (s > 0.42) & (v > 0.42))
    if hb0 is not None:                                         # never the horns
        x0, y0, x1, y1 = hb0
        hilt[max(0, y0 - 3):y1 + 4, max(0, x0 - 3):x1 + 3] = False
    if hilt.any():                                              # the hilt left in the hand: dark, as the claws
        g = rgb.mean(2, keepdims=True)
        rgb = np.where(hilt[..., None], g * 0.35 + rgb * 0.05, rgb)
    n, lab, st, _ = cv2.connectedComponentsWithStats(op.astype(np.uint8), connectivity=8)
    if n > 2:                                                   # crumbs of the blade left alone
        big = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        for i in range(1, n):
            if i != big and st[i, cv2.CC_STAT_AREA] < 60:
                op &= lab != i
    # its shadow: thin lines of the shadow
    if sh.any():
        thick = cv2.morphologyEx(sh.astype(np.uint8), cv2.MORPH_OPEN, K3).astype(bool)
        thin = sh & ~cv2.dilate(thick.astype(np.uint8), K3).astype(bool)
        n, lab, st, _ = cv2.connectedComponentsWithStats(thin.astype(np.uint8), connectivity=8)
        for i in range(1, n):
            if max(st[i, 2], st[i, 3]) >= 10:
                sh &= lab != i
    sh &= ~op
    # the body: pale skin -> black jerkin
    gold = op & (h > 0.075) & (h < 0.16) & (s > 0.42) & (v > 0.42)
    hb = head_box(gold)
    pale = np.zeros_like(op)
    if hb is not None:                                          # the torso: below the face, above the knees
        x0, y0, x1, y1 = hb
        cx = (x0 + x1) / 2; hw = max(0.75 * (x1 - x0), 14)
        ys = np.nonzero(op.any(1))[0]
        yb = int(y0 + 0.78 * (ys.max() - y0))
        yy, xx = np.mgrid[:f.shape[0], :f.shape[1]]
        ystart = y1 - 2
        skin = (op & warm & (s < 0.42) & (v > 0.33)).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(skin, connectivity=4)
        hc = (x0 + x1) / 2
        faces = [i for i in range(1, n) if st[i, cv2.CC_STAT_AREA] >= 10
                 and y0 + 0.15 * (y1 - y0) <= st[i, 1] + st[i, 3] / 2 <= y0 + 0.80 * (y1 - y0)
                 and abs(st[i, 0] + st[i, 2] / 2 - hc) <= 0.3 * (x1 - x0)]
        if faces:                                               # the face: the pale blob nearest the horns' middle
            fi = min(faces, key=lambda i: abs(st[i, 0] + st[i, 2] / 2 - hc))
            ystart = min(st[fi, 1] + st[fi, 3], st[fi, 1] + 12) + 1
        ystart = max(ystart, int(y0 + 0.45 * (y1 - y0)))
        if ystart_rel is not None:                              # the cycle's agreed chin, when this frame strays
            ystart = y0 + ystart_rel
        LAST['rel'] = ystart - y0
        zone = (yy >= ystart) & (yy <= yb) & (np.abs(xx - cx) <= hw)
        if lying:                                               # lying, falling, rising: the head can't be told
            zone = np.ones_like(op)                             # from the wings' gold; the skin by what rings it
        full = op & warm & (s < 0.42) & (v > 0.33) & ~fill
        full = cv2.morphologyEx(full.astype(np.uint8), cv2.MORPH_OPEN, K3).astype(bool)   # not the wing bones
        n, lab, st, _ = cv2.connectedComponentsWithStats(full.astype(np.uint8), connectivity=8)
        keep = np.zeros(n, bool)
        memb = op & warm & (s >= 0.42) & (v > 0.15); darkp = op & (v <= 0.22)
        for i in range(1, n):                                   # the skin, not the wings' light: mostly within
            m = lab == i                                        # the torso, not too wide, ringed by dark scales
            a = st[i, cv2.CC_STAT_AREA]; inside = (m & zone).sum()
            ring = cv2.dilate(m.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~m
            R = max(1, ring.sum()); fm = (memb & ring).sum() / R; fd = (darkp & ring).sum() / R
            if lying:
                keep[i] = 40 <= a <= 400 and fd >= 0.35 and fm <= 0.30
            else:
                keep[i] = inside >= 0.55 * a and a <= 400 and fm <= 0.45
        core = keep[lab]                                        # the whole blob: no straight edge at the zone's
        pale = cv2.dilate(core.astype(np.uint8), K3, iterations=2).astype(bool) & op & warm & (v > 0.22) & ~fill  # its highlights and creases back
    LAST.update(pale=pale.copy(), hb=hb)
    if pale.any():
        lum = (0.3 * rgb[..., 0] + 0.59 * rgb[..., 1] + 0.11 * rgb[..., 2])
        lb = cv2.GaussianBlur(np.where(pale, lum, 0).astype(np.float32), (0, 0), 2.2)
        wb = cv2.GaussianBlur(pale.astype(np.float32), (0, 0), 2.2)
        lum = np.where(pale, 0.15 * lum + 0.85 * lb / np.maximum(wb, 1e-3), lum)   # the chest's curves smoothed away
        t = np.clip((lum - 0.30) / 0.55, 0, 1)[..., None]
        dark, lit = np.array([0.012, 0.014, 0.012]), np.array([0.20, 0.22, 0.19])
        jer = dark + (lit - dark) * t
        green = np.clip((t - 0.75) / 0.25, 0, 1)                                  # the brightest folds: green
        jer = jer * (1 - green) + np.array([0.17, 0.46, 0.13]) * green
        rgb = np.where(pale[..., None], jer, rgb)
        # flatter: the pale outline against the background pulled in by a pixel
        bg = ~op
        edge = pale & cv2.dilate(bg.astype(np.uint8), K3).astype(bool)
        op &= ~edge
        sh |= edge & cv2.dilate(sh.astype(np.uint8), K3).astype(bool)
    rgb = recolor_img(rgb)
    near = cv2.dilate(sword.astype(np.uint8), np.ones((13, 13), np.uint8)).astype(bool) & op
    if hbs is not None:                                         # never the horns
        near[max(0, hbs[1] - 3):hbs[3] + 4, max(0, hbs[0] - 3):hbs[2] + 3] = False
    bright = op & (rgb[..., 1] > 0.40) & (rgb[..., 1] > 1.6 * rgb[..., 0])
    n, lab, st, _ = cv2.connectedComponentsWithStats(bright.astype(np.uint8), connectivity=8)
    for i in range(1, n):                                       # the guard's gold, turned green: dark
        m = lab == i
        if st[i, cv2.CC_STAT_AREA] < 40 and (m & near).any():
            rgb[m] = rgb[m].mean(1, keepdims=True) * 0.3
    a = op.astype(np.float32)
    return np.dstack([rgb, a]), sh
