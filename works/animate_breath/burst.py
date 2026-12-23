"""The liquid dragon's death (2026-12-24): it bursts into blobs of acid that
fall around into a pool in the line breath's style (black core, wide glowing
acid-yellow edge, yellow bubbles), which then dims away as the breath's does."""
import math
import numpy as np, cv2

YEL = np.array([0.93, 0.8, 0.16], np.float32)


class Burst:
    def __init__(self, fr, gx, gy, x, y, seed=11):
        rng = self.rng = np.random.default_rng(seed)
        a = fr[..., 3]; ys, xs = np.nonzero(a > 0.5)
        self.x, self.y = x, y
        self.cx = x - gx + np.percentile(xs, 62); self.cy = y - gy + np.percentile(ys, 58)
        pick = rng.choice(len(xs), 38, replace=False)
        self.blobs = []
        for j in pick:                                           # pieces of its body, thrown out from its chest
            px, py = x - gx + xs[j], y - gy + ys[j]
            v = np.array([px - self.cx, py - self.cy]); v = v / (np.linalg.norm(v) + 1e-3)
            sp = rng.uniform(1.8, 4.5)
            self.blobs.append(dict(p=np.array([px, py], float), v=np.array([v[0] * sp, v[1] * sp * 0.6 - rng.uniform(1, 3)]),
                                   r=rng.uniform(2.5, 6.0), ground=y + rng.uniform(-14, 14), landed=False))
        self.drops = [dict(p=np.array([self.cx, self.cy], float) + rng.normal(0, 6, 2),
                           v=np.array([rng.normal(0, 4), rng.uniform(-7, -2)]), ground=y + rng.uniform(-18, 18))
                      for _ in range(28)]
        lob = rng.uniform(0.75, 1.25, 7); ph = rng.uniform(0, 2 * math.pi, 7)
        self.shape = (lob, ph)
        self.fr0 = (fr, gx, gy)

    def pool_mask(self, W, H, grow):
        m = np.zeros((H, W), np.float32)
        lob, ph = self.shape
        pts = []
        for i in range(48):                                      # the main pool: a lobed ellipse
            a = 2 * math.pi * i / 48
            r = 1 + 0.18 * sum(math.sin(k * a + ph[k]) * (lob[k] - 1) * 3 for k in range(1, 7))
            pts.append((self.x + math.cos(a) * 66 * r * grow, self.y + math.sin(a) * 24 * r * grow))
        cv2.fillPoly(m, [np.array(pts, np.int32)], 1.0, cv2.LINE_AA)
        for b in self.blobs:                                     # and the pieces that landed
            if b['landed']:
                cv2.ellipse(m, (int(b['p'][0]), int(b['p'][1])), (int(b['r'] * 2.2), max(1, int(b['r'] * 0.9))), 0, 0, 360, 1.0, -1, cv2.LINE_AA)
        return cv2.GaussianBlur(m, (0, 0), 1.2)

    def draw(self, img, t, nlife=50):
        """t: frames since its death"""
        H, W = img.shape[:2]
        fr, gx, gy = self.fr0
        if t < 3:                                                # the body flashes and goes
            f = fr.copy(); f[..., 3] *= 1 - t / 3; f[..., :3] = f[..., :3] * (1 - t / 3) + YEL * (t / 3) * 0.6
            x0, y0 = int(self.x - gx), int(self.y - gy); h, w = f.shape[:2]
            xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
            s = f[ya - y0:yb - y0, xa - x0:xb - x0]
            img[ya:yb, xa:xb] = img[ya:yb, xa:xb] * (1 - s[..., 3:]) + s[..., :3] * s[..., 3:]
        # the pool, in the line breath's style
        grow = min(1, max(0, (t - 3) / 8)); fade = 1 - min(1, max(0, (t - nlife + 16) / 16))
        if grow > 0:
            m = self.pool_mask(W, H, grow)
            d = cv2.distanceTransform((m > 0.5).astype(np.uint8), cv2.DIST_L2, 3)
            edge = np.exp(-d / 5.0)[..., None] * 0.95
            col = np.array([0.01, 0.012, 0.005], np.float32) * (1 - edge) + YEL * edge
            inner = np.clip(np.sin(d * 0.6 + t * 0.2) * 0.5 + 0.5, 0, 1)[..., None] * (d[..., None] > 4) * 0.04
            col = col + inner * YEL
            a = (m * 0.95 * fade)[..., None]
            dim = 0.35 + 0.65 * fade
            img[:] = img * (1 - a) + col * dim * a
            gl = cv2.GaussianBlur(m, (0, 0), 4) * (1 - m) * 0.25 * fade                    # its glow on the ground
            img += gl[..., None] * YEL
            rng = np.random.default_rng(5)
            for k in range(10):                                  # yellow bubbles, ringed with black
                ang = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0, 0.8)
                bx, by = self.x + math.cos(ang) * 55 * rr * grow, self.y + math.sin(ang) * 16 * rr * grow
                life = (t * 0.06 + rng.uniform()) % 1
                r = 1.2 + 1.6 * math.sin(math.pi * life)
                cv2.circle(img, (int(bx), int(by)), int(r + 1), (0.02, 0.02, 0.01), -1, cv2.LINE_AA)
                cv2.circle(img, (int(bx), int(by)), max(1, int(r)), tuple(float(c) * dim for c in YEL), 1, cv2.LINE_AA)
        for b in self.blobs:                                     # the pieces flying, then landing
            if b['landed']: continue
            b['p'] += b['v']; b['v'][1] += 0.8
            if b['p'][1] >= b['ground'] and b['v'][1] > 0: b['landed'] = True; continue
            p = (int(b['p'][0]), int(b['p'][1]))
            ax = (int(b['r'] * 1.25), max(1, int(b['r'] * 0.9)))           # a black glob, yellow-edged, a shine
            cv2.ellipse(img, p, ax, 0, 0, 360, (0.015, 0.02, 0.008), -1, cv2.LINE_AA)
            cv2.ellipse(img, p, ax, 0, 0, 360, tuple(float(c) for c in YEL), 1, cv2.LINE_AA)
            cv2.circle(img, (p[0] - int(b['r'] * 0.4), p[1] - int(b['r'] * 0.35)), 1, (1, 0.95, 0.6), -1, cv2.LINE_AA)
        for dr in self.drops:
            if dr['p'][1] >= dr['ground'] and dr['v'][1] > 0: continue
            dr['p'] += dr['v']; dr['v'][1] += 0.5
            cv2.circle(img, (int(dr['p'][0]), int(dr['p'][1])), 1, tuple(float(c) for c in YEL), -1, cv2.LINE_AA)
        if t < 6:                                                # the flash at its chest
            fl = np.zeros((H, W), np.float32); cv2.circle(fl, (int(self.cx), int(self.cy)), int(10 + 8 * t), 1.0, -1)
            img += cv2.GaussianBlur(fl, (0, 0), 6)[..., None] * YEL * 0.6 * (1 - t / 6)
        return img
