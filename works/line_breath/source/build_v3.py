"""Line breath v3 (2026-12-11, validated): the acid stream of stream.py
replaces the line of explosions, same layout as v2 (build_v2.py): two BAMs,
9 directions (mirrored to 16 by the VVCs), black layer NY#BLIK (alpha) and
glowing layer NY#BLIG (blended); and the same at 200% for Dragon Apotheosis
(NY#BLK2 / NY#BLG2), rendered at that size instead of scaled.
Usage: build_v3.py <out dir> <1|2>"""
import sys
import numpy as np
from bamlib import Bam
from build_v2 import quantize, to_frame, A_MIN, G_MIN
from compose import to_straight
from stream import render_layers


def crop(img, key):
    m = img[..., 3] >= A_MIN if key == 'k' else img.max(axis=2) >= G_MIN
    if not m.any():
        return None
    ys, xs = np.where(m)
    y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    return (np.clip(img[y0:y1, x0:x1], 0, 1) * 255).astype(np.uint8), x0, y0


def build(out, scale):
    names = {'k': 'ny#blik', 'g': 'ny#blig'} if scale == 1 else {'k': 'ny#blk2', 'g': 'ny#blg2'}
    layers = {'k': [], 'g': []}
    for d in range(9):
        black, glow, cx, cy = render_layers(d, out_scale=scale)
        layers['k'].append([(crop(to_straight(f), 'k'), cx, cy) for f in black])
        layers['g'].append([(crop(f, 'g'), cx, cy) for f in glow])
        print('direction', d, flush=True)
    rng = np.random.default_rng(0)
    for key, with_alpha in (('k', True), ('g', False)):
        samples = []
        for cyc in layers[key]:
            for c, _, _ in cyc:
                if c is None:
                    continue
                img = c[0].astype(np.float32) / 255
                if with_alpha:
                    px = img.reshape(-1, 4); px = px[px[:, 3] >= A_MIN]
                    px = np.concatenate([px[:, :3] * px[:, 3:], px[:, 3:]], axis=1)
                else:
                    px = img.reshape(-1, 3); px = px[px.max(axis=1) >= G_MIN]
                if len(px):
                    samples.append(px[rng.choice(len(px), min(len(px), 1500), replace=False)])
        pal, tree = quantize(np.concatenate(samples), with_alpha)
        bam = Bam(); bam.palette = pal
        for cyc in layers[key]:
            idx = []
            for c, cx, cy in cyc:
                idx.append(len(bam.frames))
                if c is None:
                    img = np.zeros((1, 1, 4 if with_alpha else 3), np.float32); ox = oy = 0
                else:
                    img = c[0].astype(np.float32) / 255; ox, oy = c[1], c[2]
                bam.frames.append(to_frame(img, cx - ox, cy - oy, tree, with_alpha))
            bam.cycles.append(idx)
        bam.save(f'{out}/{names[key]}.bam')
        print('saved', names[key], len(bam.frames))


if __name__ == '__main__':
    build(sys.argv[1], int(sys.argv[2]))
