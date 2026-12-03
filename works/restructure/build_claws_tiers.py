"""Extend Claws by the disciple's level (2026-12-04). NY#TCLE had one header
per tier (levels 1, 10, 15, 20, 25), chosen by the casting level: as an
innate ability it was cast below his level (+2 claws at level 17). Now
NY#TCLE has one header: for each tier, opcode 326 applies NY#TCL<t> if his
LEVEL >= the tier's level (SPLPROT row 21, placeholder 2021, parameter 1);
each tier removes every claw then gives its own, so the highest wins. Then
the innate swap (172 NY#TCLE, 171 NY#TCLR) as before.
Then (2026-12-04, the tier still +2 at level 17 in game) opcode 309 sets the
local NY#CLAWS: the global script (tpa/global.tpa) applies the tier of his
level (LevelGT), whatever the casting level. Added by hand after this script.
Usage: build_claws_tiers.py [mod]   (run once: it reads NY#TCLE's tiers)
"""
import os, struct, sys
MOD = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
P = lambda *a: os.path.join(MOD, *a)
LEVEL_GE = 2021

b = open(P('spl', 'ny#tcle.spl'), 'rb').read()
ho, hc, eo = struct.unpack_from('<IHI', b, 0x64)
assert hc == 5, 'already built'
base = bytearray(b[:ho]); h0 = bytearray(b[ho:ho + 0x28])
def effs(h):
    n, i = struct.unpack_from('<HH', b, ho + h * 0x28 + 0x1e)
    return [b[eo + (i + k) * 0x30:eo + (i + k) * 0x30 + 0x30] for k in range(n)]
def op(e): return struct.unpack_from('<H', e, 0)[0]
def spl(path, fx):
    s = bytearray(base); hd = bytearray(h0)
    struct.pack_into('<H', hd, 0x10, 1); struct.pack_into('<HH', hd, 0x1e, len(fx), 0)
    struct.pack_into('<IHI', s, 0x64, ho, 1, ho + 0x28); struct.pack_into('<HH', s, 0x6e, 0, 0)
    open(path, 'wb').write(bytes(s) + bytes(hd) + b''.join(fx))
def e326(lv, res):
    e = bytearray(effs(0)[0]); struct.pack_into('<HBBiIBBI', e, 0, 326, 1, 0, lv, LEVEL_GE, 1, 0, 0)
    e[0x14:0x1c] = res.encode().ljust(8, b'\0'); return bytes(e)
fx = []
for h in range(5):
    lv = struct.unpack_from('<H', b, ho + h * 0x28 + 0x10)[0]
    tier = [e for e in effs(h) if op(e) in (112, 111, 143)]
    sb = bytearray(base); struct.pack_into('<ii', sb, 0x08, -1, -1)   # no name: no "casts" message
    base_saved = base[:]; base[:] = sb; spl(P('spl', f'ny#tcl{h + 1}.spl'), tier); base[:] = base_saved
    fx.append(e326(lv, f'NY#TCL{h + 1}'))
fx += [e for e in effs(0) if op(e) in (172, 171)]
spl(P('spl', 'ny#tcle.spl'), fx)
print('ok')
