"""Summon Black Manti-Drake, the sorcerer's high-level ability (2026-12-25):
  NY#HMDK   the ability (Call Draconic Ancestor's, NY#HANC, calling the
            manti-drake through NY#HMDKE: opcode 177 -> opcode 67 NY#MDK)
  NY#MDK    the manti-drake (from Nydra'Nath's creature: allegiance, summon
            AI, immunities; its own stats, weapon, script); animation NYMD
  NY#MDKW   its claws and bite (made at install from Nydra'Nath's greatsword)
  NY#MDKV   Spike Volley (innate): a volley of spikes from its tail at an
            enemy, 6d6 piercing, save vs. Breath for half; projectile NY#MDKP
            (BAM NY#MDKSP: four spikes in flight, 9 orientations)
  NY#MDKS   its script: the volley at an enemy out of reach, every 2 rounds,
            4 times per summoning
  icons NY#HMDKB / C (the manti-drake), NY#MDKVB / C (spikes)
Usage: build_hla.py [mod]"""
import math, os, struct, sys, zlib
import numpy as np, cairocffi as cairo
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..')
P = lambda *a: os.path.join(MOD, *a)
sys.path.insert(0, os.path.join(MOD, 'works', 'restructure')); sys.path.insert(0, os.path.join(MOD, 'works', 'trap_v2'))


def rd(p): return bytearray(open(P(*p.split('/')), 'rb').read())
def wr(p, b): open(P(*p.split('/')), 'wb').write(bytes(b))
def res8(s): return s.encode().ljust(8, b'\0')


# --- the projectile's BAM: four spikes in flight, 9 orientations (S .. N) ---
def spikes_frame(d):
    W = H = 64; SS = 4
    a = math.radians(d * 22.5)
    ux, uy = -math.sin(a), math.cos(a) * 0.75; n = math.hypot(ux, uy); ux, uy = ux / n, uy / n
    px, py = -uy, ux
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * SS, H * SS); cx = cairo.Context(surf); cx.scale(SS, SS)
    cx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (off, back) in enumerate(((-6, 4), (-2, 0), (2, 7), (6, 2))):
        bx, by = W / 2 + px * off - ux * back, H / 2 - 6 + py * off - uy * back
        tail = (bx - ux * 18, by - uy * 18); tip = (bx + ux * 8, by + uy * 8)
        cx.move_to(*tail); cx.line_to(bx, by); cx.set_line_width(3.0); cx.set_source_rgba(0.05, 0.05, 0.04, 1); cx.stroke()
        cx.move_to(bx, by); cx.line_to(*tip); cx.set_line_width(2.0); cx.set_source_rgba(0.82, 0.80, 0.72, 1); cx.stroke()
    a8 = np.frombuffer(surf.get_data(), np.uint8).reshape(H * SS, W * SS, 4)
    img = Image.fromarray(a8[..., [2, 1, 0, 3]].copy(), 'RGBA').resize((W, H), Image.LANCZOS)
    return img


def projectile():
    from rgba_bam import write_rgba_bam
    path = P('bam', 'ny#mdksp.bam')
    write_rgba_bam(path, 64, 64, 32, 42, [[spikes_frame(d)] for d in range(9)])
    d = open(path, 'rb').read(); open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(d)) + zlib.compress(d, 9))
    p = rd('pro/ny#bspt.pro')                            # the Spit's: a single-target missile
    struct.pack_into('<H', p, 0xa, 45)                   # fast
    p[0x10:0x18] = res8('ARROW1'); p[0x18:0x20] = res8('')     # the sound of arrows loosed
    p[0x104:0x10c] = res8('NY#MDKSP')
    wr('pro/ny#mdkp.pro', p)


