import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "source"))
import sys
import numpy as np
from PIL import Image
from cone import render_layers
d = int(sys.argv[1]) if len(sys.argv) > 1 else 2
black, glow, cx, cy = render_layers(d)
frames = []
for b, g in zip(black, glow):
    H, W = g.shape[:2]
    bg = np.zeros((H, W, 3), np.float32); bg[:] = (0.24, 0.20, 0.15)
    col = bg * (1 - b[..., 3:]) + b[..., :3]          # black layer, alpha over
    col = np.clip(col + g, 0, 1)                      # glow, added
    im = Image.fromarray((col * 255).astype(np.uint8))
    from PIL import ImageDraw
    dr = ImageDraw.Draw(im)
    dr.ellipse((cx - 14, cy - 6, cx + 14, cy + 6), outline=(60, 200, 60))
    dr.rectangle((cx - 5, cy - 46, cx + 5, cy), fill=(120, 60, 120))
    frames.append(im.resize((W * 3 // 2, H * 3 // 2), Image.LANCZOS))
frames[0].save(sys.argv[2], save_all=True, append_images=frames[1:], duration=83, loop=0)
sheet = Image.new('RGB', (frames[0].width * 2, frames[0].height * 2))
for k, i in enumerate((3, 6, 10, 15)):
    sheet.paste(frames[i], ((k % 2) * frames[0].width, (k // 2) * frames[0].height))
sheet.save(sys.argv[2].replace('.gif', '_sheet.png'))
print('ok', len(frames), frames[0].size)
