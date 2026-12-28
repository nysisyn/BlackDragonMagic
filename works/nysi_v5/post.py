import numpy as np, cv2
def finish(o):
    """premultiplied-free RGBA of render -> the sprite's: sharper, a clean edge, no crumbs"""
    a = (o[..., 3] >= .42).astype(np.uint8); c = o[..., :3].copy(); w = cv2.GaussianBlur(o[..., 3], (0, 0), .8); b = cv2.GaussianBlur(c * o[..., 3:], (0, 0), .8) / np.maximum(w, 1e-3)[..., None]
    c = np.clip(c + .55 * (c - b), 0, 1); c = np.clip(c, 0, 1) ** .88 * 1.05
    n, lab, st, _ = cv2.connectedComponentsWithStats(a, connectivity=8)
    for k in range(1, n):
        if st[k, 4] < 7: a[lab == k] = 0
    er = a - cv2.erode(a, np.ones((3, 3), np.uint8)) * a; l = c.max(-1); m = (er > 0) & (l < .5); c[m] *= .62                      # a fine dark contour, but not on the bone
    return np.dstack([np.clip(c, 0, 1), a.astype(np.float32)])
