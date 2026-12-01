"""Meta-Breath: Pool (NY#BPOL), level 9, 2026-12-01: merged with the former
Swampy Lake (branch draconic-transformations, granted_spells.tpa): the black
dragon's swamp. 15 ft., 1 turn (10 pulses, about one per round).
Visual, Swampy Lake's three zones on the same spot:
  - the lake, projectile NY#BPOLP (22): Stinking Cloud's CLOUD.PRO with
    Grease's surface (explosion effect / colour of GREASE.PRO), no cloud;
  - the roots, NY#BPLRP (23): Entangle's ENTANG2.PRO;
  - the insects, NY#BPLSP (24): CLOUD.PRO with Summon Insects' swarm
    (SPIPLARI, INSEC1's) scattered over it.
Effects, each pulse:
  - NY#BPOL (the lake): the pause, the roar and the two other zones
    (opcode 148 NY#BPLR, NY#BPLS) once: then the disciple is immune to it
    (opcode 206, 1 turn); on the creatures NY#BPLH (opcode 146; magic
    resistance applies);
  - NY#BPLH: every creature but the disciple, allies too (opcode 324,
    SPLPROT row 15 "has the level 4 marker": the kit's only); 4d6 acid,
    save vs. Breath for half; on a failed save (the same roll), one of three
    effects for 2 rounds, at random (the same probability roll): insects
    NY#BPLI (Summon Insects' effects), poison NY#BPLP (1 HP a second, as
    Swampy Lake's), roots NY#BPLE (Entangle's effects). Each removes itself
    first (opcode 321): no pile-up;
  - NY#BPLR (the roots): on the disciple only (opcode 326, SPLPROT row 15
    "has the level 4 marker" - the kit's only): NY#BPLN, 3 HP (opcode 17)
    and +2 AC for 7 s (opcode 0, removing itself first): while he stays in
    his swamp, he heals and is harder to hit.
  - NY#BPLS (the insects): visual only.
Game files read: works/pool/cloud_bg2ee.pro; works/pool/entang2_bg2ee.pro;
GREASE.PRO / INSEC1.PRO values are written below (BG2EE). Effects copied from SPPR105
(Entangle) and SPPR319 (Summon Insects), durations 12 s.
Usage: build_swamp.py [mod]
"""
import os, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, P('works', 'restructure'))
from iemodel import mk_eff

RAD = 192                     # 15 ft.
FREQ, REP = 75, 10            # as Stinking Cloud: 10 pulses
DUR2 = 12                     # 2 rounds


def w8(b, o, s):
    b[o:o + 8] = s.encode().ljust(8, b'\0')[:8]


# --- projectiles ------------------------------------------------------------
cloud = bytearray(open(os.path.join(HERE, 'cloud_bg2ee.pro'), 'rb').read())


def zone(base, path, **kw):
    b = bytearray(base)
    struct.pack_into('<HH', b, 0x204, RAD, RAD)
    struct.pack_into('<H', b, 0x210, FREQ); b[0x216] = REP
    for o, v in kw.items():
        o = int(o[1:], 16)
        if isinstance(v, str): w8(b, o, v)
        elif o in (0x217, 0x218): b[o] = v
        else: struct.pack_into('<I', b, o, v)
    open(path, 'wb').write(b)


# the lake: Grease's surface (GREASE.PRO: explosion effect 4, colour 66), no cloud
zone(cloud, P('pro', 'ny#bpolp.pro'), o217=4, o218=66, o228='', o104='NY#BSPTM')
# the roots: ENTANG2.PRO as it is (works/pool/entang2_bg2ee.pro), 15 ft., 10 pulses
zone(open(os.path.join(HERE, 'entang2_bg2ee.pro'), 'rb').read(), P('pro', 'ny#bplrp.pro'))
# the insects: the swarm of Summon Insects (INSEC1.PRO: SPIPLARI, TRA_39) scattered
zone(cloud, P('pro', 'ny#bplsp.pro'), o104='', o228='SPIPLARI', o238='TRA_39', o217=254)


# --- spells -----------------------------------------------------------------
def read(path):
    s = bytearray(open(path, 'rb').read())
    ho, nh, eo = struct.unpack_from('<IHI', s, 0x64)
    heads = []
    for h in range(nh):
        hb = bytearray(s[ho + h * 0x28: ho + (h + 1) * 0x28]); n, i = struct.unpack_from('<HH', hb, 0x1e)
        heads.append((hb, [bytearray(s[eo + k * 0x30: eo + (k + 1) * 0x30]) for k in range(i, i + n)]))
    return bytearray(s[:0x72]), heads


