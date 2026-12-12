"""Breath Weapon lines of other lengths (2026-12-12, the 3 versions of the
breath): 10 ft. (version 1, BAMs NY#BLKS / NY#BLGS) and 20 ft. (version 2,
NY#BLKM / NY#BLGM); 30 ft. (version 3) is NY#BLIK / NY#BLIG (build_real.py).
Same jet, its speed fitted to the length, the flow lowered with it (RATE) so
the acid breaks into drops as on the long line.
Usage: build_real_len.py <out dir> <length ft> <rate> <black name> <glow name>"""
import os, sys, shutil, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'source'))
import build_v3
import realjet
build_v3.render_layers = realjet.render_layers

if __name__ == '__main__':
    out, ln, rate, nk, ng = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
    realjet.LEN, realjet.RATE = ln, rate
    tmp = tempfile.mkdtemp()
    build_v3.build(tmp, 1)
    shutil.move(os.path.join(tmp, 'ny#blik.bam'), os.path.join(out, nk + '.bam'))
    shutil.move(os.path.join(tmp, 'ny#blig.bam'), os.path.join(out, ng + '.bam'))
    print('ok', ln, nk, ng)
