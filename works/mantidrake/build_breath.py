"""The black manti-drake's acid breath (2026-12-25): the monk's Breath Weapon of
level 10 (NY#BLIM: 20-ft. line, 8d4 acid, save vs. Breath at -2 for half) as
the manti-drake's own innate, without the recharge machinery (no removal, no
spell state, no giving back), and on enemies only.

Writes spl/ny#mdkb.spl (from spl/ny#blim.spl) and pro/ny#mdkl.pro (from
pro/ny#blil.pro, with IDS targeting EA >= EVILCUTOFF). Run from the mod root.
"""
import struct

MOD = '.'
SPL_IN, SPL_OUT = 'spl/ny#blim.spl', 'spl/ny#mdkb.spl'
PRO_IN, PRO_OUT = 'pro/ny#blil.pro', 'pro/ny#mdkl.pro'
PRO_INDEX = 53                       # tpa/kit.tpa's projectile list: placeholder 3053
DROP = {172, 328, 171, 330}          # remove itself, recharge state, give back, "recharged"


def res8(s):
    return s.encode('ascii').ljust(8, b'\0')[:8]


def build_spl():
    d = bytearray(open(SPL_IN, 'rb').read())
    ho, hn, fo = struct.unpack_from('<IHI', d, 0x64)
    gi, gn = struct.unpack_from('<HH', d, 0x6e)
    glob = [bytes(d[fo + i * 48: fo + i * 48 + 48]) for i in range(gi, gi + gn)]
    heads = []
    for h in range(hn):
        b = bytearray(d[ho + h * 40: ho + h * 40 + 40])
        n, i = struct.unpack_from('<HH', b, 0x1e)
        effs = []
        for k in range(i, i + n):
            e = bytearray(d[fo + k * 48: fo + k * 48 + 48])
            op = struct.unpack_from('<H', e, 0)[0]
            if op in DROP:
                continue
            if op == 206:                                  # not hit by its own breath
                e[0x14:0x1c] = res8('NY#MDKB')
            effs.append(bytes(e))
        struct.pack_into('<H', b, 0x26, 3000 + PRO_INDEX)
        b[4:12] = res8('NY#BLINB')                          # the Breath Weapon's icon
        heads.append((b, effs))
    d[0x3a:0x42] = res8('NY#BLINC')
    base = bytes(d[:ho])
    out = bytearray(base)
    struct.pack_into('<I', out, 0x64, len(out)); struct.pack_into('<H', out, 0x68, len(heads))
    hdr_bytes = bytearray(); effs_all = list(glob)
    for b, effs in heads:
        struct.pack_into('<HH', b, 0x1e, len(effs), len(effs_all)); effs_all += effs
        hdr_bytes += b
    out += hdr_bytes
    struct.pack_into('<I', out, 0x6a, len(out)); struct.pack_into('<HH', out, 0x6e, 0, len(glob))
    for e in effs_all:
        out += e
    open(SPL_OUT, 'wb').write(out)


def build_pro():
    d = bytearray(open(PRO_IN, 'rb').read())
    struct.pack_into('<HH', d, 0x3c, 200, 2)              # IDS1: EA.IDS, EVILCUTOFF (enemies)
    open(PRO_OUT, 'wb').write(d)


if __name__ == '__main__':
    build_spl(); build_pro(); print('ok')
