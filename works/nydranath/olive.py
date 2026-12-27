"""Nydra'Nath's wings olive, as the other spirits' (2026-12-27): the red-browns
of the palettes of bam/nyhd*.bam (the wings' membrane, the gauntlets) take the
black dragon's olive at the same lightness; skin, horns, armour and sword are
left. Nothing changes if run again. Run from the mod root."""
import colorsys, glob, struct, zlib
n = 0
for f in sorted(glob.glob('bam/nyhd*.bam')):
    d = open(f, 'rb').read(); packed = d[:4] == b'BAMC'
    b = bytearray(zlib.decompress(d[12:]) if packed else d); assert b[:8] == b'BAM V1  '
    po = struct.unpack_from('<I', b, 16)[0]; m = 0
    for i in range(2, 256):
        B, G, R = (v / 255 for v in b[po + i * 4:po + i * 4 + 3]); h, s, v = colorsys.rgb_to_hsv(R, G, B); h *= 360
        if (h < 32 or h > 335) and s > .42 and v < .62:
            l = (.3 * R + .59 * G + .11 * B) * 1.25
            b[po + i * 4:po + i * 4 + 3] = bytes(min(255, int(c * l * 255)) for c in (.25, 1.02, .80)); m += 1
    if m: open(f, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(b)) + zlib.compress(bytes(b), 9) if packed else bytes(b)); n += 1
print(n, 'files')
