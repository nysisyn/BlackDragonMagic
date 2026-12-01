"""Bladebite (NY#MBBT), Manifest Heritage level 3: the disciple calls a spirit
snake. The creature NY#CBBT is the game's Spirit Snake of the shaman
(BG2EE SPSNAK3: 23 HP, AC 1, THAC0 13, 2 poisoned bites, its ring of
immunities SPRNGS03 and its spirit script SPIRDTH kept), immune to acid as the
other spirits; names set at install. The spell: Manifest Heritage's frame
(build_heritage.build_spell): a point within 30 ft., 1 turn + 1 round per
level, casting time 3. Icons NY#MBBTB / C from works/icons/rsi/ny#mbbt_*.
Usage: build_bladebite.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
c = bytearray(open(os.path.join(HERE, 'spsnak3_bg2ee.cre'), 'rb').read())
struct.pack_into('<ii', c, 0x08, -1, -1)            # names: at install
struct.pack_into('<I', c, 0x14, 0)                  # no experience
c[0x5c] = 100                                       # immune to acid
open(P('cre', 'ny#cbbt.cre'), 'wb').write(c)
sys.argv = ['build_heritage.py', '/tmp/unused.cre', MOD]
sys.path.insert(0, P('works', 'restructure'))
import build_heritage as bh
bh.build_spell(dict(code='BBT', lvl=3))
print('ok')
