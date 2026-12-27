"""Boganatrazz's animation NYBO (2026-12-27): the mod's dragon turtle (Might and
Magic VIII's, works/dragon_turtle_mm8_source/build_turtle.py, whose cutting,
facings and sequences are used) in the black dragon spirits' colours: olive
shell, black scales, flippers as the others' wings, ivory spines. (The
sheet's idle images 25-29 are a grey variant: the swimming ones, slowly.)
It is made massive: 1.62 times the sheet, 1.88 in height for a
domed shell (1.02 before; frames to 402 px, the game's
own creatures reach 474).
Usage: build.py <out folder>"""
import os, sys
import numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, '..', 'dragon_turtle_mm8_source')
el = lambda k: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))
st = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def family(x, m):
    c = np.clip(x, 0, 255).astype(np.float32) / 255 * m[..., None]; l = c @ np.array([.3, .59, .11], np.float32)
    k = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.3) + 1e-4; b = np.dstack([cv2.GaussianBlur(c[..., i], (0, 0), 1.3) / k for i in range(3)])
    hsv = cv2.cvtColor(np.clip(b, 0, 1).astype(np.float32), cv2.COLOR_RGB2HSV); h, s = hsv[..., 0], hsv[..., 1]
    green = st(h, 62, 84) * st(s, .30, .50) * (h < 190)
    grey = ((s < .42) & m & (green < .3)).astype(np.uint8)
    fin = cv2.GaussianBlur(cv2.dilate(cv2.morphologyEx(grey, cv2.MORPH_OPEN, el(9)), el(5)).astype(np.float32), (0, 0), 1.2) * m * .85
    black = np.array([.026, .029, .023]) + (l ** 1.25)[..., None] * np.array([.46, .50, .40])
    olive = np.array([.82, 1.0, .24]) * (.035 + l * 1.35)[..., None]                       # the shell's plates
    memb = np.array([.80, 1.0, .30]) * (.026 + l * .33)[..., None]                         # the flippers
    o = black * (1 - fin[..., None]) + memb * fin[..., None]; o = o * (1 - green[..., None]) + olive * green[..., None]
    mm = m.astype(np.uint8); thin = m & (cv2.morphologyEx(mm, cv2.MORPH_OPEN, el(5)) == 0); ys, xs = np.nonzero(m)
    core = cv2.morphologyEx(mm, cv2.MORPH_OPEN, el(15)); cy = np.nonzero(core)[0].mean() if core.any() else ys.mean()
    yy = np.arange(m.shape[0])[:, None]; spine = thin & (yy < cy + 2) & (s < .55)
    o[spine] = np.clip(np.array([.98, .95, .80]) * (.30 + l[spine] * 1.5)[..., None], 0, .88)
    return (np.clip(o, 0, 1) * 255).round().astype(np.int32)


out = sys.argv[1]; os.makedirs(out, exist_ok=True); sys.argv = ['build_turtle.py', os.path.join(D, 'Dragon_Turtle_MM8.png'), out]
src = open(os.path.join(D, 'build_turtle.py')).read()
for a, b in (("x=blacken(x)", "x=family(x,m)"), ("r,g,b=black(p[i*3],p[i*3+1],p[i*3+2])", "r,g,b=p[i*3],p[i*3+1],p[i*3+2]"), ("/nydt{", "/nybo{"), ("SCALE=1.02", "SCALE=1.62"),
             ("im=im.resize((S,S),Image.LANCZOS); sh=sh.resize((S,S),Image.NEAREST)", "SV=round(S*1.16); im=im.resize((S,SV),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,85,0)); sh=sh.resize((S,SV),Image.NEAREST)"),
             ("ay=AY*SCALE-bb[1]", "ay=AY*SCALE*1.16-bb[1]"), ("ay=(ys.mean()+8)*SCALE-bb[1]", "ay=(ys.mean()+8)*SCALE*1.16-bb[1]"),
             ("from PIL import Image\n", "from PIL import Image, ImageFilter\n"),
             ("IDLE=rep([25,26,27,28,29,28,27,26],3)", "IDLE=rep([9,10,11,12,13,12,11,10],3)")):
    assert a in src, a; src = src.replace(a, b)
exec(compile(src, 'build_turtle.py', 'exec'))
