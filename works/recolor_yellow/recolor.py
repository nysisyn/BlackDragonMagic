"""Meta-Breaths in the line breath's colours (2026-12-24, the user's wish):
Trap, Ball, Rain and Eruption were black and acid green, the line breath
(and the Animated Breath) black and acid yellow. Each BAM's palette: the
greens turned to the line breath's yellow (hue about 50 degrees), their
saturation and brightness kept; greys (smoke) and blacks untouched. The
green originals: originals/.
(Spit and Cone added the same day; Rain, already brighter, kept at its
brightness: factor 1.)
(The Rain's rain a little greener, hue 60, the user's wish.)
Usage: recolor.py bam[:brightness[:hue]] ..."""
import colorsys, os, shutil, struct, sys, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
HUE = 50 / 360


def recolor(path, vf=1.35, hue=HUE):
    raw = open(path, 'rb').read(); comp = raw[:4] == b'BAMC'
    d = bytearray(zlib.decompress(raw[12:]) if comp else raw)
    assert d[:8] == b'BAM V1  ', path
    po = struct.unpack_from('<I', d, 0x10)[0]; n = 0
    for i in range(256):
        b, g, r, a = d[po + i * 4:po + i * 4 + 4]
        h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
        if s > 0.2 and 0.12 < h < 0.55 and not (r, g, b) == (0, 255, 0) or (i > 0 and s > 0.2 and 0.12 < h < 0.55):
            if i == 0 and (r, g, b) == (0, 255, 0): continue       # the transparent colour
            s2 = min(0.85, s * 0.75); v2 = min(1, v * vf)           # the line breath's: saturation about 0.73
            r2, g2, b2 = colorsys.hsv_to_rgb(hue, s2, v2)
            d[po + i * 4:po + i * 4 + 3] = bytes((int(b2 * 255 + .5), int(g2 * 255 + .5), int(r2 * 255 + .5))); n += 1
    out = b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(bytes(d), 9) if comp else bytes(d)
    open(path, 'wb').write(out)
    return n


if __name__ == '__main__':
    for arg in sys.argv[1:]:                                      # name[:brightness factor]
        name, *opt = arg.split(':')                               # name[:brightness[:hue in degrees]]
        vf = float(opt[0]) if opt and opt[0] else 1.35; hue = float(opt[1]) / 360 if len(opt) > 1 else HUE
        p = os.path.join(MOD, 'bam', name.lower() + '.bam')
        keep = os.path.join(HERE, 'originals', name.lower() + '.bam')
        if not os.path.exists(keep): shutil.copy(p, keep)
        else: shutil.copy(keep, p)                                  # always from the green original
        print(name, recolor(p, vf, hue), 'colours')
