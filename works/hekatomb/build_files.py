"""Pharaon Hekatomb I's creature NY#CPHA (from NY#MDK), his Raise Mummy NY#PHMU /
NY#PHMUE and the test summoning NY#PHAT / NY#PHATE. Run from the mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre')
struct.pack_into('<HH', b, 0x24, 120, 120); struct.pack_into('<hh', b, 0x46, -1, -1)      # 120 HP, AC -1
b[0x248:0x250] = r8('NY#CPHAS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CPHAW')
wr('cre/ny#cpha.cre', b)
s = rd('spl/ny#hmdk.spl'); wr('spl/ny#phat.spl', s.replace(b'NY#HMDKE', r8('NY#PHATE')).replace(b'NY#HMDKB', b'NY#PHATB').replace(b'NY#HMDKC', b'NY#PHATC'))
e = rd('eff/ny#hmdke.eff'); wr('eff/ny#phate.eff', e.replace(r8('NY#MDK'), r8('NY#CPHA')))
# Raise Mummy: one header, 10 rounds
ho, hn, fo = struct.unpack_from('<IHI', s, 0x64); h = bytearray(s[ho:ho + 40]); n, i = struct.unpack_from('<HH', h, 0x1e); assert n == 1
f = bytearray(s[fo + i * 48:fo + i * 48 + 48]); struct.pack_into('<I', f, 0xe, 60); f[0x14:0x1c] = r8('NY#PHMUE')
struct.pack_into('<H', h, 0x10, 1); struct.pack_into('<H', h, 0x12, 1); struct.pack_into('<HH', h, 0x1e, 1, 0)
o = bytearray(s[:ho]); struct.pack_into('<IH', o, 0x64, len(o), 1); struct.pack_into('<IHH', o, 0x6a, len(o) + 40, 0, 0)
wr('spl/ny#phmu.spl', o + h + f)
m = e.replace(r8('NY#MDK'), r8('NY#CMUM')); assert m[0x70:0x78] == r8('SPSPEV'); m[0x70:0x78] = r8('SPRAISED')          # Animate Dead's look
wr('eff/ny#phmue.eff', m)
