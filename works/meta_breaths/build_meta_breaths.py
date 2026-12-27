"""The nine Meta-Breaths (2026-12-27, the user's lineup; DECISIONS.md and the
skill "souffle-en-ligne"): every one is the acid line breath, then its effect.

Common rules (line_breath() below writes them):
  - spell levels 1-3: line V1 (10 ft., 4d4, VVC NY#BLKS / NY#BLGS);
    4-6: V2 (20 ft., 8d4, NY#BLKM / NY#BLGM); 7-9: V3 (30 ft., 12d4, NY#BLIK /
    NY#BLIG); the header's range is the line's length
  - the disciple roars (NY#BROAR), holds still 2 seconds (opcode 165), is not
    hit by his own breath (opcode 206 on himself against its sub-spells)
  - the line (projectile NY#BLIL, cast at the point: opcode 148) hits every
    creature on it, allies too: acid, save vs. Breath for half, the Spit's
    splash NY#BSPH; the spell's effect in the same sub-spell, save vs. Breath
    negates it (the engine of the EE rolls one save for all a spell's effects)
  - magic resistance ignored (effects resist field 0, or 3 for the lasting
    ones: dispellable)
  - a zone at the line's end (cloud, pool, explosion) is always created:
    each creature in it saves for itself

Spells (wizard level, casting time; resource names):
  1 Black Dragon Breath  0  NY#BBDB, line NY#BBDBL
  2 Nauseating Breath    2  NY#BNAU, line NY#BNAUL, cloud NY#BNAUZ (10 ft., 3
                            rounds: unconscious 1 round each failed save, as
                            Stinking Cloud: opcode 39 not woken by damage)
  3 Blinding Breath      2  NY#BBLD, lines NY#BBL02 .. 06 (blind 1 round per
                            3 levels)
  4 Stunning Breath      3  NY#BSTU, line NY#BSTUL (stunned 1 round)
  5 Frightful Breath     3  NY#BFRI, lines NY#BFR05 .. 10 (panic 1 round per
                            2 levels, save at -2)
  6 Dispelling Breath    3  NY#BDIS, line NY#BDISL (Dispel Magic's dispel, at
                            the caster's level)
  7 Animate Breath       5  NY#BANI, line NY#BANL, the liquid dragon (tpa/
                            animate.tpa), 1 round/level
  8 Pooling Breath       6  NY#BPOO, line NY#BPOOL, pool NY#BPOOZ (15 ft., 1
                            turn: 2d6 acid a round, save for half; -1 AC a
                            round, failed save, each for 29 s: never more than
                            -5 while in it)
  9 Blooming Breath      7  NY#BBLO, line NY#BBLOL, explosion NY#BBX18 .. 20
                            (20 ft. at the point, 1d4/level, 20d4 at most)

Projectiles reused (tpa/kit.tpa numbers): 1 NY#BLIL the line; 51 NY#BCLZP the
cloud (now 10 ft., 3 pulses, every creature); 22 NY#BPOLP the pool (no gush,
10 pulses of 6 s, every creature); 7 NY#BBAL the explosion (no orb: travels
unseen as fast as the line, then the Ball's burst NY#BBALX).

Icons: works/icons/meta_breaths_2026-12-27 (Remastered Spell Icons format ->
bam/rsi, rsi_icons.py) and its sans_rsi/ (the breath's icon with the spell
level in Roman numerals -> bam/NY#<spell>B / C). Level 1 uses the breath's
own (NY#BLINB / C).
Usage: build_meta_breaths.py"""
import os, shutil, struct, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); MOD = os.path.normpath(os.path.join(HERE, '..', '..'))
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, P('works', 'restructure'))
from iemodel import mk_eff

