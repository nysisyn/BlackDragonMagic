"""Nysi, half black dragon variant (2026-12-25, the user's wish): the half black
dragon of Icewind Dale II (NYHD, Nydra'Nath's look) in Nysi's colours, by
palette, smoothly: the warm hues (gold, orange, red-brown: horns, trims, wing
membranes) turned to Nysi's greens, brightness kept; the pale skin, the greys
(sword, bones) kept; the darkest warm tones (scales) black-green.
VARIANTS: 'acid' the horns acid green with the rest; 'bone' the brightest,
most saturated gold (the horns) pale bone instead."""
import colorsys, numpy as np

def smooth(a, b, x):
    t = min(max((x - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)

def recolor_rgb(r, g, b, variant):
    h, s, v = colorsys.rgb_to_hsv(r, g, b)
    hw = h if h < 0.5 else h - 1.0                    # warm hues around 0: red -0.07 .. gold 0.17
    warm = smooth(0.24, 0.19, hw) * smooth(-0.12, -0.07, hw)
    skin = smooth(0.40, 0.28, s) * smooth(0.30, 0.45, v)   # pale, little saturated: kept
    w = warm * smooth(0.08, 0.18, s) * (1 - skin)
    if w <= 0:
        return r, g, b
    nh = 0.27 + (min(max(hw, -0.07), 0.17) + 0.07) / 0.24 * 0.07     # red..gold -> deep..yellowish green
    ns = min(1.0, s * 1.05)
    nv = v * (0.55 + 0.45 * smooth(0.10, 0.35, v))                   # the darkest a little darker: black scales
    nr, ng, nb = colorsys.hsv_to_rgb(nh, ns, nv)
    if variant == 'bone':                                            # the horns' gold: pale bone
        k = smooth(0.08, 0.10, hw) * smooth(0.15, 0.13, hw) * smooth(0.45, 0.60, s) * smooth(0.35, 0.55, v)
        lum = 0.3 * r + 0.59 * g + 0.11 * b
        br, bg, bb = (min(1, lum * 1.25 * c) for c in (1.0, 0.99, 0.93))
        nr, ng, nb = (nr * (1 - k) + br * k, ng * (1 - k) + bg * k, nb * (1 - k) + bb * k)
    return (r * (1 - w) + nr * w, g * (1 - w) + ng * w, b * (1 - w) + nb * w)

def recolor_palette(pal, variant):
    out = pal.copy()
    for i in range(2, len(pal)):
        out[i][:3] = np.clip(np.array(recolor_rgb(*(pal[i][:3] / 255.0), variant)) * 255, 0, 255)
    return out
