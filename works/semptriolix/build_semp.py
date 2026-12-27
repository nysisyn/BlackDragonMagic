"""Semptriolix's animation, NYSXG1 / NYSXG2 (BG2-style monster, packed as
Nysi's: G1 = WK SC SD GH DE TW SL GU, G2 = A1 A2 A3 A4 A5 SP CA, 9 directions).
Actions that look the same share their frames. Usage: build_semp.py <out dir>"""
import os, sys
from parts import *
import cbam

G1 = [('walk', 0), ('idle', 0), ('stand', 0), ('hit', 0), ('die', 0), ('dead', 0), ('die', 0), ('die', 1)]   # 1: backwards
# it only throws its spikes (2026-12-27): every attack is the tail's strike (the claw a1 and the leap a2 stay in ACT)
G2 = [('a3', 0), ('a3', 0), ('a3', 0), ('a3', 0), ('a3', 0), ('a3', 2), ('a3', 0)]                          # 2: the tail rising only


def build(out):
    for tag, acts in [t for t in (('g1', G1), ('g2', G2)) if t[0] in (sys.argv[2:] or ('g1', 'g2'))]:
        frames, cycles, done = [], [], {}
        for act, how in acts:
            for d in range(9):
                if (act, d) not in done:
                    idx = []
                    for k in range(count(act, d)):
                        img, sh = frame(act, d, k); m = img[..., 3] >= 0.5
                        assert not (m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()), (act, d, k)
                        idx.append(len(frames)); frames.append((img, sh, FX, FY))
                    done[act, d] = idx
                i = done[act, d]; cycles.append(i[::-1] if how == 1 else i[:5] if how == 2 else i)
            print(tag, act, len(frames), flush=True)
        print(cbam.write(os.path.join(out, f'nysx{tag}.bam'), frames, cycles), flush=True)


if __name__ == '__main__':
    build(sys.argv[1])
