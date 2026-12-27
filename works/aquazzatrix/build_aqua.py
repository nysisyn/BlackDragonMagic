"""Aquazz'atrix's animation, NYAQG1 / G1E / G2 / G2E (BG1-style monster as the
basilisk; NE E SE mirrored from NW W SW). Usage: build_aqua.py <out dir>"""
import os, sys
import aqua as A, cbam

G1 = [('walk', 0), ('stand', 8), ('stand', 16), ('hit', 24), ('die', 32), ('dead', 40)]
G2 = [('atk', 0), ('atk', 8), ('atk', 16)]
MIRROR = {5: 3, 6: 2, 7: 1}


def seq(f, kind, base, d):
    n = len(A.load(f)[2][base + d]); out = []
    for k in range(n):
        img, sh = A.frame(f, base, d, k, n, 'C', 'die' if kind == 'dead' else kind, 1.0 if kind == 'dead' else None)
        m = img[..., 3] >= 0.5
        assert not (m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()), (f, kind, d, k)
        out.append((img, sh, A.FX, A.FY))
    return out


def build(out):
    for tag, f, acts in (('g1', 'mbasg1', G1), ('g2', 'mbasg2', G2)):
        cw, fw, ce, fe = [], [], [], []
        for kind, base in acts:
            done = {d: seq(f, kind, base, d) for d in range(5)}
            for d in range(8):
                src = done[d] if d < 5 else [(i[:, ::-1].copy(), s[:, ::-1].copy(), A.CW - 1 - x, y) for i, s, x, y in done[MIRROR[d]]]
                fr, cy, other = (fw, cw, ce) if d < 5 else (fe, ce, cw)
                cy.append(list(range(len(fr), len(fr) + len(src)))); fr += src; other.append([])
            print(tag, kind, flush=True)
        cbam.write(os.path.join(out, f'nyaq{tag}.bam'), fw, cw); cbam.write(os.path.join(out, f'nyaq{tag}e.bam'), fe, ce)


if __name__ == '__main__':
    build(sys.argv[1])
