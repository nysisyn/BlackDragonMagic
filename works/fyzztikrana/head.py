"""The brow of the wyvern on every frame: by correlation from a known one."""
import numpy as np, cv2
from wyv import CELL
START = {0: (165, 118), 1: (121, 112), 2: (106, 84), 3: (127, 63), 4: (165, 55)}


def feat(f):
    rgb, m, _ = f; c = rgb.astype(np.float32) / 255 * m[..., None]; mx = c.max(-1); sat = (mx - c.min(-1)) / np.maximum(mx, 1e-3)
    h = cv2.cvtColor(c, cv2.COLOR_RGB2HSV); yel = ((h[..., 0] > 38) & (h[..., 0] < 75) & (sat > .28) & m) * np.clip(mx * 1.5, 0, 1); white = ((sat < .28) & (mx > .5) & m) * 1.
    return np.dstack([cv2.GaussianBlur(x.astype(np.float32), (0, 0), .8) for x in (yel * 1., white * 1.6)]).astype(np.float32)


def track(frames, start, r=9, z=11, first=None):
    P = np.array(start, int); T0 = first; T = first; out = []
    for f in frames:
        G = feat(f)
        if T is not None:
            x, y = np.clip(P, r + z, CELL - r - z - 1); A = G[y - r - z:y + r + z + 1, x - r - z:x + r + z + 1]
            m = -sum(cv2.matchTemplate(A, t, cv2.TM_SQDIFF) / ((t ** 2).sum() + 1) * w for t, w in ((T, 1.), (T0, .7)))
            q, p = np.mgrid[-z:z + 1, -z:z + 1]; j = np.unravel_index((m - .0015 * (p ** 2 + q ** 2)).argmax(), m.shape); P = np.array([x + j[1] - z, y + j[0] - z])
        x, y = P; T = G[y - r:y + r + 1, x - r:x + r + 1]; T0 = T if T0 is None else T0; out.append((int(x), int(y)))
    return out


def heads(D):
    H = {}
    for a in ('SD', 'SC', 'WK', 'GH', 'A1', 'A2', 'A3'):
        H[a] = []
        for d in range(5):
            x, y = START[d]; t = feat(D['SD'][d][0])[y - 9:y + 10, x - 9:x + 10]
            f = D[a][d]; o = track(f, START[d], first=t); b = track(f[::-1], START[d], first=t)[::-1]; n = len(f)
            H[a].append([o[k] if k < n / 2 else b[k] for k in range(n)])
    return H