ROUND = 6
VERSION = {1: (10, 4, 'NY#BLKS', 'NY#BLGS'), 2: (20, 8, 'NY#BLKM', 'NY#BLGM'), 3: (30, 12, 'NY#BLIK', 'NY#BLIG')}
PRO_LINE, PRO_CLOUD, PRO_POOL, PRO_BURST = 3001, 3051, 3022, 3007     # 3000 + tpa/kit.tpa number
EVOCATION, CONJURATION, ABJURATION = 6, 2, 1


def w8(b, o, s): b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


def eff(op, rd=0, **kw):
    """an effect; resist field 0: magic resistance ignored (3: and dispellable)"""
    e = bytearray(mk_eff(op, **kw)); e[0x0d] = rd; return e


def failed(op, **kw):
    """an effect only on a failed save vs. Breath, dispellable, magic resistance ignored"""
    return eff(op, rd=3, sv=2, **kw)


TPL = open(P('spl', 'ny#bcld.spl'), 'rb').read(); TPL_HO = struct.unpack_from('<I', TPL, 0x64)[0]


def spell(res, heads, level, school=EVOCATION, icon='', flags=0x400):
    """heads: (required level, target, range, casting time, projectile, effects)"""
    hdr = bytearray(TPL[:TPL_HO])
    struct.pack_into('<i', hdr, 0x08, -1); struct.pack_into('<i', hdr, 0x50, -1)
    struct.pack_into('<I', hdr, 0x18, flags); hdr[0x25] = school
    struct.pack_into('<I', hdr, 0x34, level); w8(hdr, 0x3a, icon + 'C' if icon else '')
    struct.pack_into('<H', hdr, 0x68, len(heads))
    hs, fx, n = b'', b'', 0
    for lv, tgt, rng, ct, proj, effs in heads:
        h = bytearray(TPL[TPL_HO:TPL_HO + 0x28])
        w8(h, 0x04, icon + 'B' if icon else ''); h[0x0c] = tgt
        struct.pack_into('<HHH', h, 0x0e, rng, lv, ct)
        struct.pack_into('<HH', h, 0x1e, len(effs), n); struct.pack_into('<H', h, 0x26, proj)
        hs += bytes(h); fx += b''.join(bytes(e) for e in effs); n += len(effs)
    struct.pack_into('<IHH', hdr, 0x6a, TPL_HO + len(hs), 0, 0)
    open(P('spl', res.lower() + '.spl'), 'wb').write(bytes(hdr) + hs + fx)


def sub(res, proj, effs, level):
    """an unnamed sub-spell cast at the point (the line, a zone)"""
    spell(res, [(1, 4, 32767, 0, proj, effs)], level)


def line(res, version, level, effects=()):
    """the line: acid, save vs. Breath for half, the Spit's splash; then the spell's effects"""
    rng, dice, _, _ = VERSION[version]
    acid = eff(12, tg=2, p2=0x10000, dn=dice, ds=4, sv=2, sp=0x100)
    sub(res, PRO_LINE, [acid, eff(215, tg=2, tm=1, res='NY#BSPH')] + list(effects), level)


def caster(version, line_res, zones=()):
    """the disciple's effects: held 2 s, roar, the line's VVCs, not hit by his
    own breath, the line (and any zone) cast at the point. zones: (spell, s)"""
    _, _, black, glow = VERSION[version]
    fx = [eff(165, tg=1, du=2), eff(174, tg=1, tm=1, res='NY#BROAR'),
          eff(215, tg=1, du=5, res=black), eff(215, tg=1, du=5, res=glow),
          eff(206, tg=1, p1=-1, du=6, res=line_res)]
    fx += [eff(206, tg=1, p1=-1, du=du, res=z) for z, du in zones]
    fx += [eff(148, tg=1, p2=1, tm=1, res=line_res)]
    fx += [eff(148, tg=1, p2=1, tm=1, res=z) for z, _ in zones]
    return fx


def version_of(level): return 1 if level <= 3 else 2 if level <= 6 else 3


