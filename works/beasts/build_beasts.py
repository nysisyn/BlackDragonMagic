"""The black dragon's beasts, from table.py: the seven spells spl/ny#sb<level>.spl (from the
Kamadrake's NY#DH2: 7 rounds, 1 more a caster level from the 6th), the scripts baf/ny#b<beast><age>s.baf and
the creatures' list tpa/beasts_list.tpa (NY#MAKE_BEAST: tpa/beasts.tpa). Even odds, one roll. Opcode 328: the
caster's spell state NY_HERITAGE (its number by the .tpa). Also the ancestors' bond block. Run from the mod root."""
import glob, os, struct
from table import *
r8 = lambda s: s.encode().ljust(8, b'\0')
ICON = {3: 'NY#HMDK', 4: 'NY#AQZT', 5: 'NY#FYZZ', 6: 'NY#BEST', 7: 'NY#CORT', 8: 'NY#PHAT', 9: 'NY#BOGA'}


def eff(op, res, p2, dur, hi, lo, special=0):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, 1, 0, 0, p2); struct.pack_into('<I', x, 0xe, dur); x[0x12], x[0x13] = hi, lo; x[0x14:0x1c] = r8(res); struct.pack_into('<I', x, 0x2c, special); return x


for level, who in SPELLS.items():
    s = bytearray(open('spl/ny#dh2.spl', 'rb').read()); ho, n = struct.unpack_from('<IH', s, 0x64); H, F = b'', b''; icon = ICON[level]; m = len(who) + 1
    struct.pack_into('<I', s, 0x34, level); s[0x3a:0x42] = r8(icon + 'C')
    levels = list(range(1, 21)) + [l for l in (2 * level + 5, 2 * level + 10) if l > 20]; n = len(levels)      # it lasts no longer after the 20th, but grows
    for i, l in enumerate(levels):
        h = bytearray(s[ho:ho + 40]); g = '3' if l >= 2 * level + 10 else '2' if l >= 2 * level + 5 else ''; struct.pack_into('<H', h, 0x10, l); h[4:12] = r8(icon + 'B')
        struct.pack_into('<H', h, 0x12, max(4, level)); struct.pack_into('<HH', h, 0x1e, m, m * i); t = 6 * max(7, 2 + min(l, 20)); H += bytes(h)
        F += bytes(eff(328, '', 0, t, 100, 0, 1)) + b''.join(bytes(eff(67, f'NY#B{b}{a}{g}', 1, t, hi, lo)) for (b, a), (lo, hi) in zip(who, odds(len(who))))
    s = s[:0x72]; struct.pack_into('<IHIHH', s, 0x64, 0x72, n, 0x72 + 40 * n, 0, 0); open(f'spl/ny#sb{level}.spl', 'wb').write(s + H + F)

PICK = '''// its bite (two times in five) or its sting (three), chosen again every 2 rounds: the game's wyvern's script
IF
  !GlobalTimerNotExpired("NY_pick","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See(NearestEnemyOf(Myself))
THEN
  RESPONSE #40
    SelectWeaponAbility(35,0)
    SetGlobalTimer("NY_pick","LOCALS",12)
    Continue()
  RESPONSE #60
    SelectWeaponAbility(36,0)
    SetGlobalTimer("NY_pick","LOCALS",12)
    Continue()
END

'''


def bond(level, low=2):
    """killed (not when its time ends), its summoner takes 1d4 Necrotic damage a spell level: the felines' block (baf/ny#ckams.baf). low: those that regenerate die a little sooner, or they would climb back before the
    script sees them at 1 hit point"""
    s = open('baf/ny#ckams.baf').read(); i = s.index('// killed: its summoner'); j = s.index('// the breath of sleep')
    home = '''// at home in the marsh: Spike Growth does nothing to it (NY#HOME, tpa/creatures.tpa)
IF
  Global("NY_home","LOCALS",0)
THEN
  RESPONSE #100
    SetGlobal("NY_home","LOCALS",1)
    ApplySpellRES("NY#HOME",Myself)
    Continue()
END

'''
    return '// --- bond ---\n' + home + s[i:j].replace('NY#DHX2', f'NY#DHX{level}').replace('HPLT(Myself,2)', f'HPLT(Myself,{low})') + '// --- bond, end ---\n'


# --- the scripts: (timer, rounds, range or None, spell, target, note), first come first served ---
NEAR = 'NearestEnemyOf(Myself)'
B2 = ('NY_brth', 5, 20, 'NY#MDKB', NEAR, 'its acid breath, version II (20 ft., 8d4)')
B3 = ('NY_brth', 5, 30, 'NY#CSWBD', NEAR, 'its acid breath, version III (30 ft., 12d4)')
VOLLEY = ('NY_vol', 1, None, 'NY#BMV', NEAR, 'its volley of spikes, at once (no casting: its shots go on)')
CRY = ('NY_cry', 6, 15, 'NY#BGC', 'Myself', 'its piercing cry, when an enemy is close')
GAZE = lambda r: ('NY_gaze', r, 20, 'NY#BLG', NEAR, 'its stone gaze')
MUMMY = ('NY_mum', 10, None, 'NY#BSM', 'Myself', 'it raises a mummy, for 10 rounds: one at a time')
SHELL = ('NY_shel', 6, 12, 'NY#CBOGC', 'Myself', 'its shell, when an enemy is close')
# the swarms: one after another, each every 10 rounds (NY_swrm waits for the one before to end)
SWARM = {'doom': ('NY_doom', 10, None, 'SPPR717', NEAR, "the game's Creeping Doom (3 rounds)", 18), 'plague': ('NY_ins', 10, None, 'SPPR517', NEAR, "the game's Insect Plague (6 rounds)", 36),
         'bugs': ('NY_bug', 10, None, 'SPPR319', NEAR, "the game's Summon Insects, on one enemy", 6)}
