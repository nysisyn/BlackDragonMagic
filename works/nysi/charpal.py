"""Fixed colours for the game's character animations. Their palettes hold the
remap ranges (4 metal grey, 16 minor cyan, 28 major magenta, 40 skin yellow,
52 leather red, 64 armor blue, 76 hair green) and, from 88, blends of them:
each entry is classed by its hue and given Nysi's colour at its brightness:
black robe, dark gold trim, pale skin, black hair, dark leather."""
import colorsys
import numpy as np
COL = {'metal': ((30, 22, 8), (230, 196, 110)),       # gold-bronze
       'minor': ((20, 14, 4), (214, 172, 84)),        # trim: gold (2026-12-24: richer)
       'major': ((3, 3, 3), (52, 54, 50)),            # robe: black
       'skin': ((58, 46, 40), (236, 220, 206)),       # pale
       'leather': ((4, 4, 4), (64, 62, 58)),         # the robe's outer cloth: charcoal (it showed brown)
       'armor': ((3, 3, 3), (50, 52, 48)),
       'hair': ((3, 3, 4), (48, 48, 54))}
HUES = [('leather', 0), ('skin', 60), ('hair', 120), ('minor', 180), ('armor', 240), ('major', 300), ('leather', 360)]


def classify(r, g, b):
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if s < 0.22:
        return 'metal', v
    hd = h * 360
    k = min(HUES, key=lambda e: abs(e[1] - hd))[0]
    return k, v


def apply(pal):
    pal = pal.copy()
    for i in range(2, 256):
        k, v = classify(*pal[i, :3])
        dark, light = np.array(COL[k][0], float), np.array(COL[k][1], float)
        t = min(1.0, v / 0.95) ** 1.1
        pal[i, :3] = (dark + (light - dark) * t).astype(np.uint8)
    return pal


# 2026-12-24, the second outfit (the user's wish): green instead of gold, the
# thief's trousers black and green. Colours by class from the game's own
# palette; the trousers (the suit's range below the waist) get their own ramp.
COL2 = {'metal': ((8, 22, 8), (130, 190, 100)),        # green steel
        'minor': ((6, 30, 6), (110, 214, 70)),         # trims: acid green
        'major': ((3, 3, 3), (52, 54, 50)),            # the jerkin: black
        'trousers': ((3, 3, 3), (44, 124, 36)),        # black, green where lit
        'skin': ((42, 32, 27), (200, 178, 160)),         # 2026-12-24: a little darker (the user's wish)
        'leather': ((3, 4, 3), (44, 56, 40)),          # boots, belt, gloves: black-green
        'armor': ((3, 3, 3), (50, 52, 48)),
        'hair': ((3, 3, 4), (48, 48, 54))}


def classes(pal):
    """per palette index: (class, brightness) from the game's colours"""
    return [classify(*pal[i, :3]) if i >= 2 else ('none', 0) for i in range(256)]


def colour2(cls, v, lower=False):
    k = 'trousers' if (lower and cls == 'major') else cls
    t = min(1.0, v / 0.95)
    if k == 'trousers':                                         # black cloth, green only on the brightest folds
        black = np.array(COL2['major'][0], float) + (np.array(COL2['major'][1], float) - np.array(COL2['major'][0], float)) * t ** 1.1
        g = 0.0                                                 # 2026-12-24: plain black (the user's wish)
        return black * (1 - g) + np.array(COL2['trousers'][1], float) * g
    dark, light = np.array(COL2[k][0], float), np.array(COL2[k][1], float)
    return dark + (light - dark) * t ** 1.1
