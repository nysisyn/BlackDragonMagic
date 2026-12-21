"""Preview (2026-12-21): a healing 'dream breath' in a cone, in the spirit of
a dreaming dragon's breath: a luminous exhalation, warm gold at the mouth
turning to emerald and teal, a soft mist, twinkling motes that drift up and
linger, and a gentle glow on the allies it touches. Preview only."""
import math, sys
import numpy as np, cv2
from PIL import Image

W, H = 1000, 700
FTX, FTY = 12.8, 9.6                     # px per foot (256 px = 20 ft.), ground depth 3/4
PZ = 11.0                                # px per foot of height
MX, MY = 800, 210                        # caster's feet
Z0 = 3.3                                 # mouth height (ft.)
LEN, HALF = 30.0, math.radians(30)       # 30-ft. cone, 60 degrees
NF = 54
DIR = math.radians(152)                  # towards the bottom left (screen)
rng = np.random.default_rng(3)

def ground():
    r = np.random.default_rng(1); n = np.zeros((H, W), np.float32); amp = 1; tot = 0
    for o in range(4):
        k = r.random((6 * 2 ** o + 3, 6 * 2 ** o + 3)).astype(np.float32)
        n += amp * cv2.resize(k, (W, H), interpolation=cv2.INTER_CUBIC); tot += amp; amp *= 0.5
    n /= tot
    return np.stack([58 + 30 * n, 51 + 26 * n, 37 + 18 * n], -1).astype(np.float32)

def proj(s, l, z):                        # s along, l across (ft.), z height
    dx, dy = math.cos(DIR), math.sin(DIR)
    px, py = -dy, dx
    return MX + (dx * s + px * l) * FTX, MY + (dy * s + py * l) * FTY - z * PZ

def figure(img, x, y, col):
    cv2.ellipse(img, (int(x), int(y)), (16, 7), 0, 0, 360, (90, 200, 90), 1, cv2.LINE_AA)
    cv2.rectangle(img, (int(x) - 7, int(y) - 62), (int(x) + 7, int(y)), col, -1)

ALLIES = [proj(12, -2, 0), proj(22, 5, 0), proj(18, -7, 0)]

# particles: (birth frame, angle, speed, lift, size, kind)
P = []
for i in range(2600):
    t0 = rng.uniform(0, 22)                         # breathed for 1.5 s
    P.append(dict(t0=t0, a=rng.normal(0, HALF * 0.55), v=rng.uniform(0.9, 1.25),
                  lift=rng.uniform(-0.3, 0.6), sz=rng.uniform(0.6, 1.4), kind=0 if rng.random() < 0.8 else 1,
                  ph=rng.uniform(0, 2 * math.pi), life=rng.uniform(14, 24), reach=rng.uniform(0.55, 1.05)))

GOLD = np.array([1.00, 0.86, 0.45]); EMER = np.array([0.30, 1.00, 0.42]); TEAL = np.array([0.30, 0.85, 1.00])
frames = []
base = ground()
for t in range(NF):
    img = base.copy()
    figure(img, MX, MY, (150, 90, 140))
    for (x, y) in ALLIES:
        figure(img, x, y, (140, 120, 90))
    glow = np.zeros((H, W, 3), np.float32)           # additive light
    spark = np.zeros((H, W, 3), np.float32)
    mist = np.zeros((H, W), np.float32)
    for p in P:
        age = t - p['t0']
        if age < 0 or age > p['life']: continue
        tt = age / 15.0                                # seconds
        s = LEN * (1 - math.exp(-2.2 * tt * p['v'])) / (1 - math.exp(-2.2 * 1.2)) * 0.98   # decelerating
        s = min(s, LEN * 1.02) * p['reach']
        l = s * math.tan(p['a'])
        z = Z0 * (1 - min(1.0, s / LEN) ** 1.5) + p['lift'] * tt * 1.5 + 0.3 * math.sin(p['ph'] + age * 0.4)
        x, y = proj(s, l, max(0.0, z))
        xi, yi = int(x), int(y)
        if not (0 <= xi < W and 0 <= yi < H): continue
        f = min(1.0, s / LEN)
        col = GOLD * (1 - f) ** 2 + EMER * 2 * f * (1 - f) + EMER * f * f * 0.85 + TEAL * f * f * 0.25
        fade = min(1.0, age / 2.0) * max(0.0, 1 - (age / p['life']) ** 2)
        if p['kind'] == 0:                             # a streak along its motion
            for k in range(5):
                s2 = max(0.0, s - k * 0.35 * (1 - f)); x2, y2 = proj(s2, s2 * math.tan(p['a']), max(0.0, z))
                xj, yj = int(x2), int(y2)
                if 0 <= xj < W and 0 <= yj < H: glow[yj, xj] += col * fade * p['sz'] * 0.5
            mist[yi, xi] += fade * 0.6
        else:                                          # a twinkling mote
            tw = 0.5 + 0.5 * math.sin(p['ph'] + age * 1.3)
            spark[yi, xi] += (col * 0.5 + 0.5) * fade * tw * 2.2
    # soft mist, broad glow, tight glow, sparkles
    m = cv2.GaussianBlur(cv2.resize(mist, (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 16, (0, 0), 6)
    m = cv2.resize(m, (W, H))
    g1 = cv2.resize(cv2.GaussianBlur(cv2.resize(glow, (W // 4, H // 4), interpolation=cv2.INTER_AREA) * 16, (0, 0), 5), (W, H))
    g2 = cv2.GaussianBlur(glow, (0, 0), 3.0) * 6
    sp = cv2.GaussianBlur(spark, (0, 0), 1.2) * 9 + cv2.GaussianBlur(spark, (0, 0), 4) * 5
    ma = np.clip(m * 0.22, 0, 0.45)[..., None]
    img = img * (1 - ma) + np.array([120, 200, 150]) * ma          # pale green mist (RGB)
    light = g1 * 170 + g2 * 120 + sp * 110
    # the allies touched glow softly
    for k, (x, y) in enumerate(ALLIES):
        s_ = math.hypot((x - MX) / FTX, (y - MY) / FTY)
        arrive = 2 + s_ / LEN * 16
        if t > arrive:
            a = min(1.0, (t - arrive) / 8) * max(0.0, 1 - (t - arrive - 14) / 20)
            cv2.ellipse(light, (int(x), int(y)), (26, 11), 0, 0, 360, (a * 30, a * 120, a * 70), 3, cv2.LINE_AA)   # a ring at the feet
            for b in range(10):                       # motes rising round the healed ally
                hb = ((t - arrive) * 2.2 + b * 7) % 70
                bx = x + 14 * math.sin(b * 2.1 + t * 0.2); by = y - hb
                cv2.circle(light, (int(bx), int(by)), 2, (a * 160 * (1 - hb / 70), a * 255 * (1 - hb / 70), a * 170 * (1 - hb / 70)), -1, cv2.LINE_AA)
    light = cv2.GaussianBlur(light, (0, 0), 1.0)
    img = 255 - (255 - img) * np.exp(-light / 255.0 * 1.4)        # screen-like additive light
    frames.append(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)))

out = sys.argv[1]
frames[0].save(out, save_all=True, append_images=frames[1:], duration=67, loop=0)
sheet = Image.new('RGB', (W, H))
for k, i in enumerate((6, 14, 24, 40)):
    sheet.paste(frames[i].resize((W // 2, H // 2)), ((k % 2) * W // 2, (k // 2) * H // 2))
sheet.save(out.replace('.gif', '_sheet.png'))
print('ok')
