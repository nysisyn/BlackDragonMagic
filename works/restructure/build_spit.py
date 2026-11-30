"""Acid Spit (NY#BSPT), level 2: Melf's Acid Arrow (BG2EE SPWI211) as it is,
except:
  - range halved (60 -> 30 ft.);
  - a failed save vs. Spell blinds the target for 1 round (opcode 74);
  - its projectile NY#BSPT: the game's acid blob (ACIDBLOB.PRO, the spit of
    the acid-spitting monsters) in the breaths' yellow, BAM NY#BSPTM;
  - icons: NY#BSPTC (spellbook) and NY#BSPTB (stone plate), from the RSI
    art works/icons/rsi/ny#bspt_C_80.png, as the other breath icons.
Sources in works/spit_bg2ee (from the BG2EE bifs).
Usage: build_spit.py [mod]
"""
import os, struct, sys, zlib, colorsys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
SRC = lambda n: P('works', 'spit_bg2ee', n)
PRO_PH = 3019                     # placeholder: tpa/kit.tpa projectile 19
YELLOW = (206, 212, 31)           # the RSI icons' and breaths' acid yellow


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def spell():
    s = bytearray(open(SRC('spwi211.spl'), 'rb').read())
    w8(s, 0x3a, 'NY#BSPTC')
    ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
    eo = struct.unpack_from('<I', s, 0x6a)[0]
    effects = [bytes(s[eo + i * 0x30: eo + (i + 1) * 0x30]) for i in range((len(s) - eo) // 0x30)]
    heads, fx = [], []
    for h in range(nh):
        hd = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28])
        n, i = struct.unpack_from('<HH', hd, 0x1e)
        mine = [bytes(e) for e in effects[i:i + n]]
        # blindness: 1 round, save vs. Spell (power and resistance as the
        # header's damage)
        blind = bytearray(mine[0])
        struct.pack_into('<HB', blind, 0, 74, 2)            # opcode, target: preset
        struct.pack_into('<II', blind, 4, 0, 0)            # parameters
        blind[0x0c] = 0                                    # timing: duration
        struct.pack_into('<I', blind, 0x0e, 6)             # 1 round
        blind[0x12], blind[0x13] = 100, 0
        blind[0x14:0x1c] = b'\0' * 8
        struct.pack_into('<IIII', blind, 0x1c, 0, 0, 1, 0)  # dice; save vs. Spell, bonus 0
        mine.append(bytes(blind))
        w8(hd, 0x04, 'NY#BSPTB')
        struct.pack_into('<H', hd, 0x0e, struct.unpack_from('<H', hd, 0x0e)[0] // 2)   # range
        struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
        struct.pack_into('<H', hd, 0x26, PRO_PH)
        heads.append(bytes(hd)); fx += mine
    out = s[:ho] + b''.join(heads)
    struct.pack_into('<I', out, 0x6a, len(out))
    out += b''.join(fx)
    open(P('spl', 'ny#bspt.spl'), 'wb').write(out)


def projectile():
    p = bytearray(open(SRC('ACIDBLOB.pro'), 'rb').read())
    orb = open(P('pro', 'ny#borb.pro'), 'rb').read()
    p[0x0a:0x0c] = orb[0x0a:0x0c]               # speed: the Orb's
    p[0x10:0x20] = orb[0x10:0x20]               # flight and arrival sounds: the Orb's
    p[0x100] = 0x88                             # own colours, not the BAM colouring
    w8(p, 0x104, 'NY#BSPTM')
    p[0x11c:0x124 + 7] = b'\0' * (0x124 + 7 - 0x11c)
    open(P('pro', 'ny#bspt.pro'), 'wb').write(p)
    # the blob's grey palette -> the breaths' yellow (light = brighter)
    d = open(SRC('acidblob.bam'), 'rb').read()
    if d[:4] == b'BAMC':
        d = zlib.decompress(d[12:])
    d = bytearray(d)
    po = struct.unpack_from('<I', d, 0x10)[0]
    h0, s0, v0 = colorsys.rgb_to_hsv(*(c / 255 for c in YELLOW))
    for k in range(2, 256):
        b, g, r, a = d[po + 4 * k: po + 4 * k + 4]
        lum = (0.3 * r + 0.59 * g + 0.11 * b) / 255
        v = min(1.0, lum * 1.35)
        s = s0 * (1 - max(0.0, lum - 0.8) * 2.5)              # highlights towards white
        rr, gg, bb = (round(c * 255) for c in colorsys.hsv_to_rgb(h0, max(0.0, s), v))
        d[po + 4 * k: po + 4 * k + 4] = bytes((bb, gg, rr, a))
    open(P('bam', 'ny#bsptm.bam'), 'wb').write(d)


def icons(code='bspt'):
    """NY#<code>C / B from the RSI art works/icons/rsi/ny#<code>_C_80.png"""
    from breath_icons import finish, plate
    from build_heritage import write_icon
    art = Image.open(P('works', 'icons', 'rsi', f'ny#{code}_C_80.png')).convert('RGBA')
    big = art.crop(art.getchannel('A').getbbox())
    k = 116 / max(big.size)                     # thumbnail() would not enlarge
    big = big.resize((round(big.width * k), round(big.height * k)), Image.LANCZOS)
    canvas = Image.new('RGBA', (128, 128), (0, 0, 0, 0))
    canvas.alpha_composite(big, ((128 - big.width) // 2, (128 - big.height) // 2))
    c = finish(canvas)
    c.save(P('works', 'icons', f'ny#{code}c.png'))
    b = plate(); g = c.copy(); g.thumbnail((25, 25), Image.NEAREST)
    b.alpha_composite(g, ((b.width - g.width) // 2, (b.height - g.height) // 2))
    b.save(P('works', 'icons', f'ny#{code}b.png'))
    write_icon(P('bam', f'ny#{code}c.bam'), c); write_icon(P('bam', f'ny#{code}b.bam'), b)


if __name__ == '__main__':
    spell(); projectile(); icons()
    print('ok')
