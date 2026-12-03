"""Rot of Ages (NY#SROT), level 1, Necromancy, reserved to the kit: ported
from the former version on branch main (spells/rot_of_ages/rot_of_ages.tpa),
same rules.
  Touch, magic resistance applies.
  - blinded for 1 round, no save
  - save vs. Death, failure: disease NY#SROTD, 1 poison damage per round
    for 1 round per caster level (max 10 rounds; header n = n rounds)
  - cast again on a creature still diseased (spell state ROT, placeholder
    1010; SPLPROT row 2010) that fails its save again: the new disease
    stacks and the target is nauseated for 2 rounds (NY#SROTN, as Stinking
    Cloud: unconscious, not woken by damage, "Nauseated" portrait icon)
  - combat log strings (opcode 139) set at install, tpa/spells.tpa
  - visual (2026-12-03): a small cloud of rot bursting round the target's
    head and dispersing in 2.7 s (VVC NY#SROTV, BAM drawn by rot_cloud.py),
    instead of the game's POISON splash
  - icons NY#SROTC / NY#SROTB from the RSI art works/icons/rsi/ny#srot_*
    (necrotic green), the plate of the breath icons
Usage: build_rot.py [mod]
"""
import os, struct, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
ROUND = 6
STATE, PROT = 1010, 2010            # placeholders (tpa/kit.tpa)


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target=2, p1=0, p2=0, timing=0, resist=3, dur=0, res='', save=0, special=0):
    e = bytearray(0x30)
    struct.pack_into('<HBBiIBBI', e, 0, op, target, 0, p1, p2, timing, resist, dur)
    e[0x12] = 100
    w8(e, 0x14, res)
    struct.pack_into('<IIIII', e, 0x1c, 0, 0, save, 0, special)
    return bytes(e)


def spl(path, heads, typ=1, level=1, flags=0x400, school=0, excl=0, graphics=0, icon=''):
    """heads: [(dict of header fields, [effects])]; based on ny#sdrk.spl's frame"""
    base = open(P('spl', 'ny#sdrk.spl'), 'rb').read()
    s = bytearray(base[:0x72])
    struct.pack_into('<ii', s, 0x08, -1, -1); struct.pack_into('<ii', s, 0x50, -1, -1)
    struct.pack_into('<I', s, 0x18, flags); struct.pack_into('<H', s, 0x1c, typ)
    struct.pack_into('<I', s, 0x1e, excl); struct.pack_into('<H', s, 0x22, graphics)
    s[0x25] = school; s[0x27] = 0
    struct.pack_into('<I', s, 0x34, level); w8(s, 0x3a, icon)
    ho0 = struct.unpack_from('<I', base, 0x64)[0]
    h0 = base[ho0:ho0 + 0x28]
    hs, fx = [], []
    for f, mine in heads:
        h = bytearray(h0)
        h[0x00] = 1; struct.pack_into('<H', h, 0x02, f.get('location', 2)); w8(h, 0x04, f.get('icon', ''))
        h[0x0c] = f.get('target', 1); struct.pack_into('<HHH', h, 0x0e, f.get('range', 1), f['level'], f.get('ct', 0))
        struct.pack_into('<HH', h, 0x1e, len(mine), len(fx)); struct.pack_into('<H', h, 0x26, 1)
        hs.append(bytes(h)); fx += mine
    struct.pack_into('<I', s, 0x64, 0x72); struct.pack_into('<H', s, 0x68, len(hs))
    struct.pack_into('<I', s, 0x6a, 0x72 + 0x28 * len(hs)); struct.pack_into('<HH', s, 0x6e, 0, 0)
    open(path, 'wb').write(bytes(s) + b''.join(hs) + b''.join(fx))


