"""Summon Black Draco-Sphinx (test, 2026-12-02): a level 7 spell that calls
two black draco-sphinxes side by side, one blurred (as the other spirits) and
one not, to compare. Builds:
  - the animation NYDS (monster_icewind) from the drawn sheet
    dracosphinx_sheet.png (works/restructure/sheet_anim.py);
  - the creatures NY#CDSX (blurred) and NY#CDSN (not), their claws
    NY#CDSXW / NY#CDSNW, their script NY#CDSXS (spells: Hold Person, Melf's
    Acid Arrow, Cure Serious Wounds on itself, once each), the spell NY#MDSX.

  python3 build_dracosphinx.py <WYVERNSU.CRE of BG2:EE>
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import Res, eop
import build_heritage as bh
import sheet_anim

DSX = dict(code='DSX', lvl=7, hp=75, ac=2, thac0=9, apr=2, clvl=10, saves=(8, 10, 9, 9, 11),
           st=(19, 14, 17, 13, 16, 16))


def build_cres():
    for code in ('DSX', 'DSN'):
        bh.build_cre(dict(DSX, code=code))
        c = bytearray(open(P('cre', f'ny#c{code.lower()}.cre'), 'rb').read())
        bh.w8(c, 0x248, 'NY#CDSXS')                     # both: the same script
        open(P('cre', f'ny#c{code.lower()}.cre'), 'wb').write(c)


def build_weapons():
    """claws and fangs: 2d6+2 slashing, +2 weapon. Flying: immune to Grease,
    Entangle, Web and the disciple's Plant Growth (effects and spells)"""
    r = Res(P('itm', 'ny#cnydw.itm'))
    b = r.base
    struct.pack_into('<ii', b, 0x08, -1, -1); struct.pack_into('<ii', b, 0x50, -1, -1)
    struct.pack_into('<I', b, 0x60, 2)
    keep = [e for e in r.glob if eop(e) in (101, 206, 65)]   # fear, poison, Line, Darkness; Blur
    t101 = next(e for e in keep if eop(e) == 101); t206 = next(e for e in keep if eop(e) == 206)
    extra = []
    for op in (154, 157, 158):                          # entangle, web, grease effects
        e = bytearray(t101); struct.pack_into('<i', e, 8, op); extra.append(e)
    for spell in ('SPPR105', 'SPWI215', 'SPWI101', 'NY#SPLG'):   # Entangle, Web, Grease, Plant Growth
        e = bytearray(t206); e[0x14:0x1c] = spell.encode().ljust(8, b'\0'); struct.pack_into('<i', e, 4, -1)
        extra.append(e)
    hb, el = r.heads[0]
    struct.pack_into('<h', hb, 0x14, 0)                 # THAC0 bonus
    hb[0x16] = 6; hb[0x18] = 2
    struct.pack_into('<h', hb, 0x1a, 2)                 # 2d6+2
    struct.pack_into('<H', hb, 0x1c, 3)                 # slashing
    r.heads[0] = [hb, []]
    r.glob = keep + extra
    r.save(P('itm', 'ny#cdsxw.itm'))
    r.glob = [e for e in keep if eop(e) != 65] + extra    # the same, not blurred
    r.save(P('itm', 'ny#cdsnw.itm'))


def build_spell():
    bh.build_spell(dict(code='DSX', lvl=7))             # NY#MDSX, one summoning of NY#CDSX
    r = Res(P('spl', 'ny#mdsx.spl'))
    for hb, el in r.heads:
        e2 = bytearray(el[0]); e2[0x14:0x1c] = b'NY#CDSN\0'
        el.insert(1, e2)
    r.save(P('spl', 'ny#mdsx.spl'))


def once(var, spell, target, cond):
    return ('IF\n' + cond + bh.GUARD +
            f'  GlobalLT("{var}","LOCALS",1)\n  !GlobalTimerNotExpired("NY#CDSXT","LOCALS")\n'
            'THEN\n  RESPONSE #100\n'
            f'    SetGlobal("{var}","LOCALS",1)\n'
            '    SetGlobalTimer("NY#CDSXT","LOCALS",12)\n'
            f'    ReallyForceSpellRES("{spell}",{target})\nEND\n\n')


def build_script():
    enemy = 'NearestEnemyOf(Myself)'
    open(P('baf', 'ny#cdsxs.baf'), 'w').write(
        bh.HEAD + '// Black draco-sphinx (test): a few priest spells, each once per summoning\n'
        '// and 2 rounds apart at least (LOCALS): Cure Serious Wounds on itself when\n'
        "// hurt below half, Hold Person and Melf's Acid Arrow at the nearest enemy;\n"
        '// otherwise it fights with its claws.\n'
        + once('NY#CDSXC', 'SPPR401', 'Myself', '  HPPercentLT(Myself,50)\n')
        + once('NY#CDSXH', 'SPPR208', enemy, f'  See({enemy})\n  Range({enemy},30)\n'
               f'  !StateCheck({enemy},STATE_HELPLESS)\n')
        + once('NY#CDSXF', 'SPWI211', enemy, f'  See({enemy})\n  Range({enemy},30)\n')
        + bh.MELEE)


if __name__ == '__main__':
    n = sheet_anim.build(os.path.join(HERE, 'dracosphinx_sheet.png'), 'nyds', P('bam'), 0.8)
    build_cres(); build_weapons(); build_spell(); build_script()
    bh.build_icons(dict(code='DSX'), 'nydssd.bam')
    print('frames', n)