def write(path, base, heads):
    base = bytearray(base); ho = 0x72; out_h = bytearray(); fx = []
    for hb, el in heads:
        hb = bytearray(hb); struct.pack_into('<HH', hb, 0x1e, len(el), len(fx)); out_h += hb; fx += el
    struct.pack_into('<IHIHH', base, 0x64, ho, len(heads), ho + len(out_h), 0, 0)
    open(path, 'wb').write(bytes(base) + bytes(out_h) + b''.join(bytes(e) for e in fx))


SUB, SUBH = read(P('spl', 'ny#beruk.spl'))          # an innate sub-spell (type 4)
SUBH = SUBH[0][0]


def sub(name, effs, *, target=1, loc=4, pro=1, hostile=True):
    base = bytearray(SUB); hb = bytearray(SUBH)
    struct.pack_into('<I', base, 0x18, 0x400 if hostile else 0)
    hb[0x02] = loc; hb[0x0c] = target; struct.pack_into('<H', hb, 0x0e, 30 if pro > 1 else 1000)
    struct.pack_into('<H', hb, 0x26, pro)
    write(P('spl', name.lower() + '.spl'), base, [(hb, effs)])


def E(op, **kw):
    r = kw.pop('resist', 0); p = kw.pop('prob', None)
    e = mk_eff(op, **kw); e[0x0d] = r
    if p: e[0x12], e[0x13] = p
    return e


def self_remove(name): return E(321, tg=2, tm=1, res=name)


# the three effects, 2 rounds each
sub('NY#BPLP', [self_remove('NY#BPLP'),
                E(25, tg=2, p1=1, p2=0, du=DUR2),                          # poison: 1 HP a second
                E(142, tg=2, p2=6, du=DUR2)])                              # the poisoned icon
ent_fx = [E(126, tg=2, p2=5, du=DUR2), E(0, tg=2, p1=-2, du=DUR2),          # Entangle (SPPR105)
          E(174, tg=2, tm=1, res='CRE_P01'), E(154, tg=2, du=DUR2), E(142, tg=2, p2=0x90, du=DUR2)]
sub('NY#BPLE', [self_remove('NY#BPLE')] + ent_fx)
ins_fx = [E(142, tg=2, p1=50, p2=0x69, du=DUR2), E(272, tg=2, p1=2, p2=3, du=DUR2, res='ipdam1'),   # Summon Insects (SPPR319)
          E(215, tg=2, p2=1, du=DUR2, res='icinhit'), E(60, tg=2, p1=50, p2=0, du=DUR2),
          E(233, tg=2, p1=1, p2=0x78, du=DUR2), E(60, tg=2, p1=50, p2=1, du=DUR2),
          E(54, tg=2, p1=-2, du=DUR2), E(0, tg=2, p1=-2, du=DUR2)]
sub('NY#BPLI', [self_remove('NY#BPLI')] + ins_fx)

# the hostile part, on each creature at each pulse
SV = 2                                                                        # save vs. Breath
sub('NY#BPLH', [E(324, tg=2, p2=2015, res='NY#BPLH'),                         # the disciple only immune (allies hit, 2026-12-01)
                E(12, tg=2, p2=0x10000, dn=4, ds=6, sv=SV, sp=0x100),         # 4d6 acid, save for half
                E(146, tg=2, tm=1, p2=1, sv=SV, res='NY#BPLI', prob=(32, 0)),
                E(146, tg=2, tm=1, p2=1, sv=SV, res='NY#BPLP', prob=(65, 33)),
                E(146, tg=2, tm=1, p2=1, sv=SV, res='NY#BPLE', prob=(99, 66))])
# the disciple in his swamp
sub('NY#BPLN', [self_remove('NY#BPLN'), E(17, tg=2, tm=1, p1=3),
                E(0, tg=2, p1=2, du=7)], hostile=False)
# the zones
sub('NY#BPLR', [E(326, tg=2, tm=1, p2=2015, res='NY#BPLN')], target=4, pro=3023, hostile=False)
sub('NY#BPLS', [], target=4, pro=3024, hostile=False)

# the lake: NY#BPOL, every header
base, heads = read(P('spl', 'ny#bpol.spl'))
new = []
for hb, el in heads:
    keep = [e for e in el if struct.unpack_from('<H', e, 0)[0] in (165, 174)]     # pause, roar
    el = keep + [E(148, tg=1, tm=1, p2=1, res='NY#BPLR'), E(148, tg=1, tm=1, p2=1, res='NY#BPLS'),
                 E(206, tg=1, p1=-1, du=60, res='NY#BPOL'),
                 E(146, tg=2, tm=1, p2=1, res='NY#BPLH', resist=1)]
    new.append((hb, el))
write(P('spl', 'ny#bpol.spl'), base, new)
print('ok')
