"""Summon Black Manti-Drake (test, 2026-12-02): a level 5 spell that calls two
black manti-drakes side by side, one blurred (as the other spirits) and one
not, to compare. Builds:
  - the IWD-style (monster_icewind, E000) animation NYMD from the drawn sheet
    mantidrake_sheet.png: 8 rows (directions), 6 columns (walk frames), cyan
    background; the other sequences are made from these frames (stance,
    breathing, a lunge for the attacks, a recoil, a fall for the death);
  - the creatures NY#CMDK (blurred) and NY#CMDN (not), their weapons
    NY#CMDKW / NY#CMDNW (spikes thrown at range, as Melf's Acid Arrow's
    missile), their script NY#CMDKS, the spell NY#MMDK and placeholder icons.

  python3 build_mantidrake.py <WYVERNSU.CRE of BG2:EE>
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import Res, mk_eff, eop
import build_heritage as bh
import sheet_anim

WYV = sys.argv[1]
ROUND = 6
PRO_ACID_ARROW = 102                     # Melf's Acid Arrow's missile (SPWI211)

# ---------------------------------------------------------------- game files
MDK = dict(code='MDK', lvl=5, hp=50, ac=3, thac0=12, apr=2, clvl=7, saves=(10, 12, 11, 12, 13),
           st=(17, 5, 12, 15, 15, 8))


def build_cres():
    for code in ('MDK', 'MDN'):
        s = dict(MDK, code=code)
        bh.build_cre(s)
        c = bytearray(open(P('cre', f'ny#c{code.lower()}.cre'), 'rb').read())
        bh.w8(c, 0x248, 'NY#CMDKS')                     # both: the same script
        open(P('cre', f'ny#c{code.lower()}.cre'), 'wb').write(c)


def build_weapons():
    r = Res(P('itm', 'ny#cnydw.itm'))
    b = r.base
    struct.pack_into('<ii', b, 0x08, -1, -1); struct.pack_into('<ii', b, 0x50, -1, -1)
    struct.pack_into('<I', b, 0x60, 1)                  # +1
    keep = [e for e in r.glob if eop(e) in (101, 206, 65)]   # fear, poison, Line, Darkness; Blur
    tmpl101 = next(e for e in keep if eop(e) == 101)
    tmpl206 = next(e for e in keep if eop(e) == 206)
    extra = []
    for op in (154, 157, 158):                          # entangle, web, grease effects
        e = bytearray(tmpl101); struct.pack_into('<i', e, 8, op); extra.append(e)
    for spell in ('SPPR105', 'SPWI215', 'SPWI101'):     # Entangle, Web, Grease
        e = bytearray(tmpl206); e[0x14:0x1c] = spell.encode().ljust(8, b'\0'); struct.pack_into('<i', e, 4, -1)
        extra.append(e)
    hb, el = r.heads[0]
    hb[0] = 2                                           # ranged
    struct.pack_into('<H', hb, 0x0e, 40)                # range
    struct.pack_into('<h', hb, 0x14, 0)                 # THAC0 bonus
    hb[0x16] = 6; hb[0x18] = 1
    struct.pack_into('<h', hb, 0x1a, 1)                 # 1d6+1
    struct.pack_into('<H', hb, 0x1c, 1)                 # piercing
    struct.pack_into('<H', hb, 0x2a, PRO_ACID_ARROW)
    hb[0x2c:0x32] = bytes(6)                            # no melee swing
    acid = [e for e in el if eop(e) == 12][:1]
    if acid:
        e = bytearray(acid[0])
        struct.pack_into('<iI', e, 4, 0, 0x10000)       # acid
        struct.pack_into('<II', e, 0x1c, 1, 4)          # 1d4
        struct.pack_into('<I', e, 0x24, 0)              # no save
    else:
        e = mk_eff(12, tg=2, p2=0x10000, dn=1, ds=4)
    r.heads[0] = [hb, [e]]
    r.glob = keep + extra
    r.save(P('itm', 'ny#cmdkw.itm'))
    r.glob = [e for e in keep if eop(e) != 65] + extra    # the same, not blurred
    r.save(P('itm', 'ny#cmdnw.itm'))


def build_spell():
    s = dict(code='MDK', lvl=5)
    bh.build_spell(s)                                   # NY#MMDK, one summoning of NY#CMDK
    r = Res(P('spl', 'ny#mmdk.spl'))
    for hb, el in r.heads:
        e2 = bytearray(el[0]); e2[0x14:0x1c] = b'NY#CMDN\0'
        el.insert(1, e2)
    r.save(P('spl', 'ny#mmdk.spl'))


def build_script():
    open(P('baf', 'ny#cmdks.baf'), 'w').write(
        '// Black manti-drake (test): throws its spikes at the nearest enemy.\n' + bh.MELEE)


if __name__ == '__main__':
    n = sheet_anim.build(os.path.join(HERE, 'mantidrake_sheet.png'), 'nymd', P('bam'), 0.75)
    build_cres(); build_weapons(); build_spell(); build_script()
    bh.build_icons(dict(code='MDK'), 'nymdsd.bam')
    print('frames', n)