# nausea, as Stinking Cloud (SPWI213): unconscious, not woken by damage
spl(P('spl', 'ny#srotn.spl'), [({'location': 4, 'level': 1}, [
    eff(39, p2=1, dur=2 * ROUND),
    eff(142, p2=126, dur=2 * ROUND),                      # "Nauseated"
    eff(139, timing=1, resist=0, p1=-1),                  # combat log: nauseated
])], typ=4)

# disease: header n lasts n rounds; each casting adds its own damage
heads = []
for n in range(1, 11):
    mine = [eff(326, p2=PROT, timing=1, res='NY#SROTN'),   # already diseased: nausea
            eff(328, p2=STATE, dur=n * ROUND, special=1),
            eff(142, p2=7, dur=n * ROUND),                  # "Diseased"
            eff(139, timing=1, resist=0, p1=-1)]            # combat log: diseased
    mine += [eff(12, p1=1, p2=0x200000, timing=4, dur=r * ROUND) for r in range(1, n + 1)]
    heads.append(({'location': 4, 'level': n}, mine))
spl(P('spl', 'ny#srotd.spl'), heads, typ=4)

# the spell: one header per caster level up to 10, magic resistance applies
heads = []
for lv in range(1, 11):
    heads.append(({'location': 2, 'level': lv, 'ct': 1, 'icon': 'NY#SROTB'}, [
        eff(215, p2=1, timing=1, resist=1, res='NY#SROTV'),        # the cloud of rot
        eff(74, dur=ROUND, resist=1),
        eff(139, timing=1, resist=1, p1=-1),                 # combat log: blinded
        eff(146, p1=lv, p2=1, timing=1, resist=1, save=4, res='NY#SROTD')]))   # save vs. Death
spl(P('spl', 'ny#srot.spl'), heads, typ=1, level=1, flags=0x400, school=7, excl=0x400,
    graphics=9, icon='NY#SROTC')


# icons: the art's necrotic green with a darker rim (C), on the stone plate (B)
def icons():
    import breath_icons as bi
    from build_heritage import write_icon
    art = Image.open(P('works', 'icons', 'rsi', 'ny#srot_C_80.png')).convert('RGBA')
    col = max(art.get_flattened_data(), key=lambda p: p[3])[:3]
    bi.Y = col + (255,); bi.D = tuple(round(c * 0.5) for c in col) + (255,)
    big = art.crop(art.getchannel('A').getbbox()); k = 116 / max(big.size)
    big = big.resize((round(big.width * k), round(big.height * k)), Image.LANCZOS)
    canvas = Image.new('RGBA', (128, 128)); canvas.alpha_composite(big, ((128 - big.width) // 2, (128 - big.height) // 2))
    c = bi.finish(canvas); c.save(P('works', 'icons', 'ny#srotc.png'))
    b = bi.plate(); g = c.copy(); g.thumbnail((25, 25), Image.NEAREST)
    b.alpha_composite(g, ((b.width - g.width) // 2, (b.height - g.height) // 2)); b.save(P('works', 'icons', 'ny#srotb.png'))
    write_icon(P('bam', 'ny#srotc.bam'), c); write_icon(P('bam', 'ny#srotb.bam'), b)


def cloud():
    import rot_cloud
    from rgba_bam import write_rgba_bam
    write_rgba_bam(P('bam', 'ny#srotv.bam'), rot_cloud.W, rot_cloud.H, rot_cloud.GX, rot_cloud.GY, [rot_cloud.frames()])
    v = bytearray(open(P('works', 'acid_death', 'shacid.vvc'), 'rb').read())
    v[0x20] &= ~4                             # drawn at the creature's feet, not raised by its height
    v[0x08:0x10] = b'NY#SROTV'
    struct.pack_into('<I', v, 0x18, 1)        # transparent, not blended: the palette alpha
    v[0x78:0x80] = b'EFF_P87\0'               # POISON.VVC's sound, as before
    open(P('vvc', 'ny#srotv.vvc'), 'wb').write(v)


cloud()
icons()
print('ok')
