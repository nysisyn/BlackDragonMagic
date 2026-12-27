"""The Swamp Beast's creature NY#CSWB (from NY#MDK), its miasma NY#CSWBM (from
the Wing Buffet NY#CNYDF: its enemies around it) and its summoning NY#BEST /
NY#BESTE (from NY#HMDK). Its animation: build.py. Run from the mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre'); b[0x248:0x250] = r8('NY#CSWBS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CSWBW')
wr('cre/ny#cswb.cre', b)
s = rd('spl/ny#hmdk.spl')
wr('spl/ny#best.spl', s.replace(b'NY#HMDKE', r8('NY#BESTE')).replace(b'NY#HMDKB', b'NY#BESTB').replace(b'NY#HMDKC', b'NY#BESTC'))
e = rd('eff/ny#hmdke.eff'); assert r8('NY#MDK') in e; wr('eff/ny#beste.eff', e.replace(r8('NY#MDK'), r8('NY#CSWB')))


def eff(op, tgt=2, p1=0, p2=0, timing=0, resist=1, dur=0, res='', dice=(0, 0), save=0, bonus=0, special=0):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, tgt, 0, p1, p2); x[0xc] = timing; x[0xd] = resist
    struct.pack_into('<I', x, 0xe, dur); x[0x12] = 100; x[0x14:0x1c] = r8(res)
    struct.pack_into('<IIIiI', x, 0x1c, *dice, save, bonus, special); return x


# 5 rounds of disease (save vs. Death): 1 damage per 2 seconds, -2 Strength,
# slowed; the Noxious Gas's puff on each
D = 30
fx = [eff(174, 1, timing=1, res='EFF_P05'), eff(215, 2, p2=1, timing=1, res='NY#SNOXP'),
      eff(78, p1=2, p2=3, dur=D, save=4), eff(78, p1=2, p2=4, dur=D, save=4), eff(78, p2=10, dur=D, save=4), eff(142, p2=7, dur=D, save=4)]
m = rd('spl/ny#cnydf.spl'); ho, hn, fo = struct.unpack_from('<IHI', m, 0x64); assert hn == 1
struct.pack_into('<HH', m, ho + 0x1e, len(fx), 0); struct.pack_into('<I', m, 0x6a, ho + 40); struct.pack_into('<HH', m, 0x6e, 0, 0)
wr('spl/ny#cswbm.spl', m[:ho + 40] + b''.join(fx))
