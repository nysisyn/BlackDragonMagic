"""An IWD-style (monster_icewind, E000) creature animation made from one drawn
sheet: 8 rows (directions: S, SE, E, NE, N, NW, W, SW), 6 columns (walk
frames), cyan background. The other sequences are made from these frames:
stance, breathing, a rear and lunge for the attacks and spells, a recoil, a
fall for the death. Every direction is drawn (none mirrored).

  build(sheet, prefix, out_folder, scale, sink)   writes <prefix><seq>[e].bam
"""
import os, struct, zlib, math
import numpy as np
from PIL import Image, ImageDraw

A = None
ROWS, COLS = 8, 6
CH = CW = None
SCALE = 0.75
SINK = 0                 # pixels the creature is drawn lower than its feet point
# sheet rows: 0 S, 1 SE, 2 E, 3 NE, 4 N, 5 NW, 6 W, 7 SW
# IE order: 0 S, 1 SW, 2 W, 3 NW, 4 N (file XX) / 5 NE, 6 E, 7 SE (file XXE)
ROW_OF = [0, 7, 6, 5, 4, 3, 2, 1]
FACING = [(0, 1), (-1, .5), (-1, 0), (-1, -.5), (0, -1), (1, -.5), (1, 0), (1, .5)]


def sheet_cell(r, c):
    y0, y1 = int(r * CH), int((r + 1) * CH); x0, x1 = int(c * CW), int((c + 1) * CW)
    x = A[y0:y1, x0:x1]
    R, G, B = x[..., 0], x[..., 1], x[..., 2]
    spill = np.clip(np.minimum(G, B) - R, 0, 255) / 255
    alpha = spill < 0.5                                        # cyan background out
    alpha[:2, :] = alpha[-2:, :] = False; alpha[:, :2] = alpha[:, -2:] = False
    sp = np.clip(np.minimum(G, B) - R - 15, 0, 255)            # cyan fringe out
    rgb = x.copy(); rgb[..., 1] = G - sp; rgb[..., 2] = B - sp
    rgb[~alpha] = (20, 22, 15)
    return rgb.astype(np.uint8), alpha


CELLS = {}


def feet(alpha):
    ys, xs = np.nonzero(alpha)
    low = ys >= ys.max() - (ys.max() - ys.min()) * 0.25
    return float(np.median(xs[low])), float(ys.max())


ROW_X = {}

cache = {}


def frame(d, col, dx=0.0, dy=0.0, sy=1.0, dark=0.0, light=0.0):
    """direction d (IE order), sheet column, offset along the facing (dx, in
    pixels of the final frame) and down (dy), vertical squash from the feet
    (sy), darkening / lightening"""
    key = (d, col, round(dx, 1), round(dy, 1), round(sy, 3), round(dark, 2), round(light, 2))
    if key in cache:
        return cache[key]
    r = ROW_OF[d]
    rgb, alpha = CELLS[(r, col)]
    rgbf = rgb.astype(float)
    if dark: rgbf = rgbf * (1 - dark)
    if light: rgbf = rgbf + (255 - rgbf) * light
    h, w = alpha.shape
    ax, ay = ROW_X[r], feet(alpha)[1]
    im = Image.fromarray(np.clip(rgbf, 0, 255).astype(np.uint8))
    ma = Image.fromarray((alpha * 255).astype(np.uint8))
    S = SCALE
    W2, H2 = round(w * S), round(h * S * sy)
    im = im.resize((W2, H2), Image.LANCZOS); ma = ma.resize((W2, H2), Image.LANCZOS)
    ax2, ay2 = ax * S, ay * S * sy
    fx, fy = FACING[d]
    ox, oy = fx * dx, fy * dx * 0.5 + dy               # the ground is foreshortened
    m = np.asarray(ma) >= 128
    ys, xs = np.nonzero(m)
    # shadow: flat ellipse under the feet
    wsh = (xs.max() - xs.min()) * 0.40
    cw, chh = W2 + 40, H2 + 30
    canvas = Image.new('RGBA', (cw, chh), (0, 0, 0, 0)); sh = Image.new('L', (cw, chh), 0)
    px, py = 20 + ox, 10 + oy
    rgba = np.dstack([np.asarray(im), np.where(m, 255, 0)]).astype(np.uint8)
    canvas.alpha_composite(Image.fromarray(rgba, 'RGBA'), (int(round(px)), int(round(py))))
    fxa, fya = 20 + ax2, 10 + ay2                      # the feet point (fixed: the shadow stays)
    ImageDraw.Draw(sh).ellipse((fxa - wsh, fya - 9, fxa + wsh, fya + 5), fill=255)
    bb = Image.fromarray(np.maximum(np.asarray(canvas)[..., 3], np.asarray(sh))).getbbox()
    canvas = canvas.crop(bb); sh = sh.crop(bb)
    out = (canvas, sh, int(round(fxa - bb[0])), int(round(fya - bb[1])) - SINK)
    cache[key] = out
    return out


def rep(seq, n): return [c for c in seq for _ in range(n)]


BREATH_N = 24
LUNGE = [0, -1, -2, -3, -3, -2, 1, 4, 6, 6, 4, 2, 1, 0]
REAR = [1, 1.01, 1.02, 1.035, 1.04, 1.03, 1.0, 0.99, 0.985, 0.99, 1, 1, 1, 1]
DEATH_N = 10


