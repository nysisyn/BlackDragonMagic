"""The gorgolisk's body: Might and Magic VIII's gorgon (works/gorgon_mm8_source),
its cells cut and mirrored to face west."""
import os
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); SHEET = os.path.join(HERE, '..', 'gorgon_mm8_source', 'Gorgon_MM8.jpg')
A = np.array(Image.open(SHEET).convert('RGB')); CWF, CHF, M, CELL, AX, AY = A.shape[1] / 34, A.shape[0] / 5, 40, 315, 158, 234


def cell(r, c):
    y, x = round(r * CHF), round(c * CWF); o = np.zeros((CELL, CELL, 3), np.uint8); o[...] = (0, 255, 255); s = A[y:y + 235, max(0, x - M):x + 235 + M]; ox = M - (x - max(0, x - M)); o[:s.shape[0], ox:ox + s.shape[1]] = s[:, :CELL - ox]
    f = o.astype(int); m = (f[..., 0] ** 2 + (f[..., 1] - 255) ** 2 + (f[..., 2] - 255) ** 2) > 90 ** 2; lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2)); best = bs = 0
    for i in range(1, n + 1):
        ys, xs = np.nonzero(m & (lab == i))
        if len(xs) >= 150 and M <= xs.mean() < M + 235 and ys.max() >= .7 * 235 and len(xs) > bs: bs = len(xs); best = i
    m &= lab == best; m = cv2.erode(m.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0; rgb = o.astype(np.float32) / 255
    if r in (1, 2, 3): m, rgb = m[:, ::-1], rgb[:, ::-1]
    return np.ascontiguousarray(rgb), np.ascontiguousarray(m)
