"""Dragon Wings: the wings item NY#TWNGW (itm/ny#twngw.itm), 2026-12-01.
From BG2:EE's WINGS01.ITM (works/wings/wings01_bg2ee.itm): helmet, animation
code ZW (the 1PP attachable wings, drawn on the elf avatars only); names set
at install (-1 here); not movable, displayable, magical; protects from
critical hits as a helmet (flag 0x02000000 cleared: flags 0x68); usable by anyone; icons NY#TWNGI (the game's
IWINGS01 darkened, bam/ny#twngi.bam); equipped: opcode 7, colour range 6 of
the helmet (0x36: the wings' palette indices 76-87) = gradient 136 (MPALETTE:
dark grey to black).
The animation itself, WQ[LMNS]ZW*.BAM (56 files, BG2:EE's PaperDol.bif), is
stored in bam/wings and copied only if the game lacks it. (The WP?ZW* files
of the same games are empty placeholders: not needed.)
Usage: build_wings_item.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import mk_eff
b = bytearray(open(os.path.join(HERE, 'wings01_bg2ee.itm'), 'rb').read())
struct.pack_into('<ii', b, 0x08, -1, -1); struct.pack_into('<ii', b, 0x50, -1, -1)
struct.pack_into('<I', b, 0x18, 0x68)      # protects from critical hits, as a helmet (2026-12-01)
struct.pack_into('<I', b, 0x1e, 0); b[0x29] = b[0x2b] = b[0x2d] = b[0x2f] = 0
for o in (0x3a, 0x44, 0x58): b[o:o + 8] = b'NY#TWNGI'
struct.pack_into('<IHH', b, 0x6a, len(b), 0, 1)
open(os.path.join(MOD, 'itm', 'ny#twngw.itm'), 'wb').write(bytes(b) + bytes(mk_eff(7, tg=1, p1=136, p2=0x36, tm=2)))
print('ok')
