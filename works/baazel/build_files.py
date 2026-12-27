"""Baazel'Split's creature NY#CBAZ (from NY#MDK), his Darkness NY#CBAZD (from the
Wing Buffet NY#CNYDF: the enemies around him), his Invisibility NY#CBAZI and
his summoning NY#BAAZ / NY#BAAZE (from NY#HMDK). Run from the mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre'); b[0x248:0x250] = r8('NY#CBAZS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CBAZW')
wr('cre/ny#cbaz.cre', b)
s = rd('spl/ny#hmdk.spl')
wr('spl/ny#baaz.spl', s.replace(b'NY#HMDKE', r8('NY#BAAZE')).replace(b'NY#HMDKB', b'NY#BAAZB').replace(b'NY#HMDKC', b'NY#BAAZC'))
e = rd('eff/ny#hmdke.eff'); assert r8('NY#MDK') in e; wr('eff/ny#baaze.eff', e.replace(r8('NY#MDK'), r8('NY#CBAZ')))


def eff(op, tgt=2, p1=0, p2=0, timing=0, resist=1, dur=0, res='', dice=(0, 0), save=0, bonus=0, special=0):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, tgt, 0, p1, p2); x[0xc] = timing; x[0xd] = resist
    struct.pack_into('<I', x, 0xe, dur); x[0x12] = 100; x[0x14:0x1c] = r8(res)
    struct.pack_into('<IIIiI', x, 0x1c, *dice, save, bonus, special); return x


def spell(name, fx, pro):
    m = rd('spl/ny#cnydf.spl'); ho, hn, fo = struct.unpack_from('<IHI', m, 0x64); assert hn == 1
    struct.pack_into('<HH', m, ho + 0x1e, len(fx), 0); struct.pack_into('<H', m, ho + 0x26, pro)
    struct.pack_into('<I', m, 0x6a, ho + 40); struct.pack_into('<HH', m, 0x6e, 0, 0); wr(f'spl/{name}.spl', m[:ho + 40] + b''.join(fx))


# Darkness: blinded 3 rounds, save vs. Spell at -2; the disciple's black puffs
spell('ny#cbazd', [eff(174, 1, timing=1, resist=2, res='EFF_M10'), eff(215, 1, p2=0, timing=0, resist=2, dur=4, res='NY#SDRKS'),
                   eff(215, 2, p2=1, timing=0, dur=4, res='NY#SDRKS', save=1, bonus=-2),
                   eff(74, 2, dur=18, save=1, bonus=-2), eff(142, 2, p2=8, dur=18, save=1, bonus=-2)], 3003)
# Improved Invisibility (the game's SPWI405), 3 rounds, on himself
spell('ny#cbazi', [eff(20, 1, p2=1, resist=2, dur=18), eff(20, 1, p2=0, resist=2, dur=18), eff(174, 1, timing=1, resist=2, res='EFF_M33')], 1)
