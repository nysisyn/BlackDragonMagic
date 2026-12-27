"""Pharaon Hekatomb I's animation, NYPHG1 / NYPHG2 (BG2-style monster, packed as
Nysi's), in gold and emerald (ver 'B'). SP / CA: the wings rise and turn emerald.
Usage: build_phar.py <out dir>"""
import os, sys
from phar import *
import cbam

G1 = [('walk', 0), ('idle', 0), ('stand', 0), ('hit', 0), ('die', 0), ('dead', 0), ('die', 0), ('die', 1)]   # 1: backwards
G2 = [('a1', 0), ('a2', 0), ('a3', 0), ('a1', 0), ('a2', 0), ('sp', 0), ('ca', 0)]


def frames_of(act, d):
    if act == 'sp': return [('stand', 2 * k, min(1, k / 4)) for k in range(10)]
    if act == 'ca': return [('stand', 2 * k, min(1, (9 - k) / 4)) for k in range(10)]
    return [(act, k, 0.) for k in range(count(act, d))]


def build(out):
    for tag, acts in (('g1', G1), ('g2', G2)):
        frames, cycles, done = [], [], {}
        for act, how in acts:
            for d in range(9):
                if (act, d) not in done:
                    idx = []
                    for a, k, c in frames_of(act, d):
                        img, sh = frame(a, d, k, ver='B', cast=c); m = img[..., 3] >= 0.5
                        assert not (m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()), (act, d, k)
                        idx.append(len(frames)); frames.append((img, sh, FX, FY))
                    done[act, d] = idx
                cycles.append(done[act, d][::-1] if how else done[act, d])
        print(tag, len(frames), len(cycles), cbam.write(os.path.join(out, f'nyph{tag}.bam'), frames, cycles), flush=True)


if __name__ == '__main__':
    build(sys.argv[1])
