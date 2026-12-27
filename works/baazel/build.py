"""Baazel'Split's animation NYBZ G1 / G2 (2026-12-27): Siege of Dragonspear's
black abishai (MABB, which the BG2:EE names in ANIMATE.IDS but does not ship),
its slate grey made the black dragon spirits' black, olive where the light
falls (the wings' membrane, the belly); its horns and spines ivory.
Usage: build.py <folder of mabbg1.bam, mabbg2.bam> <mod's bam folder>"""
import colorsys, struct, sys, zlib
import numpy as np
SRC, OUT = sys.argv[1:3]
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(min(1, max(0, (x - a) / (b - a))))
for g in ('g1', 'g2'):
    d = open(f'{SRC}/mabb{g}.bam', 'rb').read(); b = bytearray(zlib.decompress(d[12:])); po = struct.unpack_from('<I', b, 16)[0]
    for i in range(2, 256):
        B, G, R = (v / 255 for v in b[po + i * 4:po + i * 4 + 3]); h, s, v = colorsys.rgb_to_hsv(R, G, B); l = .3 * R + .59 * G + .11 * B
        horn = st(R - B, -.01, .03) * st(l, .32, .46)                        # the warm lights: horns, spines, claws
        black = np.array([.020, .023, .018]) + l * np.array([.52, .58, .45])
        olive = np.array([.80, 1.0, .25]) * (.075 + l * .30)
        w = st(l, .19, .36)
        c = (black * (1 - w) + olive * w) * (1 - horn) + np.array([.98, .95, .80]) * l * 1.05 * horn
        b[po + i * 4:po + i * 4 + 3] = bytes(int(min(1, max(0, x)) * 255) for x in c[::-1])
    open(f'{OUT}/nybz{g}.bam', 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(b)) + zlib.compress(bytes(b), 9))
print('ok')
