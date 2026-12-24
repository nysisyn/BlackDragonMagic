"""Extract resources from the game's BIFs by name (chitin.key of the test install)."""
import struct, os, sys, zlib
GAME = '/home/claude/bg2mock'
k = open(os.path.join(GAME, 'chitin.key'), 'rb').read()
nb, nr, bo, ro = struct.unpack_from('<IIII', k, 8)
BIFS = []
for i in range(nb):
    sz, no, nl, loc = struct.unpack_from('<IIHH', k, bo + i * 12); BIFS.append(os.path.basename(k[no:no + nl].rstrip(b'\0').decode()))
EXT = {0x3e8: 'bam', 0x3f3: 'mos', 0x3ed: 'cre', 0x802: 'ini', 1: 'bmp', 0x3fe: '2da', 0x3fd: 'ids', 0x3f5: 'bcs'}
RES = {}
for i in range(nr):
    n, t, loc = struct.unpack_from('<8sHI', k, ro + i * 14)
    RES[(n.rstrip(b'\0').decode().upper(), t)] = loc
_cache = {}


def bif(name):
    p = None
    for c in (name, name.lower()):
        q = os.path.join(GAME, 'data', c)
        if os.path.exists(q): p = q
    if p is None: return None
    if p not in _cache: _cache[p] = open(p, 'rb').read()
    return _cache[p]


def get(name, t=0x3e8):
    loc = RES.get((name.upper(), t))
    if loc is None: return None
    b = bif(BIFS[loc >> 20])
    if b is None: return None
    nf, nt, off = struct.unpack_from('<III', b, 8)
    idx = loc & 0x3fff
    for j in range(nf):
        l, o, s, tt = struct.unpack_from('<IIIH', b, off + j * 16)
        if (l & 0x3fff) == idx:
            return b[o:o + s]
    return None


def names(prefix, t=0x3e8):
    return sorted(n for (n, tt) in RES if tt == t and n.startswith(prefix.upper()))


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for pre in sys.argv[2:]:
        for n in names(pre):
            d = get(n)
            if d: open(os.path.join(out, n.lower() + '.bam'), 'wb').write(d)
            print(n, len(d) if d else None)
