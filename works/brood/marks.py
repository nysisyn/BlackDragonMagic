"""The dracockatrix's shoulders and rump on every picture: from the standing
ones, followed by correlation (or by hand: HAND)."""
import numpy as np, cv2
from cocka import cell, CELL
STAND = {0: ((145, 143), (147, 158)), 1: ((143, 146), (170, 158)), 2: ((134, 146), (180, 148)), 3: ((130, 141), (170, 152)), 4: ((157, 143), (157, 165))}
CHAIN = ([0, 14, 15, 16, 17, 18], [0, 24, 23, 22, 21, 20, 19], [0, 7, 6, 5, 4, 3, 2], [0, 26, 27, 28, 29, 30, 31, 32, 33], [0, 8, 9, 10, 11])
HAND = {}


def grey(r, c):
    o, m = cell(r, c); return (np.clip(o.mean(-1) * 1.4, 0, 1) * m * 215 + 40 * m).astype(np.uint8)


def follow(R=17, S=30):
    G = {}; out = {}; g = lambda r, c: G.setdefault((r, c), grey(r, c)) if (r, c) not in G else G[r, c]
    def step(a, b, p):
        x, y = np.clip(np.array(p, int), R + S, CELL - R - S - 1); t = a[y - R:y + R + 1, x - R:x + R + 1]; m = cv2.matchTemplate(b[y - S - R:y + S + R + 1, x - S - R:x + S + R + 1], t, cv2.TM_CCOEFF_NORMED)
        yy, xx = np.mgrid[-S:S + 1, -S:S + 1]; j = np.unravel_index((m - .00035 * (xx ** 2 + yy ** 2)).argmax(), m.shape); return x + int(j[1]) - S, y + int(j[0]) - S
    for r in range(5):
        out[r, 0] = list(STAND[r])
        for ch in CHAIN:
            for a, b in zip(ch, ch[1:]): out[r, b] = HAND.get((r, b)) or [step(g(r, a), g(r, b), p) for p in out[r, a]]
    return out


if __name__ == '__main__':
    from PIL import Image
    K = follow(); cols = [14, 16, 18, 19, 20, 21, 22, 23, 24, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 26, 27, 28, 29, 30, 31, 32, 33]; H = [[], []]
    for i, cs in enumerate((cols[:14], cols[14:])):
        for r in range(5):
            q = []
            for c in cs:
                o, m = cell(r, c); v = np.full(o.shape, (112, 106, 92), np.uint8); v[m] = (o[m] * 255).astype(np.uint8)
                for p, k in zip(K[r, c], ((255, 0, 255), (255, 255, 0))): cv2.circle(v, tuple(map(int, p)), 5, k, -1)
                q.append(v[55:225, 60:250])
            H[i].append(np.hstack(q))
        Image.fromarray(np.vstack(H[i])).save(f'/home/claude/icons/k{i}.png')
