"""Fyzz'Tikrana's creature NY#CFYT (from NY#MDK), its Grasping Roots NY#CFYTR (its enemies around it) and its summoning NY#FYZZ /
NY#FYZZE (from NY#HMDK). Its animation: build.py. Run from the mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre'); b[0x248:0x250] = r8('NY#CFYTS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CFYTW')
wr('cre/ny#cfyt.cre', b)
s = rd('spl/ny#hmdk.spl')
wr('spl/ny#fyzz.spl', s.replace(b'NY#HMDKE', r8('NY#FYZZE')).replace(b'NY#HMDKB', b'NY#FYZZB').replace(b'NY#HMDKC', b'NY#FYZZC'))
e = rd('eff/ny#hmdke.eff'); assert r8('NY#MDK') in e; wr('eff/ny#fyzze.eff', e.replace(r8('NY#MDK'), r8('NY#CFYT')))


def eff(op, tgt=2, p1=0, p2=0, timing=0, resist=1, dur=0, res='', dice=(0, 0), save=0, bonus=0, special=0):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, tgt, 0, p1, p2); x[0xc] = timing; x[0xd] = resist
    struct.pack_into('<I', x, 0xe, dur); x[0x12] = 100; x[0x14:0x1c] = r8(res)
    struct.pack_into('<IIIiI', x, 0x1c, *dice, save, bonus, special); return x


# Grasping Roots: its enemies around it (save vs. Spell at -2) are held to the ground 3
# rounds, by Nydra'Nath's swamp plants (NY#CNYDP: the same effects)
src = rd('spl/ny#cnydp.spl'); fo = struct.unpack_from('<I', src, 0x6a)[0]; ho = struct.unpack_from('<I', src, 0x64)[0]; n, i = struct.unpack_from('<HH', src, ho + 0x1e); fx = [eff(174, 1, timing=1, res='EFF_P27')]
for k in range(i, i + n):
    x = src[fo + k * 48:fo + k * 48 + 48]; x[0xd] = 1; struct.pack_into('<Ii', x, 0x24, 1, -2)
    if struct.unpack_from('<I', x, 0xe)[0]: struct.pack_into('<I', x, 0xe, 18)
    fx.append(x)
m = rd('spl/ny#cswbm.spl'); ho, hn, fo = struct.unpack_from('<IHI', m, 0x64); assert hn == 1
struct.pack_into('<HH', m, ho + 0x1e, len(fx), 0); struct.pack_into('<I', m, 0x6a, ho + 40); struct.pack_into('<HH', m, 0x6e, 0, 0)
wr('spl/ny#cfytr.spl', m[:ho + 40] + b''.join(fx))
