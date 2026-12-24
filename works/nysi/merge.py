"""Nysi's body: the elf thief's (CEMT1: trousers, a fitted jerkin) with the
elf mage's head and shoulders (CEMW1: no hood, black hair): the two share the
game's rig (same frames, same anchors). Below a cut line (a fraction of the
body's height from the top) the thief's pixels, above it the mage's."""
import numpy as np


def merge(fa, ga, fb, gb, trA, trB, cut=0.30):
    """fa (mage) and fb (thief) palette-index frames with their anchors
    (gx, gy); returns one frame on the union canvas, its anchor, and which
    source each pixel came from (0 none, 1 mage, 2 thief)"""
    (gxa, gya), (gxb, gyb) = ga, gb
    x0 = min(-gxa, -gxb); y0 = min(-gya, -gyb)
    x1 = max(fa.shape[1] - gxa, fb.shape[1] - gxb); y1 = max(fa.shape[0] - gya, fb.shape[0] - gyb)
    W, H = x1 - x0, y1 - y0
    A = np.zeros((H, W), np.uint8); B = np.zeros((H, W), np.uint8)
    A[-gya - y0:-gya - y0 + fa.shape[0], -gxa - x0:-gxa - x0 + fa.shape[1]] = fa
    B[-gyb - y0:-gyb - y0 + fb.shape[0], -gxb - x0:-gxb - x0 + fb.shape[1]] = fb
    bodyA = (A != trA) & (A != 1) & (A != 0); bodyB = (B != trB) & (B != 1) & (B != 0)
    ys = np.nonzero(bodyA | bodyB)[0]
    top = ys.min(); feet = -y0; Hh = max(10, feet - top)
    cy = int(top + cut * Hh)
    src = np.zeros((H, W), np.uint8)
    up = np.arange(H)[:, None] < cy
    src[up & bodyA] = 1
    src[~up & bodyB] = 2
    src[up & ~bodyA & bodyB & (np.arange(H)[:, None] >= cy - 2)] = 2       # a seam of two rows from the thief
    shadow = ((A == 1) | (B == 1)) & (src == 0)
    return A, B, src, shadow, (-x0, -y0)