def cyc(seq, d):
    if seq == 'SD':        # slow breathing
        return [(d, 0, 0, 0, 1 + 0.015 * math.sin(2 * math.pi * b / BREATH_N)) for b in range(BREATH_N) for _ in range(2)]
    if seq == 'SC':        # ready: weight shifting
        return [(d, c) for c in rep([0, 1, 2, 1], 4)]
    if seq == 'WK':        # the drawn walk, each frame 3 ticks (slow, heavy)
        return [(d, c) for c in rep(range(COLS), 3)]
    if seq in ('A1', 'A2', 'A3', 'A4', 'SP', 'CA'):   # rears, then lunges: the spikes fly
        return [(d, 0, LUNGE[i], 0, REAR[i]) for i in range(len(LUNGE))]
    if seq == 'GH':        # recoil, a flash
        return [(d, 0, x, 0, 1, 0, l) for x, l in ((-2, .35), (-4, .2), (-5, .1), (-4, 0), (-2, 0), (0, 0))]
    death = [(d, 0, 0, 2 * t, 1 - 0.55 * t, 0.45 * t) for t in [i / (DEATH_N - 1) for i in range(DEATH_N)]]
    if seq == 'DE': return death
    if seq == 'GU': return death[::-1]
    last = death[-1]
    if seq == 'SL': return [last]
    if seq == 'TW': return [last, (d, 0, 0, last[3] + 1, last[4], last[5]), last]
    raise ValueError(seq)


SEQS = ['SD', 'SC', 'WK', 'A1', 'A2', 'A3', 'A4', 'SP', 'CA', 'GH', 'DE', 'TW', 'SL', 'GU']


def write_bam(path, cycles):
    uniq = []; idx = {}
    for c in cycles:
        for f in c:
            if f not in idx: idx[f] = len(uniq); uniq.append(f)
    frames = [frame(*f) for f in uniq]
    W = sum(f[0].width for f in frames); H = max(f[0].height for f in frames)
    sheet = Image.new('RGB', (W, H)); x = 0
    for im, _, _, _ in frames:
        sheet.paste(im.convert('RGB'), (x, 0), im); x += im.width
    q = sheet.quantize(colors=254, method=Image.Quantize.MEDIANCUT)
    p = q.getpalette()[:254 * 3]; p += [0] * (254 * 3 - len(p))
    pal = bytearray(struct.pack('<4B', 0, 255, 0, 0) + struct.pack('<4B', 0, 0, 0, 0))
    for i in range(254): pal += struct.pack('<4B', p[i * 3 + 2], p[i * 3 + 1], p[i * 3], 0)
    data = []
    for im, sm, cx, cy in frames:
        qa = np.array(im.convert('RGB').quantize(palette=q, dither=Image.Dither.NONE), np.uint8) + 2
        al = np.array(im)[..., 3] >= 128; sh = np.array(sm) > 0
        px = np.zeros(qa.shape, np.uint8); px[sh] = 1; px[al] = qa[al]
        data.append((im.width, im.height, cx, cy, px.tobytes()))
    nfr = len(frames); ncy = len(cycles); fo = 0x18; po = fo + 12 * nfr + 4 * ncy; lo = po + 1024
    lut = []; cy_ = []
    for c in cycles: cy_.append((len(c), len(lut) if c else 0)); lut += [idx[f] for f in c]
    do = lo + 2 * len(lut)
    out = bytearray(b'BAM V1  ' + struct.pack('<HBBIII', nfr, ncy, 0, fo, po, lo)); blob = bytearray(); o = do
    for w, h, cx, cy, px in data:
        out += struct.pack('<HHhhI', w, h, cx, cy, o | 0x80000000); blob += px; o += len(px)
    out += b''.join(struct.pack('<HH', n, s) for n, s in cy_) + pal + b''.join(struct.pack('<H', i) for i in lut) + blob
    open(path, 'wb').write(b'BAMCV1  ' + struct.pack('<I', len(out)) + zlib.compress(bytes(out), 9))


def build(sheet, prefix, out, scale=0.75, sink=0):
    """sink: draw the creature that many pixels lower than its feet point, so
    that the feet sit inside the selection circle rather than on its centre"""
    global A, CH, CW, SCALE, SINK
    SINK = sink
    A = np.asarray(Image.open(sheet).convert('RGB')).astype(float)
    CH, CW = A.shape[0] / ROWS, A.shape[1] / COLS
    SCALE = scale
    cache.clear(); CELLS.clear(); ROW_X.clear()
    CELLS.update({(r, c): sheet_cell(r, c) for r in range(ROWS) for c in range(COLS)})
    ROW_X.update({r: np.median([feet(CELLS[(r, c)][1])[0] for c in range(COLS)]) for r in range(ROWS)})
    for s in SEQS:
        write_bam(os.path.join(out, f'{prefix}{s.lower()}.bam'), [cyc(s, d) for d in range(5)])
        write_bam(os.path.join(out, f'{prefix}{s.lower()}e.bam'), [[], [], [], [], []] + [cyc(s, d) for d in (5, 6, 7)])
    return len(cache)


