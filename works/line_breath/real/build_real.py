"""Line breath, realistic jet (2026-12-11, validated): same BAMs and layout as
build_v3.py (NY#BLIK / NY#BLIG, 9 directions; NY#BLK2 / NY#BLG2 at 200%),
rendered from realjet.render_layers instead of stream.render_layers.
Usage: build_real.py <out dir> <1|2> (2: the 200% line, unused since 2026-12-11)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'source'))
import build_v3
import realjet
build_v3.render_layers = realjet.render_layers

if __name__ == '__main__':
    build_v3.build(sys.argv[1], int(sys.argv[2]))