def breath(res, level, ct, icon, tiers, school=EVOCATION, extra=None):
    """tiers: (required level, line spell, zones); extra(level): more caster effects"""
    v = version_of(level); rng = VERSION[v][0]
    heads = [(lv, 4, rng, ct, 1, caster(v, ln, zones) + (extra(lv) if extra else [])) for lv, ln, zones in tiers]
    spell(res, heads, level, school, icon, flags=0)


def blind(rounds):
    d = rounds * ROUND
    return [failed(74, tg=2, du=d), failed(142, tg=2, p2=8, du=d), failed(139, tg=2, p1=14674, tm=1)]


def fear(rounds):
    d = rounds * ROUND
    return [failed(24, tg=2, du=d, sb=-2), failed(142, tg=2, p2=36, du=d, sb=-2),
            failed(215, tg=2, p2=1, du=d, res='CDHORROR', sb=-2), failed(139, tg=2, p1=14007, tm=1, sb=-2)]


def build_spells():
    # 1 Black Dragon Breath
    line('NY#BBDBL', 1, 1)
    breath('NY#BBDB', 1, 0, 'NY#BLIN', [(1, 'NY#BBDBL', ())])
    # 2 Nauseating Breath: the cloud, every creature, 3 pulses
    line('NY#BNAUL', 1, 2)
    sub('NY#BNAUZ', PRO_CLOUD, [failed(39, tg=2, p2=1, du=ROUND, sp=14), failed(142, tg=2, p2=126, du=ROUND)], 2)
    breath('NY#BNAU', 2, 2, 'NY#BNAU', [(1, 'NY#BNAUL', (('NY#BNAUZ', 3 * ROUND + 2),))])
    # 3 Blinding Breath: 1 round per 3 levels (2 at 6th, the level the sorcerer gets it)
    tiers = []
    for r, lv in ((2, 1), (3, 9), (4, 12), (5, 15), (6, 18)):
        line(f'NY#BBL{r:02d}', 1, 3, blind(r)); tiers.append((lv, f'NY#BBL{r:02d}', ()))
    breath('NY#BBLD', 3, 2, 'NY#BBLD', tiers)
    # 4 Stunning Breath: 1 round
    line('NY#BSTUL', 2, 4, [failed(45, tg=2, du=ROUND), failed(142, tg=2, p2=55, du=ROUND),
                            failed(139, tg=2, p1=1280, tm=1)])
    breath('NY#BSTU', 4, 3, 'NY#BSTU', [(1, 'NY#BSTUL', ())])
    # 5 Frightful Breath: 1 round per 2 levels (5 at 10th), save at -2
    tiers = []
    for r in range(5, 11):
        lv = 1 if r == 5 else 2 * r
        line(f'NY#BFR{r:02d}', 2, 5, fear(r)); tiers.append((lv, f'NY#BFR{r:02d}', ()))
    breath('NY#BFRI', 5, 3, 'NY#BFRI', tiers)
    # 6 Dispelling Breath: Dispel Magic's dispel (caster level), its feedback
    line('NY#BDISL', 2, 6, [failed(58, tg=2, p2=0x20001, tm=1), failed(139, tg=2, p1=14056, tm=1),
                            failed(215, tg=2, p2=1, du=1, res='SPDISPMA')])
    breath('NY#BDIS', 6, 3, 'NY#BDIS', [(1, 'NY#BDISL', ())], school=ABJURATION)
    # 7 Animate Breath: the liquid dragon, 1 round/level (its script NY#DRAGS
    # reads GLOBAL NY#DRAGL); headers from 14th, the level the sorcerer gets it
    line('NY#BANL', 3, 7)
    tiers = [(1 if lv == 14 else lv, 'NY#BANL', ()) for lv in range(14, 31)]
    dragon = lambda lv: [eff(265, tg=1, p1=max(lv, 14), tm=1, res='NY#DRAGL'),
                         eff(177, tg=1, p2=2, du=max(lv, 14) * ROUND + ROUND, res='NY#DRGE')]
    breath('NY#BANI', 7, 5, 'NY#BANI', tiers, school=CONJURATION, extra=dragon)
    # 8 Pooling Breath: the pool, every creature, 10 pulses; its spill (VVC
    # NY#BPLV, looping) at the point for the turn
    line('NY#BPOOL', 3, 8)
    sub('NY#BPOOZ', PRO_POOL, [eff(12, tg=2, p2=0x10000, dn=2, ds=6, sv=2, sp=0x100),
                               failed(0, tg=2, p1=-1, du=29)], 8)
    breath('NY#BPOO', 8, 6, 'NY#BPOO', [(1, 'NY#BPOOL', (('NY#BPOOZ', 10 * ROUND + 4),))],
           extra=lambda lv: [eff(215, tg=1, p2=2, du=10 * ROUND, res='NY#BPLV')])
    # 9 Blooming Breath: the explosion at the point, 1d4/level (from 18th, the
    # level the sorcerer gets it), 20d4 at most, every creature
    line('NY#BBLOL', 3, 9)
    tiers = []
    for d in (18, 19, 20):
        sub(f'NY#BBX{d}', PRO_BURST, [eff(12, tg=2, p2=0x10000, dn=d, ds=4, sv=2, sp=0x100),
                                       eff(215, tg=2, tm=1, res='NY#BBALC')], 9)
        tiers.append((1 if d == 18 else d, 'NY#BBLOL', ((f'NY#BBX{d}', ROUND),)))
    breath('NY#BBLO', 9, 7, 'NY#BBLO', tiers)


