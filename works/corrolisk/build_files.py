"""Corrolisk's creature NY#CCOR (from NY#MDK), its acid blood NY#CCORB (from the
Animated Breath's NY#TACH) and its summoning NY#CORT / NY#CORTE (from NY#HMDK).
Its animation is the mod's hydra, NYHY (works/hydra_mm7_source). Run from the
mod root."""
import struct
rd = lambda p: bytearray(open(p, 'rb').read())
def wr(p, b): open(p, 'wb').write(bytes(b))
r8 = lambda s: s.encode().ljust(8, b'\0')
b = rd('cre/ny#mdk.cre'); b[0x248:0x250] = r8('NY#CCORS')
io = struct.unpack_from('<I', b, 0x2bc)[0]; assert b[io:io + 8] == r8('NY#MDKW'); b[io:io + 8] = r8('NY#CCORW')
wr('cre/ny#ccor.cre', b)
s = rd('spl/ny#hmdk.spl')
wr('spl/ny#cort.spl', s.replace(b'NY#HMDKE', r8('NY#CORTE')).replace(b'NY#HMDKB', b'NY#CORTB').replace(b'NY#HMDKC', b'NY#CORTC'))
e = rd('eff/ny#hmdke.eff'); assert r8('NY#MDK') in e; wr('eff/ny#corte.eff', e.replace(r8('NY#MDK'), r8('NY#CCOR')))
t = rd('spl/ny#tach.spl'); fo = struct.unpack_from('<I', t, 0x6a)[0]; assert struct.unpack_from('<H', t, fo)[0] == 12
struct.pack_into('<II', t, fo + 0x1c, 2, 6); wr('spl/ny#ccorb.spl', t)                    # 2d6 acid
