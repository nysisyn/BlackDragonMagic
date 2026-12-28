"""The dracockatrix: Might and Magic VIII's thunder lizard (the sheet of
works/dracockatrix_mm8_source): its cells, cut and mirrored to face west."""
import os
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
HERE = os.path.dirname(os.path.abspath(__file__)); SHEET = os.path.join(HERE, '..', 'dracockatrix_mm8_source', 'Thunder_Lizard_MM8.jpg')
A = np.array(Image.open(SHEET).convert('RGB')); CWF, CHF, M, CELL, AX, AY = A.shape[1] / 37, A.shape[0] / 5, 40, 296, 148, 215


def cell(r, c):
    """(rgb float, opaque) of row r (0 front .. 4 back), column c; rows 1-3 mirrored"""
    y, x = round(r * CHF), round(c * CWF); o = np.zeros((CELL, CELL, 3), np.uint8); o[...] = (0, 255, 255); s = A[y:y + 216, max(0, x - M):x + 216 + M]; ox = M - (x - max(0, x - M)); o[:s.shape[0], ox:ox + s.shape[1]] = s[:, :CELL - ox]
    f = o.astype(int); m = (f[..., 0] ** 2 + (f[..., 1] - 255) ** 2 + (f[..., 2] - 255) ** 2) > 90 ** 2; lab, n = ndimage.label(ndimage.binary_dilation(m, iterations=2)); best = bs = 0
    for i in range(1, n + 1):
        ys, xs = np.nonzero(m & (lab == i))
        if len(xs) >= 150 and M <= xs.mean() < M + 216 and len(xs) > bs and not (r == 0 and 9 <= c <= 13 and ys.mean() < 150 and c >= 12): bs = len(xs); best = i
    m &= lab == best; m = cv2.erode(m.astype(np.uint8), np.ones((2, 2), np.uint8)) > 0; rgb = o.astype(np.float32) / 255
    if r in (1, 2, 3): m, rgb = m[:, ::-1], rgb[:, ::-1]
    return np.ascontiguousarray(rgb), np.ascontiguousarray(m)
