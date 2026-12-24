"""Nysi: the elf mage's frames (recoloured) with the dragon parts, for one
sequence and direction. compose_seq(file, cycle, d, kind) -> RGBA frames on a
CW x CH canvas, feet at (FX, FY)."""
import math, sys
import numpy as np
sys.path.insert(0, '/home/claude/blackdragonmagic/works/animate_breath')
import bamread, charpal, dragonparts as DP
CW, CH, FX, FY = 200, 190, 100, 150
_cache = {}


def load(name):
    if name not in _cache:
        fr, pal, cyc, tr = bamread.read(f'' + os.path.join(os.path.dirname(os.path.abspath(__file__)), 'src') + '/{name}.bam')
        _cache[name] = (fr, charpal.apply(pal), cyc, tr)
    return _cache[name]


def compose_seq(name, cycle, d, kind='stand'):
    fr, pal, cyc, tr = load(name)
    idx = cyc[cycle]; n = len(idx)
    raw = []
    for k in idx:
        f, gx, gy = fr[k]
        body = (f != tr) & (f != 1)
        raw.append((f, gx, gy, body))
    anc = [DP.anchors(b, gx, gy) for f, gx, gy, b in raw]
    # smooth the anchors over the loop (the silhouette is noisy)
    def sm(key, j):
        v = np.array([a[key][j] for a in anc]); out = v.copy()
        for i in range(n):
            out[i] = (v[(i - 1) % n] + 2 * v[i] + v[(i + 1) % n]) / 4
        return out
    for key in ('head', 'shoulder'):
        xs, ys = sm(key, 0), sm(key, 1)
        for i in range(n): anc[i][key] = (xs[i], ys[i])
    out = []
    for i, (f, gx, gy, body) in enumerate(raw):
        u = i / n
        ox, oy = FX - gx, FY - gy
        a = {k: ((v[0] + ox, v[1] + oy) if isinstance(v, tuple) else v) for k, v in anc[i].items()}
        L = DP.Layers(CW, CH)
        if kind == 'walk':
            DP.add_parts(L, d, a, 0, 0, 2 * math.pi * u * 2, 2 * math.pi * u, walk=math.sin(4 * math.pi * u))
        else:
            DP.add_parts(L, d, a, 0, 0, 2 * math.pi * u, 2 * math.pi * u * 0.5 + 1.0)
        back, front = L.render('back'), L.render('front')
        img = np.zeros((CH, CW, 4), np.float32)
        def over(dst, src):
            sa = src[..., 3:]
            rgb = src[..., :3] * sa + dst[..., :3] * dst[..., 3:] * (1 - sa)
            al = sa + dst[..., 3:] * (1 - sa)
            return np.concatenate([np.where(al > 1e-4, rgb / np.maximum(al, 1e-4), 0), al], -1)
        sh = np.zeros_like(img); h, w = f.shape
        sh_m = (f == 1); bd = np.zeros_like(img)
        rgb = pal[f][..., :3].astype(np.float32) / 255
        bd[oy:oy + h, ox:ox + w, :3] = rgb; bd[oy:oy + h, ox:ox + w, 3] = body
        sh[oy:oy + h, ox:ox + w, 3] = sh_m * 0.45
        img = over(img, sh); img = over(img, back); img = over(img, bd); img = over(img, front)
        out.append(img)
    return out
