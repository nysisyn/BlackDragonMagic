"""One direction of the Cone, cropped as build_v3 does, saved to /tmp/cone_dirs/<d>.npz
(the nine at once ran out of memory)."""
import os, sys, pickle
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(HERE, '..', 'line_breath', 'source'))
import build_v3, conejet
from compose import to_straight
d = int(sys.argv[1]); os.makedirs('/tmp/cone_dirs', exist_ok=True)
black, glow, cx, cy = conejet.render_layers(d, out_scale=1)
k = [(build_v3.crop(to_straight(f), 'k'), cx, cy) for f in black]; del black
g = [(build_v3.crop(f, 'g'), cx, cy) for f in glow]
pickle.dump((k, g), open(f'/tmp/cone_dirs/{d}.pkl', 'wb'))