# --- the spells ---
def spl(name_ref_dummy, kind, ctype, icon, headers, flags=0):
    """kind 4 innate; headers: [(location, target, range, minlvl, ctime, projectile, icon, effects)]"""
    hb = bytearray(0x72)
    hb[0:8] = b'SPL V1  '
    struct.pack_into('<I', hb, 0x08, 0xFFFFFFFF); struct.pack_into('<I', hb, 0x0c, 0xFFFFFFFF)
    struct.pack_into('<I', hb, 0x18, flags); struct.pack_into('<H', hb, 0x1c, kind)
    struct.pack_into('<H', hb, 0x22, ctype); struct.pack_into('<I', hb, 0x34, 1)
    hb[0x3a:0x42] = res8(icon)
    struct.pack_into('<I', hb, 0x50, 0xFFFFFFFF); struct.pack_into('<I', hb, 0x54, 0xFFFFFFFF)
    struct.pack_into('<I', hb, 0x64, 0x72); struct.pack_into('<H', hb, 0x68, len(headers))
    effs = bytearray(); hdrs = bytearray(); ne = 0
    for loc, tgt, rng, ml, ct, pro, hicon, fx in headers:
        h = bytearray(0x28); h[0] = 1; h[2] = loc; h[4:12] = res8(hicon); h[0xc] = tgt
        struct.pack_into('<H', h, 0xe, rng); struct.pack_into('<H', h, 0x10, ml); struct.pack_into('<H', h, 0x12, ct)
        struct.pack_into('<HH', h, 0x1e, len(fx), ne); struct.pack_into('<H', h, 0x22, 1)
        struct.pack_into('<H', h, 0x26, pro)
        hdrs += h
        for e in fx: effs += e; ne += 1
    struct.pack_into('<I', hb, 0x6a, 0x72 + len(hdrs)); struct.pack_into('<HH', hb, 0x6e, 0, 0)
    return hb + hdrs + effs


def eff(op, tgt=2, power=0, p1=0, p2=0, timing=1, resist=3, dur=0, res='', dice=(0, 0), save=0, special=0):
    e = bytearray(48)
    struct.pack_into('<HBBiI', e, 0, op, tgt, power, p1, p2)
    e[0xc] = timing; e[0xd] = resist; struct.pack_into('<I', e, 0xe, dur)
    e[0x12] = 100; e[0x14:0x1c] = res8(res)
    struct.pack_into('<II', e, 0x1c, *dice); struct.pack_into('<I', e, 0x24, save); struct.pack_into('<I', e, 0x2c, special)
    return e


def spells():
    # Spike Volley: 6d6 piercing (opcode 12, parameter 2 high word 0x10 =
    # piercing), save vs. Breath for half, through magic resistance
    fx = [eff(12, p2=0x00100000, dice=(6, 6), save=2, special=0x100, resist=3)]
    wr('spl/ny#mdkv.spl', spl(0, 4, 0, 'NY#MDKVB', [(4, 1, 40, 1, 1, 3052, 'NY#MDKVB', fx)], flags=0x400))
    h = rd('spl/ny#hanc.spl')                           # Call Draconic Ancestor's: summon the manti-drake instead
    h = h.replace(b'NY#HANCE', b'NY#HMDKE').replace(b'NY#HANCB', b'NY#HMDKB').replace(b'NY#HANCC', b'NY#HMDKC')
    wr('spl/ny#hmdk.spl', h)
    e = rd('eff/ny#hance.eff'); e = e.replace(b'NY#CNYD\0', b'NY#MDK\0\0'); wr('eff/ny#hmdke.eff', e)


# --- the creature ---
def creature():
    b = rd('cre/ny#cnyd.cre')
    struct.pack_into('<HH', b, 0x24, 120, 120)           # hit points
    struct.pack_into('<hh', b, 0x46, 0, 0)               # AC 0
    b[0x52] = 5; b[0x53] = 2                             # THAC0 5, 2 attacks per round
    b[0x234] = 18                                        # level 18
    b[0x238] = 20                                        # strength 20
    res = {0x59: 0, 0x5a: 0, 0x5b: 0, 0x5c: 100, 0x5d: 30, 0x5e: 0, 0x5f: 0, 0x60: 10, 0x61: 10, 0x62: 10, 0x63: 10}
    for o, v in res.items(): b[o] = v                    # acid immune, magic resistance 30 %, scales
    b[0x248:0x250] = res8('NY#MDKS')                     # its script (override slot)
    so, io, ic = struct.unpack_from('<III', b, 0x2b8)
    b[io:io + 8] = res8('NY#MDKW')                       # its only item: claws and bite (no ring of protection)
    struct.pack_into('<I', b, 0x2c0, 1)
    slots = list(struct.unpack_from('<40H', b, so)); slots[4] = 0xFFFF; slots[9] = 0
    struct.pack_into('<40H', b, so, *slots)
    eo, en = struct.unpack_from('<II', b, 0x2c4)
    for k in range(en):                                  # no regeneration, no see invisible
        x = eo + k * 264; op = struct.unpack_from('<I', b, x + 8)[0]
        if op in (98, 193):
            struct.pack_into('<IIii', b, x + 8, 0, 1, 0, 0)        # (an AC +0: nothing)
    wr('cre/ny#mdk.cre', b)


