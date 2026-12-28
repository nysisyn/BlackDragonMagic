"""The black dragon's beasts (spell levels 3 to 9, 2026-12-28): the summoning spells
NY#SB<k> (from the Kamadrake's NY#DH2: 7 rounds, 1 more a caster level from the 6th) and
the beasts' scripts. Nine times in ten the beast NY#BT<k>, else the ancestor: one roll
(probabilities 99-10 and 9-0). Run from the mod root. Their strength: tpa/beasts.tpa."""
import struct
r8 = lambda s: s.encode().ljust(8, b'\0')
#      k   level  ancestor   icons (the ancestor's)
B = [('3', 3, 'NY#MDK', 'NY#HMDK'), ('4', 4, 'NY#CAQZ', 'NY#AQZT'), ('5', 5, 'NY#CFYT', 'NY#FYZZ'), ('6', 6, 'NY#CSWB', 'NY#BEST'),
     ('7', 7, 'NY#CCOR', 'NY#CORT'), ('8', 8, 'NY#CPHA', 'NY#PHAT'), ('9', 9, 'NY#CBOG', 'NY#BOGA')]
CHANCE = 10


def eff(op, res, p2, dur, hi, lo):
    x = bytearray(48); struct.pack_into('<HBBiI', x, 0, op, 1, 0, 0, p2); struct.pack_into('<I', x, 0xe, dur); x[0x12], x[0x13] = hi, lo; x[0x14:0x1c] = r8(res); return x


for k, level, anc, icon in B:
    s = bytearray(open('spl/ny#dh2.spl', 'rb').read()); ho, n = struct.unpack_from('<IH', s, 0x64); H, F = b'', b''
    struct.pack_into('<I', s, 0x34, level); s[0x3a:0x42] = r8(icon + 'C')
    levels = list(range(1, 21)) + [l for l in (2 * level + 5, 2 * level + 10) if l > 20]; n = len(levels)      # it lasts no longer after the 20th, but grows
    for i, l in enumerate(levels):
        h = bytearray(s[ho:ho + 40]); g = '3' if l >= 2 * level + 10 else '2' if l >= 2 * level + 5 else ''; struct.pack_into('<H', h, 0x10, l); h[4:12] = r8(icon + 'B')
        struct.pack_into('<H', h, 0x12, max(4, level)); struct.pack_into('<HH', h, 0x1e, 2, 2 * i); t = 6 * max(7, 2 + min(l, 20)); H += bytes(h)
        F += bytes(eff(67, 'NY#BT' + k + g, 1, t, 99, CHANCE)) + bytes(eff(67, anc + g, 1, t, CHANCE - 1, 0))
    s = s[:0x72]; struct.pack_into('<IHIHH', s, 0x64, 0x72, n, 0x72 + 40 * n, 0, 0); open(f'spl/ny#sb{k.lower()}.spl', 'wb').write(s + H + F)

# --- scripts: (timer, rounds, range or None, spell, target, note) ---
NEAR = 'NearestEnemyOf(Myself)'
S = {'3': ('the manti-drake', [('NY_vol', 2, None, 'NY#BT3V', NEAR, 'its volley of spikes')]),
     '5': ('the wyvern', []),
     '4': ('the dracolisk', [('NY_gaze', 5, 20, 'NY#BT4G', NEAR, 'its stone gaze')]),
     '6': ('the dracimera', []),
     '7': ('the draco-hydra', []),
     '8': ('the draco-sphinx', [('NY_ins', 10, None, 'SPPR517', NEAR, "the game's Insect Plague, at the first enemy it sees"),
                                ('NY_mum', 10, None, 'NY#BT8M', 'Myself', 'it raises a mummy, for 10 rounds: one at a time'),
                                ('NY_roar', 10, 12, 'NY#CPHAR', 'Myself', 'its roar, when an enemy is close')]),
     '9': ('the dragon turtle', [('NY_shel', 6, 12, 'NY#CBOGC', 'Myself', 'its Shell, when an enemy is close'),
                                 ('NY_brth', 5, 20, 'NY#BT9B', NEAR, 'its breath of scalding acid')])}
for k, (name, A) in S.items():
    o = f"// NY#BT{k}S: {name} (tpa/beasts.tpa; written by works/beasts/build_beasts.py).\n// Its abilities each have their own timer, and one more, NY_act, keeps them a round apart.\n"
    for t, r, rng, spl, tgt, note in A:
        hold = '  !CheckStatGT(NearestEnemyOf(Myself),0,HELD)\n' if t == 'NY_gaze' else ''
        o += f'''
// {note}, every {r} rounds
IF
  !GlobalTimerNotExpired("{t}","LOCALS")
  !GlobalTimerNotExpired("NY_act","LOCALS")
  !StateCheck(Myself,STATE_DISABLED)
  See({NEAR})
''' + (f'  Range({NEAR},{rng})\n' if rng else '') + hold + f'''THEN
  RESPONSE #100
    SetGlobalTimer("{t}","LOCALS",{6 * r})
    SetGlobalTimer("NY_act","LOCALS",{4 if spl == 'NY#CBOGC' else 6})
    {'ReallyForceSpellRES' if t == 'NY_gaze' else 'ForceSpellRES'}("{spl}",{tgt})
END
'''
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
