"""The ordinary icons NY#<spell>C (spellbook) and NY#<spell>B (stone plate)
from the RSI art works/icons/rsi/<spell>_C_80.png, in its own colours
(installed when Remastered Spell Icons is not).
Usage: art_icons.py <spell, e.g. ny#sdrk> [mod]
"""
import os, sys
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
SPELL = sys.argv[1].lower()
MOD = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
import breath_icons
breath_icons.MOD = MOD
from breath_icons import plate
from build_heritage import write_icon

art = Image.open(P('works', 'icons', 'rsi', f'{SPELL}_C_80.png')).convert('RGBA')
art = art.crop(art.getchannel('A').getbbox())
k = 30 / max(art.size)
art = art.resize((max(1, round(art.width * k)), max(1, round(art.height * k))), Image.LANCZOS)
art.putalpha(art.getchannel('A').point(lambda v: 255 if v >= 110 else 0))
c = Image.new('RGBA', (32, 32)); c.alpha_composite(art, ((32 - art.width) // 2, (32 - art.height) // 2))
b = plate(); g = c.copy(); g.thumbnail((25, 25), Image.LANCZOS)
g.putalpha(g.getchannel('A').point(lambda v: 255 if v >= 110 else 0))
b.alpha_composite(g, ((b.width - g.width) // 2, (b.height - g.height) // 2))
c.save(P('works', 'icons', f'{SPELL}c.png')); b.save(P('works', 'icons', f'{SPELL}b.png'))
write_icon(P('bam', f'{SPELL}c.bam'), c); write_icon(P('bam', f'{SPELL}b.bam'), b)
print('ok')
