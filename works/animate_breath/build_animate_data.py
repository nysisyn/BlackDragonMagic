"""Meta-Breath: Animation (level 9; 2026-12-24): the spell and its creature.
  - NY#BANI, the spell (WIZARD_NY_BREATH_ANIMATION), on a point, without a
    projectile (as Call Draconic Ancestor and Dream Flight: with the line's
    projectile, the summoning lost the point and nothing came): the monk's
    breath on the disciple (VVCs NY#BLKM / NY#BLGM, its roar and pause), the
    line NY#BANL cast at the point (opcode 148), GLOBAL NY#DRAGL = the level
    (opcode 265: its script times its life from it), and opcode 177 NY#DRGE
    (opcode 67 NY#DRAG, as Nydra'Nath's NY#HANCE) for 1 round/level + 1
    (the script ends it first); headers for levels 18 to 30;
  - NY#BANL, the line: projectile placeholder 1 (the monk's breath), 8d4
    acid, save vs. Breath for half;
  - NY#DRAG, the liquid dragon: built from Nydra'Nath's creature (the
    planetar's allegiance, summon AI BDSUM00, immunities): 80 HP, AC 2,
    THAC0 9, 3 attacks per 2 rounds, STR 15, level 14 fighter, immune to acid, no
    magic resistance, no regeneration, no see invisible; acid splashes the
    creatures hitting it (opcode 232, NY#TACH: 1d4 acid); no corpse; named
    Animated Breath (the user's choice); its Burst, at will (NY#DRGB, an innate known and
    memorized, as Nydra'Nath's breath); whenever it dies it bursts: NY#DRGX, 8d6 acid around it;
    Animation, name: written at install (tpa/animate.tpa);
  - NY#DRGW, its bite: +2, acid only, 2d6 (opcode 12 on a hit), its base
    damage 0d6+0 as the game's winter wolf's bite (research "Degats acide
    purs en melee"); from Nydra'Nath's sword without its plants, insects
    and Blur;
  - NY#DRGE: opcode 67 NY#DRAG, mode 1: it appears once its resource 2, its
    rising NY#DRIS, has played (in place of the game's portal);
  - NY#DRAGS (baf/), its script; ini/liquid_dragon.ini, its animation.
Usage: build_animate_data.py"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure'))
from iemodel import mk_eff


def w8(b, o, s): b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def eff(op, **kw):
    e = bytearray(mk_eff(op, **kw)); e[0x0d] = 0; return e


# --- the spells ------------------------------------------------------------------
TPL = open(P('spl', 'ny#sdrb.spl'), 'rb').read(); TPL_HO = struct.unpack_from('<I', TPL, 0x64)[0]


def spell(path, heads, level, school, icon='', rng=20, ct=3, flags=0x400):
    hdr = bytearray(TPL[:TPL_HO])
    struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    struct.pack_into('<I', hdr, 0x18, flags); hdr[0x25] = school
    struct.pack_into('<I', hdr, 0x34, level); w8(hdr, 0x3a, icon)
    struct.pack_into('<H', hdr, 0x68, len(heads))
    hs, fx = b'', b''; n = 0
    for lv, tgt, r, proj, effs in heads:
        h = bytearray(TPL[TPL_HO:TPL_HO + 0x28])
        w8(h, 0x04, icon[:-1] + 'B' if icon else ''); h[0x0c] = tgt
        struct.pack_into('<H', h, 0x0e, r); struct.pack_into('<H', h, 0x10, lv); struct.pack_into('<H', h, 0x12, ct)
        struct.pack_into('<HH', h, 0x1e, len(effs), n); struct.pack_into('<H', h, 0x26, proj)
        hs += bytes(h); fx += b''.join(bytes(e) for e in effs); n += len(effs)
    struct.pack_into('<IHH', hdr, 0x6a, TPL_HO + len(hs), 0, 0)
    open(path, 'wb').write(bytes(hdr) + hs + fx)


LEVELS = range(18, 31)
heads = []
for L in LEVELS:
    fx = [eff(165, tg=1, du=2), eff(174, tg=1, tm=1, res='NY#BROAR'),
          eff(215, tg=1, du=5, res='NY#BLKM'), eff(215, tg=1, du=5, res='NY#BLGM'),
          eff(206, tg=1, p1=-1, du=6, res='NY#BANL'),                     # the disciple is not hit by his line (2 s: he was)
          eff(148, tg=1, p2=1, tm=1, res='NY#BANL'),                       # the line, to the point
          eff(265, tg=1, p1=L, tm=1, res='NY#DRAGL'),                      # its script times its life from it
          eff(177, tg=1, p2=2, du=L * 6 + 6, res='NY#DRGE')]               # the dragon, at the point
    heads.append((L, 4, 20, 1, fx))
spell(P('spl', 'ny#bani.spl'), heads, 9, 2, icon='NY#BANIC', flags=0)   # not hostile, as Call Draconic Ancestor (the line is)
acid = eff(12, tg=2, p2=0x10000, sv=2, sp=0x100); struct.pack_into('<II', acid, 0x1c, 8, 4)
spell(P('spl', 'ny#banl.spl'), [(1, 4, 32767, 3001, [acid])], 9, 2, ct=0)

# --- its burst (2026-12-24, the user's idea) ----------------------------------------
# NY#DRGX: 8d6 acid, save vs. Breath for half, 15 ft. around it (128, the game's
# scale), its enemies only, magic resistance ignored; projectile NY#DRGXP
# (placeholder 50); cast by its script when it dies (its time over, a newer
# one, killed: ReallyForceSpellDeadRES) or when it bursts at will (NY#DRGB)
burst = eff(12, tg=2, p2=0x10000, sv=2, sp=0x100); struct.pack_into('<II', burst, 0x1c, 8, 6)
spell(P('spl', 'ny#drgx.spl'), [(1, 1, 32767, 3050, [burst])], 1, 6, ct=0)
d = bytearray(open(P('spl', 'ny#drgx.spl'), 'rb').read()); struct.pack_into('<H', d, 0x1c, 4)   # innate
struct.pack_into('<H', d, 0x22, 0)                                        # no casting animation
open(P('spl', 'ny#drgx.spl'), 'wb').write(d)
p = bytearray(open(P('pro', 'ny#swbdp.pro'), 'rb').read())            # Wither and Bloom's: area, one explosion
struct.pack_into('<I', p, 0x2c, 0x8)                                   # at once, on itself
w8(p, 0x10, ''); w8(p, 0x18, '')
struct.pack_into('<I', p, 0x100, 0); w8(p, 0x104, ''); p[0x11c] = 0
struct.pack_into('<H', p, 0x200, 0x40)                                 # its enemies only
struct.pack_into('<HH', p, 0x204, 128, 128)
w8(p, 0x208, ''); p[0x217] = 255; p[0x218] = 0; struct.pack_into('<H', p, 0x21a, 0)
w8(p, 0x21c, ''); struct.pack_into('<I', p, 0x240, 0)
open(P('pro', 'ny#drgxp.pro'), 'wb').write(p)
# NY#DRGB, Burst: its innate ability (opcode 171 on it), sets LOCALS NY_go
# (opcode 309): its script bursts it
go = eff(309, tg=1, p1=1, tm=1, res='NY_go')
spell(P('spl', 'ny#drgb.spl'), [(1, 5, 0, 1, [go])], 1, 6, icon='NY#BANIC', ct=0, flags=0)
d = bytearray(open(P('spl', 'ny#drgb.spl'), 'rb').read()); struct.pack_into('<H', d, 0x1c, 4)
d[struct.unpack_from('<I', d, 0x64)[0] + 2] = 4                          # its ability's location: innate (it was 'spell': not shown)
struct.pack_into('<H', d, 0x22, 0)                                        # no casting animation
open(P('spl', 'ny#drgb.spl'), 'wb').write(d)

# --- its summoning effect --------------------------------------------------------
e = bytearray(open(P('eff', 'ny#hance.eff'), 'rb').read()); w8(e, 0x30, 'NY#DRAG')
e[0x68:0x70] = bytes(8)                                                 # parameter 5, time applied (once wrongly written)
w8(e, 0x70, 'NY#DRIS')            # resource 2 (0x70): its rising, in place of the portal (it appears when it ends: mode 1)
open(P('eff', 'ny#drge.eff'), 'wb').write(e)

# --- its bite -------------------------------------------------------------------------
d = bytearray(open(P('itm', 'ny#cnydw.itm'), 'rb').read())
u16 = lambda o: struct.unpack_from('<H', d, o)[0]; u32 = lambda o: struct.unpack_from('<I', d, o)[0]
ao, eo, fi, nf = u32(0x64), u32(0x6a), u16(0x6e), u16(0x70)
struct.pack_into('<I', d, 0x60, 2)                                      # +2
struct.pack_into('<i', d, 0x08, -1); struct.pack_into('<i', d, 0x0c, -1)
struct.pack_into('<i', d, 0x50, -1); struct.pack_into('<i', d, 0x54, -1)
o = ao
struct.pack_into('<h', d, o + 0x14, 2); d[o + 0x16] = 6; d[o + 0x18] = 0   # no physical damage: 0d6+0, as the game's
struct.pack_into('<h', d, o + 0x1a, 0); struct.pack_into('<H', d, o + 0x1c, 1)   # winter wolf's bite (WOLFWI2: 0d6+0, cold
struct.pack_into('<I', d, o + 0x26, 0)                                    # by opcode 12); no strength bonus
n, fi2 = u16(o + 0x1e), u16(o + 0x20)
first = eo + fi2 * 48
struct.pack_into('<II', d, first + 0x1c, 2, 6)                            # acid only: 2d6
struct.pack_into('<H', d, o + 0x1e, 1)                                    # without the plants and insects
del d[first + 48:first + 48 * n]
open(P('itm', 'ny#drgw.itm'), 'wb').write(d)
assert d[o + 0x16] == 6 and d[o + 0x18] == 0

# --- the creature ------------------------------------------------------------------
c = bytearray(open(P('cre', 'ny#cnyd.cre'), 'rb').read())
u16 = lambda o: struct.unpack_from('<H', c, o)[0]; u32 = lambda o: struct.unpack_from('<I', c, o)[0]
eo, ec = u32(0x2c4), u32(0x2c8)
keep = []
for i in range(ec):
    x = bytes(c[eo + i * 264:eo + (i + 1) * 264]); op = struct.unpack_from('<I', x, 8)[0]
    if op in (193, 98): continue                                         # no see invisible, no regeneration
    keep.append(x)
tpl = bytearray(keep[0])


def eff2(op, p1=0, p2=0, tm=0, du=0, res=''):
    x = bytearray(tpl)
    struct.pack_into('<IIIiII', x, 0x08, op, 1, 0, p1, p2, tm); struct.pack_into('<I', x, 0x20, du)
    struct.pack_into('<HH', x, 0x24, 100, 0); x[0x28:0x30] = res.encode().ljust(8, b'\0')
    return bytes(x)


keep += [eff2(232, p1=1, p2=0, tm=9, res='NY#TACH'),                     # acid splashes those who hit it
         eff2(206, p1=-1, tm=9, res='NY#BANL')]                            # not hit by the line it rises from (no message)
head = bytearray(c[:0x2d4])
struct.pack_into('<HH', head, 0x24, 80, 80)
struct.pack_into('<hh', head, 0x46, 2, 2); head[0x52] = 9; head[0x53] = 7     # (7: 3 per 2 rounds; 6 until 2026-12-28, 1 per 2) THAC0 9, 3 attacks per 2 rounds (it hit too hard)
head[0x59:0x64] = bytes([0, 0, 0, 100, 0, 0, 0, 0, 0, 0, 0])             # immune to acid, no magic resistance
head[0x234] = 14; head[0x238] = 15; head[0x239] = 0   # STR 15: no bonus (its damage acid only)
w8(head, 0x248, 'NY#DRAGS')                                               # override script; BDSUM00 stays
head[0x280:0x2a0] = b'NY#DRAG'.ljust(32, b'\0')
# sections: effects, items, slots (no spells)
# its 17 spell levels (wizard 1-9, priest 1-7, innate), empty: the engine
# expects them (without them, nothing was summoned, 2026-12-24)
mo, mc = u32(0x2a8), u32(0x2ac); meminfo = bytearray(c[mo:mo + 16 * mc])
for i in range(mc):
    struct.pack_into('<HH', meminfo, i * 16 + 2, 0, 0); struct.pack_into('<II', meminfo, i * 16 + 8, 0, 0)
    if struct.unpack_from('<H', meminfo, i * 16 + 6)[0] == 2:              # innate: its Burst, known and memorized
        struct.pack_into('<HH', meminfo, i * 16 + 2, 1, 1); struct.pack_into('<II', meminfo, i * 16 + 8, 0, 1)
# its Burst, as Nydra'Nath's breath (opcode 171 at its creation gave nothing)
known = b'NY#DRGB\0' + struct.pack('<HH', 0, 2)
memorized = b'NY#DRGB\0' + struct.pack('<I', 1)
off = 0x2d4
struct.pack_into('<II', head, 0x2a0, off, 1); off += len(known)
struct.pack_into('<II', head, 0x2a8, off, mc); off += len(meminfo)
struct.pack_into('<II', head, 0x2b0, off, 1); off += len(memorized)
struct.pack_into('<II', head, 0x2c4, off, len(keep)); off += 264 * len(keep)
item = bytearray(c[u32(0x2bc) + 20:u32(0x2bc) + 40]); w8(item, 0, 'NY#DRGW')
struct.pack_into('<II', head, 0x2bc, off, 1); off += 20
slots = [-1] * 38 + [0, 0]; slots[9] = 0                                  # the bite in the first weapon slot
struct.pack_into('<I', head, 0x2b8, off)
open(P('cre', 'ny#drag.cre'), 'wb').write(bytes(head) + known + bytes(meminfo) + memorized + b''.join(keep) + bytes(item) + struct.pack('<40h', *slots))

# --- its animation -------------------------------------------------------------------
ini = open(os.path.join(HERE, 'game', '7802.ini')).read()
ini = ini.replace('// MSLI_BL black_pudding', '// NY#D: liquid dragon (Meta-Breath: Animation), the game\'s black dragon (MDR2)\n// as living acid, BG1-style monster as the slimes (works/animate_breath)')
ini = ini.replace('new_palette=MSLI_BL\n', '').replace('resref=MSLI', 'resref=NY#D')
ini = ini.replace('ellipse=24', 'ellipse=40').replace('personal_space=4', 'personal_space=6').replace('move_scale=2', 'move_scale=9')
ini = ini.replace('color_chunks=255', 'color_chunks=255').replace('detected_by_infravision=0', 'detected_by_infravision=1')
open(P('ini', 'liquid_dragon.ini'), 'w', newline='\r\n').write(ini)

# --- its script ----------------------------------------------------------------------
baf = ["// The Animated Breath of Meta-Breath: Animation (works/animate_breath).",
       "// Its life: 1 round/level of the disciple (GLOBAL NY#DRAGL, set by the",
       "// spell); at its end it bursts (its death animation) rather than vanish.",
       "// One at a time: a new one sets GLOBAL NY#DRAGW for 2 seconds; the older",
       "// ones burst. Its burst (NY#DRGX: 8d6 acid around it, its enemies) goes",
       "// off whenever it dies: its time over, a newer one, Burst (its innate",
       "// ability: LOCALS NY_go), or killed (Die(), cast dead).", "",
       "// killed: it bursts all the same (unless it already did)",
       "IF", "  Die()", '  Global("NY_burst","LOCALS",0)', "THEN", "  RESPONSE #100",
       '    SetGlobal("NY_burst","LOCALS",1)', '    ReallyForceSpellDeadRES("NY#DRGX",Myself)', "END", "",
       "// Burst, at will",
       "IF", '  Global("NY_go","LOCALS",1)', '  Global("NY_burst","LOCALS",0)', "THEN", "  RESPONSE #100",
       '    SetGlobal("NY_burst","LOCALS",1)', '    ReallyForceSpellRES("NY#DRGX",Myself)', "    Kill(Myself)", "END", ""]
for L in LEVELS:
    baf += ['IF', '  Global("NY_st","LOCALS",0)', '  Global("NY#DRAGL","GLOBAL",%d)' % L, 'THEN', '  RESPONSE #100',
            '    SetGlobalTimer("NY_life","LOCALS",%d)' % (L * 6), '    SetGlobal("NY#DRAGW","GLOBAL",1)',
            '    SetGlobalTimer("NY_w","LOCALS",2)', '    SetGlobal("NY_st","LOCALS",1)', 'END', '']
baf += ['IF', '  Global("NY_st","LOCALS",0)', 'THEN', '  RESPONSE #100', '    SetGlobalTimer("NY_life","LOCALS",108)',
        '    SetGlobal("NY#DRAGW","GLOBAL",1)', '    SetGlobalTimer("NY_w","LOCALS",2)', '    SetGlobal("NY_st","LOCALS",1)', 'END', '',
        'IF', '  Global("NY_st","LOCALS",1)', '  GlobalTimerExpired("NY_w","LOCALS")', 'THEN', '  RESPONSE #100',
        '    SetGlobal("NY#DRAGW","GLOBAL",0)', '    SetGlobal("NY_st","LOCALS",2)', 'END', '',
        '// a newer one is here: this one bursts', 'IF', '  Global("NY_st","LOCALS",2)', '  Global("NY#DRAGW","GLOBAL",1)',
        '  Global("NY_burst","LOCALS",0)', 'THEN',
        '  RESPONSE #100', '    SetGlobal("NY_burst","LOCALS",1)', '    ReallyForceSpellRES("NY#DRGX",Myself)', '    Kill(Myself)', 'END', '',
        '// its time is over', 'IF', '  Global("NY_st","LOCALS",2)', '  GlobalTimerExpired("NY_life","LOCALS")',
        '  Global("NY_burst","LOCALS",0)', 'THEN',
        '  RESPONSE #100', '    SetGlobal("NY_burst","LOCALS",1)', '    ReallyForceSpellRES("NY#DRGX",Myself)', '    Kill(Myself)', 'END', '']
open(P('baf', 'ny#drags.baf'), 'w', newline='\r\n').write('\r\n'.join(baf) if False else '\n'.join(baf))
print('ok')
