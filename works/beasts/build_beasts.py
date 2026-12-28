"""The black dragon's beasts (spell levels 3 to 9, 2026-12-28): the summoning spells
NY#SB<k> (from the Kamadrake's NY#DH2: 7 rounds, 1 more a caster level from the 6th) and
the beasts' scripts. 60% the beast NY#BT<k>, 35% the greater one NY#BT<k>G, 5% the
ancestor: one roll. Opcode 328: the caster's spell state NY_HERITAGE (its number by the .tpa). Run from the mod root. Their strength: tpa/beasts.tpa."""
import struct
r8 = lambda s: s.encode().ljust(8, b'\0')
#      k   level  ancestor   icons (the ancestor's)
B = [('3', 3, 'NY#MDK', 'NY#HMDK'), ('4', 4, 'NY#CAQZ', 'NY#AQZT'), ('5', 5, 'NY#CFYT', 'NY#FYZZ'), ('6', 6, 'NY#CSWB', 'NY#BEST'),
     ('7', 7, 'NY#CCOR', 'NY#CORT'), ('8', 8, 'NY#CPHA', 'NY#PHAT'), ('9', 9, 'NY#CBOG', 'NY#BOGA')]
GREATER, ANCESTOR = 35, 5                       # percent, as the game's Conjure Elementals: 60, 35, 5


def eff(op, res, p2, dur, hi, lo, special=0):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, 1, 0, 0, p2); struct.pack_into('<I', x, 0xe, dur); x[0x12], x[0x13] = hi, lo; x[0x14:0x1c] = r8(res); struct.pack_into('<I', x, 0x2c, special); return x


for k, level, anc, icon in B:
    s = bytearray(open('spl/ny#dh2.spl', 'rb').read()); ho, n = struct.unpack_from('<IH', s, 0x64); H, F = b'', b''
    struct.pack_into('<I', s, 0x34, level); s[0x3a:0x42] = r8(icon + 'C')
    levels = list(range(1, 21)) + [l for l in (2 * level + 5, 2 * level + 10) if l > 20]; n = len(levels)      # it lasts no longer after the 20th, but grows
    for i, l in enumerate(levels):
        h = bytearray(s[ho:ho + 40]); g = '3' if l >= 2 * level + 10 else '2' if l >= 2 * level + 5 else ''; struct.pack_into('<H', h, 0x10, l); h[4:12] = r8(icon + 'B')
        struct.pack_into('<H', h, 0x12, max(4, level)); struct.pack_into('<HH', h, 0x1e, 4, 4 * i); t = 6 * max(7, 2 + min(l, 20)); H += bytes(h)
        F += bytes(eff(328, '', 0, t, 100, 0, 1)) + bytes(eff(67, 'NY#BT' + k + g, 1, t, 99 - GREATER - ANCESTOR, 0)) \
            + bytes(eff(67, 'NY#BT' + k + 'G' + g, 1, t, 99 - ANCESTOR, 100 - GREATER - ANCESTOR)) + bytes(eff(67, anc + g, 1, t, 99, 100 - ANCESTOR))
    s = s[:0x72]; struct.pack_into('<IHIHH', s, 0x64, 0x72, n, 0x72 + 40 * n, 0, 0); open(f'spl/ny#sb{k.lower()}.spl', 'wb').write(s + H + F)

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

SWARMS = '''// the swarms, one after another without a gap: the game's Creeping Doom (3 rounds), its Insect Plague
// (6 rounds), its Summon Insects; each every 10 rounds. NY_swrm waits for the one before to end
// Creeping Doom
IF
  !GlobalTimerNotExpired("NY_doom","LOCALS")
  !GlobalTimerNotExpired("NY_swrm","LOCALS")
  !GlobalTimerNotExpired("NY_act","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See(NearestEnemyOf(Myself))
THEN
  RESPONSE #100
    SetGlobalTimer("NY_doom","LOCALS",60)
    SetGlobalTimer("NY_swrm","LOCALS",18)
    SetGlobalTimer("NY_act","LOCALS",6)
    ForceSpellRES("SPPR717",NearestEnemyOf(Myself))
END

// Insect Plague
IF
  !GlobalTimerNotExpired("NY_ins","LOCALS")
  !GlobalTimerNotExpired("NY_swrm","LOCALS")
  !GlobalTimerNotExpired("NY_act","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See(NearestEnemyOf(Myself))
THEN
  RESPONSE #100
    SetGlobalTimer("NY_ins","LOCALS",60)
    SetGlobalTimer("NY_swrm","LOCALS",36)
    SetGlobalTimer("NY_act","LOCALS",6)
    ForceSpellRES("SPPR517",NearestEnemyOf(Myself))
END

// Summon Insects, on one enemy
IF
  !GlobalTimerNotExpired("NY_bug","LOCALS")
  !GlobalTimerNotExpired("NY_swrm","LOCALS")
  !GlobalTimerNotExpired("NY_act","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See(NearestEnemyOf(Myself))
THEN
  RESPONSE #100
    SetGlobalTimer("NY_bug","LOCALS",60)
    SetGlobalTimer("NY_swrm","LOCALS",6)
    SetGlobalTimer("NY_act","LOCALS",6)
    ForceSpellRES("SPPR319",NearestEnemyOf(Myself))
END

'''