ACTS = {('M', 2): [VOLLEY], ('M', 3): [B2, VOLLEY], ('G', 2): [CRY], ('G', 3): [CRY, B2], ('L', 2): [GAZE(5)], ('L', 3): [GAZE(3), B2], ('C', 3): [B3], ('W', 3): [B3], ('H', 3): [B3],
        ('S', 1): [SWARM['bugs']], ('S', 2): [SWARM['plague'], SWARM['bugs'], MUMMY], ('S', 3): [SWARM['doom'], SWARM['plague'], SWARM['bugs'], MUMMY, B3],
        ('D', 2): [SHELL], ('D', 3): [SHELL, ('NY_brth', 5, 30, 'NY#CBOGB', NEAR, 'its breath of scalding acid (30 ft., 12d6)')]}
for f in set(glob.glob('baf/ny#b[mglcwhsd][123]s.baf') + glob.glob('baf/ny#bt[3-9]*s.baf')): os.remove(f)
for (b, a) in BEASTS:
    k = BEASTS[b, a][0]
    o = f"// NY#B{b}{a}S (tpa/beasts.tpa; written by works/beasts/build_beasts.py).\n// Its abilities each have their own timer, and one more, NY_act, keeps them a round apart.\n\n" + bond(k, {1: 4, 2: 4, 3: 6}[a] if b == 'H' else 2)
    for t, r, rng, spl, tgt, note, *wait in ACTS.get((b, a), []):
        o += f'''
// {note}, every {'round' if r == 1 else f'{r} rounds'}
IF
  !GlobalTimerNotExpired("{t}","LOCALS")
''' + ('  !GlobalTimerNotExpired("NY_swrm","LOCALS")\n' if wait else '') + f'''  !GlobalTimerNotExpired("NY_act","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See({NEAR})
''' + (f'  Range({NEAR},{rng})\n' if rng else '') + ('  !CheckStatGT(NearestEnemyOf(Myself),0,HELD)\n' if t == 'NY_gaze' else '') + f'''THEN
  RESPONSE #100
    SetGlobalTimer("{t}","LOCALS",{6 * r})
''' + (f'    SetGlobalTimer("NY_swrm","LOCALS",{wait[0]})\n' if wait else '') + f'''    SetGlobalTimer("NY_act","LOCALS",{4 if t == 'NY_shel' else 6})
    {'ReallyForceSpellRES' if t in ('NY_gaze', 'NY_vol') else 'ForceSpellRES'}("{spl}",{tgt})
END
'''
    if b == 'W': o += '\n' + PICK.rstrip() + '\n'
    o += f'''
// else its weapon, when it has nothing else to do (so the player's orders are kept)
IF
  ActionListEmpty()
  !StateCheck(Myself,STATE_DISABLED)
  See({NEAR})
THEN
  RESPONSE #100
    AttackReevaluate({NEAR},15)
END
'''
    open(f'baf/ny#b{b.lower()}{a}s.baf', 'w').write(o)

# --- the creatures' list ---
o = '// The black dragon\'s beasts, the list (written by works/beasts/build_beasts.py from table.py)\n'
q = lambda n: f'"{n}"' if n < 0 else n
for i, s in enumerate(ORDER):
    base, weapon = SPECIES[s]; pad = '  ' if s == 'S' else ''
    if s == 'S': o += 'ACTION_IF FILE_EXISTS_IN_GAME ~ny#cpha.cre~ BEGIN\n'
    for a in 1, 2, 3:
        x = stats(s, a); j = 200 + 10 * i + a; w = x['w']
        o += f"{pad}LAF NY#MAKE_BEAST INT_VAR name = RESOLVE_STR_REF (@{j}) weapon_name = RESOLVE_STR_REF (@{200 + 10 * i}) weapon_text = RESOLVE_STR_REF (@{j + 3}) hp = {x['hp']} ac = {q(x['ac'])} thac0 = {x['thac0']} attacks = {x['att']} level = {x['level']} str = {x['str']} resistance = {x['mr']}\n" \
             f"{pad}               plus = {x['plus']} dice = {w[0]} sides = {w[1]} bonus = {w[2]} acid = {x['acid']} STR_VAR code = ~B{s}{a}~ base = ~ny#{base}~ weapon = ~{weapon or ''}~ END\n"
        if s == 'W':
            t = STING[a]; o += f"LAF NY#WYVERN_ARMS INT_VAR name = RESOLVE_STR_REF (@290) text = RESOLVE_STR_REF (@{290 + a}) age = {a} plus = {x['plus']} dice = {w[0]} sides = {w[1]} bonus = {w[2]} sting_dice = {t[0]} sting_sides = {t[1]} sting_bonus = {t[2]} END\n"
    if s == 'S': o += 'END\n'
open('tpa/beasts_list.tpa', 'w').write(o)

# --- the ancestors' scripts (written by hand) and Nydra'Nath's: the same bond, between its marks ---
for f, level, *low in (('mdks', 3), ('caqzs', 4), ('cfyts', 5), ('cswbs', 6), ('ccors', 7, 6), ('cphas', 8), ('cbogs', 9), ('cnyds', 9, 6)):
    p = f'baf/ny#{f}.baf'; s = open(p).read()
    if '// --- bond ---' in s: i = s.index('// --- bond ---'); m = '// --- bond, end ---\n'; s = s[:i] + bond(level, *low) + s[s.index(m) + len(m):]
    else: i = s.index('// as it appears'); s = s[:i] + bond(level, *low) + '\n' + s[i:]
    open(p, 'w').write(s)
