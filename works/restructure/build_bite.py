"""Black Dragon Bite (NY#BBIT), level 1, replaces the Orb: Shocking Grasp
(BG2EE SPWI115) with acid.
  - the spell gives the disciple the bite NY#BBI<level> (opcode 111) for
    5 rounds, whatever his level (Shocking Grasp: 1 round per level);
  - the bite: 1d6 piercing (Strength bonus applies) + 1d8 acid + 1 per
    level (+20 at most: NY#BBI01 to NY#BBI20), and -2 AC for 2 rounds, no
    save; both ignore magic resistance;
  - the bite has no charges: only a hit removes it (on the disciple: opcode
    112 removes the item itself, opcode 321 the spell's effects; NY#BBIT is
    remapped to the spell's SPWI name at install, tpa/global.tpa); a miss
    does not. (Opcode 321 alone left the bite in hand: 2026-12-01.)
  - school Alteration (Shocking Grasp's); Shocking Grasp's lightning
    visuals replaced by Melf's Acid Arrow's acid on the target;
  - icons NY#BBITC / NY#BBITB from the RSI art (works/icons/rsi/ny#bbit_*).
Sources in works/bite_bg2ee (from the BG2EE bifs).
Usage: build_bite.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
SRC = lambda n: P('works', 'bite_bg2ee', n)
ROUNDS = 5


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')


def eff(op, target, p1=0, p2=0, timing=1, resist=2, dur=0, res='', dice=(0, 0), save=0, power=1):
    e = bytearray(0x30)
    struct.pack_into('<HBBIIBBI', e, 0, op, target, power, p1 & 0xffffffff, p2, timing, resist, dur)
    e[0x12] = 100
    w8(e, 0x14, res)
    struct.pack_into('<IIII', e, 0x1c, dice[0], dice[1], save, 0)
    return bytes(e)


def items():
    src = bytearray(open(SRC('sgrasp01.itm'), 'rb').read())
    ao, na, eo = struct.unpack_from('<IHI', src, 0x64)
    for lvl in range(1, 21):
        it = bytearray(src[:eo])
        w8(it, 0x3a, 'NY#BBITB')                       # inventory icon
        ab = ao
        w8(it, ab + 0x04, 'NY#BBITB')                  # ability icon
        it[ab + 0x16] = 6; it[ab + 0x18] = 1           # 1d6
        struct.pack_into('<h', it, ab + 0x14, 3 + lvl // 4)   # to hit +3, +1 per 4 levels (2026-12-04: missed too often)
        struct.pack_into('<H', it, ab + 0x1c, 1)       # piercing
        struct.pack_into('<HH', it, ab + 0x22, 0, 0)   # no charges, never depleted
        fx = [eff(12, 2, p1=lvl, p2=0x10000, resist=2, dice=(1, 8)),     # acid
              eff(0, 2, p1=-2, timing=0, resist=2, dur=12),               # -2 AC, 2 rounds
              eff(215, 2, res='NY#BDRP'),                                 # acid running down it (2026-12-11, works/drip_real; before SHACID)
              eff(309, 1, p1=1, res='NY#BITED'),                          # bite spent: the global script gives his weapon back (2026-12-04)
              eff(112, 1, res=f'NY#BBI{lvl:02d}'),                         # the bite is spent: the item removed
              eff(321, 1, res='NY#BBIT')]                                 # and the spell's effects
        struct.pack_into('<HH', it, ab + 0x1e, len(fx), 0)
        struct.pack_into('<HH', it, 0x6e, 0, 0)        # no global effects
        it += b''.join(fx)
        open(P('itm', f'ny#bbi{lvl:02d}.itm'), 'wb').write(it)


def spell():
    s = bytearray(open(SRC('spwi115.spl'), 'rb').read())
    w8(s, 0x3a, 'NY#BBITC')
    ho = struct.unpack_from('<I', s, 0x64)[0]; nh = struct.unpack_from('<H', s, 0x68)[0]
    heads, fx = [], []
    for h in range(nh):
        hd = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28])
        lvl = struct.unpack_from('<H', hd, 0x10)[0]
        w8(hd, 0x04, 'NY#BBITB')
        mine = [eff(111, 1, p1=1, timing=0, resist=3, dur=ROUNDS * 6, res=f'NY#BBI{lvl:02d}'),
                eff(174, 1, res='EFF_M27'),                  # Shocking Grasp's casting sound
                eff(174, 1, res='NY#BROAR')]                 # the disciple's roar
        struct.pack_into('<HH', hd, 0x1e, len(mine), len(fx))
        heads.append(bytes(hd)); fx += mine
    out = s[:ho] + b''.join(heads)
    struct.pack_into('<I', out, 0x6a, len(out))
    out += b''.join(fx)
    open(P('spl', 'ny#bbit.spl'), 'wb').write(out)


if __name__ == '__main__':
    os.makedirs(P('itm'), exist_ok=True)
    items(); spell()
    from build_spit import icons
    icons('bbit')
    print('ok')