def build_projectiles():
    p = bytearray(open(P('pro', 'ny#bclzp.pro'), 'rb').read())        # the cloud
    struct.pack_into('<I', p, 0x200, 0)                                 # every creature
    struct.pack_into('<HH', p, 0x204, 128, 128)                         # 10 ft. (Stinking Cloud's: 256)
    struct.pack_into('<H', p, 0x210, 90); p[0x216] = 3                  # 3 pulses of a round
    open(P('pro', 'ny#bclzp.pro'), 'wb').write(p)
    p = bytearray(open(P('pro', 'ny#bpolp.pro'), 'rb').read())        # the pool
    struct.pack_into('<I', p, 0x200, 0)
    w8(p, 0x104, '')                                                    # no gush: the line shows
    w8(p, 0x228, '')                                                    # no spread: the spill VVC
    struct.pack_into('<HH', p, 0x204, 192, 192)                         # 15 ft.
    struct.pack_into('<H', p, 0x210, 90); p[0x216] = 10                 # 10 pulses of a round
    open(P('pro', 'ny#bpolp.pro'), 'wb').write(p)
    p = bytearray(open(P('pro', 'ny#bbal.pro'), 'rb').read())         # the explosion
    struct.pack_into('<I', p, 0x200, 0)
    w8(p, 0x104, ''); w8(p, 0x10, '')                                   # no orb, no travel sound
    struct.pack_into('<H', p, 0x0a, 20)                                 # as fast as the line
    struct.pack_into('<HH', p, 0x204, 256, 256)                         # 20 ft.
    open(P('pro', 'ny#bbal.pro'), 'wb').write(p)


ICONS = os.path.join(MOD, 'works', 'icons')
NEW = os.path.join(ICONS, 'meta_breaths_2026-12-27')
RSI_ART = {'ny#bnau': ('rsi', 'ny#bcld'), 'ny#bbld': ('new', 'BlindingBreath_Acid_V6'),
           'ny#bstu': ('new', 'StunningBreath_Acid'), 'ny#bfri': ('new', 'FrightfulBreath_Acid_V3'),
           'ny#bdis': ('new', 'DispellingBreath_Acid'), 'ny#bani': ('new', 'AnimateBreath_Acid'),
           'ny#bpoo': ('rsi', 'ny#bpol'), 'ny#bblo': ('rsi', 'ny#bbal')}
