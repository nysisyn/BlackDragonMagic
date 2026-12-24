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
