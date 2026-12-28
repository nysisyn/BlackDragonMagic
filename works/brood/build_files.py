"""Manifest Dragon Heritage: the creatures', spells' files. Run from the mod root.
The summoner's backlash NY#DHX<level> (1d6 magic damage a spell level, no save) and,
level 3, the Kamadrake NY#CKAM: its breath of sleep NY#CKAMB (Dream Breath's cone
NY#SDRB, enemies only), its serpents' sleep NY#CKAMN, its summoning NY#DH3."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')


def eff(op, tgt=2, p1=0, p2=0, timing=0, resist=0, dur=0, res='', dice=(0, 0), save=0, bonus=0, special=0, prob=(100, 0)):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, tgt, 0, p1, p2); x[0xc] = timing; x[0xd] = resist
    struct.pack_into('<I', x, 0xe, dur); x[0x12], x[0x13] = prob; x[0x14:0x1c] = r8(res)
    struct.pack_into('<IIIiI', x, 0x1c, *dice, save, bonus, special); return x


def spell(src, fx, icon=None):
    """src with one header and these effects"""
    s = rd(src); ho = struct.unpack_from('<I', s, 0x64)[0]; h = s[ho:ho + 40]; struct.pack_into('<HH', h, 0x1e, len(fx), 0); s = s[:0x72]
    struct.pack_into('<IHIHH', s, 0x64, 0x72, 1, 0x72 + 40, 0, 0); return s + h + b''.join(fx)


def effects(src, h=0):
    s = rd(src); ho, _, fo = struct.unpack_from('<IHI', s, 0x64); n, i = struct.unpack_from('<HH', s, ho + 40 * h + 0x1e); return [s[fo + 48 * k:fo + 48 * k + 48] for k in range(i, i + n)]


def summoning(level, cre, out, base=5, top=20):
    """from NY#MDRL: opcode 67, <base> rounds and 1 more a caster level"""
    s = rd('spl/ny#mdrl.spl'); struct.pack_into('<I', s, 0x34, level); ho = struct.unpack_from('<I', s, 0x64)[0]; h = s[ho:ho + 40]; h[4:12] = r8(out.upper() + 'B'); s[0x3a:0x42] = r8(out.upper() + 'C'); s = s[:0x72]; H, F = b'', b''
    struct.pack_into('<H', h, 0x12, level)                                   # casting time: the spell level
    for i, l in enumerate([1] + list(range(2, top + 1))):
        struct.pack_into('<H', h, 0x10, l); struct.pack_into('<HH', h, 0x1e, 1, i); H += bytes(h); F += bytes(eff(67, 1, dur=6 * (base + l), res=cre))
    struct.pack_into('<IHIHH', s, 0x64, 0x72, top, 0x72 + 40 * top, 0, 0); wr(f'spl/{out}.spl', s + H + F)


for l in range(1, 10): wr(f'spl/ny#dhx{l}.spl', spell('spl/ny#sdrs.spl', [eff(12, p2=0x400000, timing=1, dice=(l, 6))]))

# --- level 3, the Kamadrake ---
wr('cre/ny#ckam.cre', rd('cre/ny#cdrl.cre'))
fx = [f for f in effects('spl/ny#sdrb.spl') if struct.unpack_from('<H', f)[0] in (215, 165) and f[0x14:0x1c] != r8('NY#SDBH')]
s = spell('spl/ny#sdrb.spl', fx + [eff(146, 2, p2=1, timing=1, res='NY#CKAMS')]); struct.pack_into('<H', s, 0x1c, 4); struct.pack_into('<I', s, 0x34, 1); struct.pack_into('<H', s, 0x72 + 0x12, 1); wr('spl/ny#ckamb.spl', s)
z = rd('spl/ny#sdrs.spl'); wr('spl/ny#ckams.spl', z.replace(r8('NY#SDRS'), r8('NY#CKAMS')))         # save vs. Breath or asleep 2 rounds; allies and elves spared
fx = effects('spl/ny#sdrs.spl')[1:3]
for f in fx: f[0x14:0x1c] = r8('NY#CKAMN')
wr('spl/ny#ckamn.spl', spell('spl/ny#sdrs.spl', fx + [eff(39, p2=1, resist=1, dur=6, save=1, special=14), eff(215, resist=1, dur=6, res='NY#SDRZ', save=1)]))     # a bite: save vs. Spell or asleep 1 round
summoning(3, 'NY#CKAM', 'ny#dh3')

# --- level 2, the Draconic Swamplight Lynx: an ally of the back rows (each at one enemy, magic resistance applies) ---
def single(name, fx, rng=30, proj=1, self_=False):
    b = spell('spl/ny#sdrs.spl', fx); struct.pack_into('<H', b, 0x1c, 4); struct.pack_into('<I', b, 0x34, 1); h = 0x72; b[h + 0x0c] = 5 if self_ else 1; struct.pack_into('<HHH', b, h + 0x0e, rng, 1, 1); struct.pack_into('<H', b, h + 0x26, proj); wr(f'spl/{name}.spl', b)


R_ = 6
single('ny#clyxf', [eff(0, p1=-2, resist=1, dur=4 * R_), eff(116, resist=1, timing=1), eff(328, p2=70, resist=1, dur=4 * R_, special=1),            # Faerie Fire: AC -2, seen, 4 rounds, no save
                    eff(9, p1=0x32E66400, p2=0x1900FF, resist=1, dur=4 * R_), eff(215, p2=1, resist=1, dur=2, res='GLDUSTH'), eff(174, resist=1, timing=1, res='EFF_M08'), eff(139, p1=-1, resist=1, timing=1)])
single('ny#clyxb', [eff(74, resist=1, dur=2 * R_, save=1), eff(142, p2=8, resist=1, dur=2 * R_, save=1), eff(139, p1=-1, resist=1, timing=1, save=1), eff(141, p2=17, resist=1, timing=1), eff(174, resist=1, timing=1, res='EFF_M58')], proj=184)      # Blinding Light: save vs. Spell, 2 rounds
single('ny#clyxd', [eff(45, resist=1, dur=R_, save=1), eff(142, p2=55, resist=1, dur=R_, save=1), eff(139, p1=-1, resist=1, timing=1, save=1), eff(141, p2=6, resist=1, timing=1)])                                                                   # Daze: save vs. Spell, 1 round
single('ny#clyxt', [eff(141, 1, p2=38, timing=1), eff(215, 1, p2=1, dur=1, res='SPDIMNDR'), eff(174, 1, timing=1, res='EFF_M09'), eff(222, 1, p1=256, timing=1)], rng=1, self_=True)                                             # the game's Teleport Field on itself: somewhere near
summoning(2, 'NY#CLYX', 'ny#dh2')