LEVEL = {'ny#bnau': 2, 'ny#bbld': 3, 'ny#bstu': 4, 'ny#bfri': 5, 'ny#bdis': 6, 'ny#bani': 7, 'ny#bpoo': 8, 'ny#bblo': 9}


def bam(path, im):
    """a spell icon: one cycle of the image twice (as NY#BLINB / C)"""
    im = im.convert('RGBA')
    cols = sorted({p for p in im.get_flattened_data() if p[3] > 0})
    assert len(cols) <= 255, path
    idx = {c: k + 1 for k, c in enumerate(cols)}
    pal = [(0, 255, 0, 0)] + cols + [(0, 0, 0, 0)] * (255 - len(cols))
    px = bytes(idx[p] if p[3] > 0 else 0 for p in im.get_flattened_data())
    fo = 0x18; po = fo + 2 * 12 + 4; lo = po + 1024; do = lo + 4
    out = bytearray(b'BAM V1  ' + struct.pack('<HBBIII', 2, 1, 0, fo, po, lo))
    for k in range(2):
        out += struct.pack('<HHhhI', im.width, im.height, 0, 0, do | 0x80000000)
    out += struct.pack('<HH', 2, 0)
    out += b''.join(struct.pack('<BBBB', b, g, r, a) for r, g, b, a in pal)
    out += struct.pack('<HH', 0, 1) + px
    open(path, 'wb').write(out)


def build_icons():
    for spl, (kind, art) in RSI_ART.items():
        for s in ('A_42', 'A_52', 'B_38', 'B_90', 'C_80'):
            src = os.path.join(ICONS, 'rsi', f'{art}_{s}.png') if kind == 'rsi' else os.path.join(NEW, f'{art}_{s}.png')
            dst = os.path.join(ICONS, 'rsi', f'{spl}_{s}.png')
            if os.path.abspath(src) != os.path.abspath(dst):
                shutil.copyfile(src, dst)
        subprocess.check_call([sys.executable, P('works', 'restructure', 'rsi_icons.py'), spl, MOD])
        n = LEVEL[spl]
        bam(P('bam', f'{spl}b.bam'), Image.open(os.path.join(NEW, 'sans_rsi', f'b_{n}.png')))
        bam(P('bam', f'{spl}c.bam'), Image.open(os.path.join(NEW, 'sans_rsi', f'c_{n}.png')))


def build_dragon_script():
    """NY#DRAGS: the dragon's life for the disciple's levels 14 to 30 (it was
    18 to 30, Animation being level 9 then)"""
    path = P('baf', 'ny#drags.baf'); s = open(path).read()
    block = lambda lv: (f'IF\n  Global("NY_st","LOCALS",0)\n  Global("NY#DRAGL","GLOBAL",{lv})\nTHEN\n'
                        f'  RESPONSE #100\n    SetGlobalTimer("NY_life","LOCALS",{lv * ROUND})\n'
                        f'    SetGlobal("NY#DRAGW","GLOBAL",1)\n    SetGlobalTimer("NY_w","LOCALS",2)\n'
                        f'    SetGlobal("NY_st","LOCALS",1)\nEND\n\n')
    a = s.index('IF\n  Global("NY_st","LOCALS",0)\n  Global("NY#DRAGL"')
    b = s.index('IF\n  Global("NY_st","LOCALS",0)\nTHEN')
    tail = s[b:]
    tail = tail.replace('SetGlobalTimer("NY_life","LOCALS",108)', f'SetGlobalTimer("NY_life","LOCALS",{14 * ROUND})', 1)
    open(path, 'w', newline='\r\n').write(s[:a] + ''.join(block(lv) for lv in range(14, 31)) + tail)


if __name__ == '__main__':
    build_spells(); build_projectiles(); build_icons(); build_dragon_script()
    print('ok')
