"""Aquazz'atrix's creature NY#CAQZ (from the manti-drake's NY#MDK), its gaze
NY#CAQZG (from the held dracolisk's NY#CDRLG) and the test summoning NY#AQZT /
NY#AQZTE (from NY#HMDK). Run from the mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre')
struct.pack_into('<HH', b, 0x24, 130, 130); struct.pack_into('<hh', b, 0x46, -2, -2)   # 130 HP, AC -2
b[0x248:0x250] = r8('NY#CAQZS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CAQZW')
wr('cre/ny#caqz.cre', b)
wr('spl/ny#caqzg.spl', rd('spl/ny#cdrlg.spl'))
s = rd('spl/ny#hmdk.spl').replace(b'NY#HMDKE', b'NY#AQZTE').replace(b'NY#HMDKB', b'NY#MDRLB').replace(b'NY#HMDKC', b'NY#MDRLC')
wr('spl/ny#aqzt.spl', s)
e = rd('eff/ny#hmdke.eff'); assert e.count(b'NY#MDK\0\0'); wr('eff/ny#aqzte.eff', e.replace(b'NY#MDK\0\0', r8('NY#CAQZ')))