# --- scripts: (timer, rounds, range or None, spell, target, note) ---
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


NEAR = 'NearestEnemyOf(Myself)'
S = {'3': ('the manti-drake', [('NY_vol', 1, None, 'NY#BT3V', NEAR, 'its volley of spikes, at once (no casting: its shots go on)')]),
     '5': ('the wyvern', []),
     '4': ('the dracolisk', [('NY_gaze', 5, 20, 'NY#BT4G', NEAR, 'its stone gaze')]),
     '6': ('the dracimera', [('NY_brth', 5, 10, 'NY#BT6B', NEAR, 'its acid breath, version I (10 ft., 4d4)')]),
     '6G': ('the greater dracimera', [('NY_brth', 4, 20, 'NY#BT6GB', NEAR, 'its acid breath, version II (20 ft., 8d4)')]),
     '7': ('the draco-hydra', []),
     '8': ('the draco-sphinx', [('NY_mum', 10, None, 'NY#BT8M', 'Myself', 'it raises a mummy, for 10 rounds: one at a time')]),
     '9': ('the dragon turtle', [('NY_shel', 6, 12, 'NY#CBOGC', 'Myself', 'its Shell, when an enemy is close'),
                                 ('NY_brth', 5, 20, 'NY#BT9B', NEAR, 'its breath of scalding acid (8d6)')]),
     '9G': ('the greater dragon turtle', [('NY_shel', 6, 12, 'NY#CBOGC', 'Myself', 'its Shell, when an enemy is close'),
                                          ('NY_brth', 4, 20, 'NY#BT9GB', NEAR, 'its breath of scalding acid (10d6)')])}
for k, (name, A) in S.items():
    o = f"// NY#BT{k}S: {name} (tpa/beasts.tpa; written by works/beasts/build_beasts.py).\n// Its abilities each have their own timer, and one more, NY_act, keeps them a round apart.\n\n" + bond({b[0]: b[1] for b in B}[k[0]], 4 if k == '7' else 2)
    if k == '8': o += '\n' + SWARMS.rstrip() + '\n'
    for t, r, rng, spl, tgt, note in A:
        hold = '  !CheckStatGT(NearestEnemyOf(Myself),0,HELD)\n' if t == 'NY_gaze' else ''
        o += f'''
// {note}, every {'round' if r == 1 else f'{r} rounds'}
IF
  !GlobalTimerNotExpired("{t}","LOCALS")
  !GlobalTimerNotExpired("NY_act","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See({NEAR})
''' + (f'  Range({NEAR},{rng})\n' if rng else '') + hold + f'''THEN
  RESPONSE #100
    SetGlobalTimer("{t}","LOCALS",{6 * r})
    SetGlobalTimer("NY_act","LOCALS",{4 if spl == 'NY#CBOGC' else 6})
    {'ReallyForceSpellRES' if t in ('NY_gaze', 'NY_vol') else 'ForceSpellRES'}("{spl}",{tgt})
END
'''
    if k == '5': o += '\n' + PICK.rstrip() + '\n'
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
    open(f'baf/ny#bt{k.lower()}s.baf', 'w').write(o)

# --- the ancestors' scripts (written by hand) and Nydra'Nath's: the same bond, between its marks ---
for f, level, *low in (('mdks', 3), ('caqzs', 4), ('cfyts', 5), ('cswbs', 6), ('ccors', 7, 6), ('cphas', 8), ('cbogs', 9), ('cnyds', 9, 6)):
    p = f'baf/ny#{f}.baf'; s = open(p).read()
    if '// --- bond ---' in s: i = s.index('// --- bond ---'); m = '// --- bond, end ---\n'; s = s[:i] + bond(level, *low) + s[s.index(m) + len(m):]
    else: i = s.index('// as it appears'); s = s[:i] + bond(level, *low) + '\n' + s[i:]
    open(p, 'w').write(s)