def script():
    open(P('baf', 'ny#mdks.baf'), 'w').write('''// NY#MDKS: the black manti-drake (Summon Black Manti-Drake, tpa/creatures.tpa).
// Its Spike Volley at an enemy out of its reach, every 2 rounds at most, 4
// times per summoning; else the summon AI (BDSUM00) fights in melee.
IF
  See(NearestEnemyOf(Myself))
  !Range(NearestEnemyOf(Myself),5)
  Range(NearestEnemyOf(Myself),30)
  !GlobalTimerNotExpired("NY_vol","LOCALS")
  !GlobalGT("NY_voln","LOCALS",3)
  !StateCheck(Myself,STATE_DISABLED)
THEN
  RESPONSE #100
    SetGlobalTimer("NY_vol","LOCALS",12)
    IncrementGlobal("NY_voln","LOCALS",1)
    ForceSpellRES("NY#MDKV",NearestEnemyOf(Myself))
END
''')


def icons():
    # the manti-drake's: a frame of its own, in profile
    sys.path.insert(0, HERE)
    import build_manti  # noqa (sets up manti)
    import manti as M
    fr = M.frames('mwlfg1', 8 + 2)[0]
    img, sh = M.draw_frame(*fr, 2, 0.0, dict(o=0.95, flap=0.1, strike=0.25), None)
    a = (img[..., 3] >= 0.5)
    rgba = (np.dstack([np.clip(img[..., :3], 0, 1), a]) * 255).astype(np.uint8)
    im = Image.fromarray(rgba, 'RGBA'); im = im.crop(im.getchannel('A').getbbox())
    k = 80 / max(im.size); im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
    os.makedirs(P('works', 'icons', 'rsi'), exist_ok=True)
    im.save(P('works', 'icons', 'rsi', 'ny#hmdk_C_80.png'))
    # the volley's: three spikes
    W = 80; SS = 4
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W * SS, W * SS); cx = cairo.Context(surf); cx.scale(SS, SS); cx.set_line_cap(cairo.LINE_CAP_ROUND)
    for k, (x0, y0) in enumerate(((14, 60), (26, 70), (8, 44))):
        x1, y1 = x0 + 46, y0 - 46
        cx.move_to(x0, y0); cx.line_to(x1 - 10, y1 + 10); cx.set_line_width(9); cx.set_source_rgba(0.02, 0.02, 0.02, 1); cx.stroke()
        cx.move_to(x0, y0); cx.line_to(x1 - 10, y1 + 10); cx.set_line_width(5); cx.set_source_rgba(0.20, 0.24, 0.10, 1); cx.stroke()
        cx.move_to(x1 - 12, y1 + 12); cx.line_to(x1, y1); cx.set_line_width(7); cx.set_source_rgba(0.82, 0.80, 0.72, 1); cx.stroke()
    a8 = np.frombuffer(surf.get_data(), np.uint8).reshape(W * SS, W * SS, 4)
    Image.fromarray(a8[..., [2, 1, 0, 3]].copy(), 'RGBA').resize((W, W), Image.LANCZOS).save(P('works', 'icons', 'rsi', 'ny#mdkv_C_80.png'))
    import subprocess
    for s in ('ny#hmdk', 'ny#mdkv'):
        subprocess.run([sys.executable, P('works', 'restructure', 'art_icons.py'), s, MOD], check=True)


if __name__ == '__main__':
    projectile(); spells(); creature(); script(); icons(); print('ok')
