"""Boganatrazz's creature NY#CBOG (from NY#MDK), its Shell NY#CBOGC, its dive
NY#CBOGD and its surfacing NY#CBOGE (from the Wing Buffet NY#CNYDF), and its
summoning NY#BOGA / NY#BOGAE (from NY#HMDK). Its animation: build.py. Run from
the mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre'); b[0x248:0x250] = r8('NY#CBOGS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CBOGW')
wr('cre/ny#cbog.cre', b)
s = rd('spl/ny#hmdk.spl')
wr('spl/ny#boga.spl', s.replace(b'NY#HMDKE', r8('NY#BOGAE')).replace(b'NY#HMDKB', b'NY#BOGAB').replace(b'NY#HMDKC', b'NY#BOGAC'))
e = rd('eff/ny#hmdke.eff'); assert r8('NY#MDK') in e; wr('eff/ny#bogae.eff', e.replace(r8('NY#MDK'), r8('NY#CBOG')))


def eff(op, tgt=2, p1=0, p2=0, timing=0, resist=2, dur=0, res='', dice=(0, 0), save=0, bonus=0, special=0):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, tgt, 0, p1, p2); x[0xc] = timing; x[0xd] = resist
    struct.pack_into('<I', x, 0xe, dur); x[0x12] = 100; x[0x14:0x1c] = r8(res)
    struct.pack_into('<IIIiI', x, 0x1c, *dice, save, bonus, special); return x


def spell(name, fx, pro, tgt=5, rng=0):
    m = rd('spl/ny#cnydf.spl'); ho, hn, fo = struct.unpack_from('<IHI', m, 0x64); assert hn == 1
    m[ho + 0xc] = tgt; struct.pack_into('<H', m, ho + 0xe, rng)
    struct.pack_into('<HH', m, ho + 0x1e, len(fx), 0); struct.pack_into('<H', m, ho + 0x26, pro)
    struct.pack_into('<I', m, 0x6a, ho + 40); struct.pack_into('<HH', m, 0x6e, 0, 0); wr(f'spl/{name}.spl', m[:ho + 40] + b''.join(fx))


# the Shell: slashing, crushing, piercing and missile resistance +50%, 3 rounds
spell('ny#cbogc', [eff(op, 1, p1=50, p2=0, dur=18) for op in (86, 87, 88, 89)] + [eff(174, 1, timing=1, res='EFF_M60')], 1)
# the dive: to the point aimed at (opcode 124, the game's Dimension Door), out of sight meanwhile
spell('ny#cbogd', [eff(215, 1, p2=2, dur=3, res='NY#SCWTS'), eff(174, 1, timing=1, res='EFF_M09'), eff(20, 1, dur=2), eff(124, 1, timing=4, dur=1)], 1, 4, 100)
# the surfacing: 3d6 acid to the enemies around it, save vs. Breath for half
spell('ny#cboge', [eff(215, 1, p2=0, dur=3, res='NY#SCWTS'), eff(174, 1, timing=1, res='NY#BROAR'),
                   eff(12, 2, p2=0x10000, timing=1, resist=0, dice=(3, 6), save=2, special=0x100), eff(215, 2, p2=0, timing=1, resist=0, res='NY#BSPH')], 3003)
