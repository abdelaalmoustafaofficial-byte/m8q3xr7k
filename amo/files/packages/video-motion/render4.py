#!/usr/bin/env python3
"""Mr Abdelaal channel sample - black & gold kinetic motion graphics."""
import os, sys, math, json, argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FPS = 30
NSUB = 2
SHUTTER = 0.5

FONTS = {
    'ar_black': '/workspace/amo/fonts/cairo-3.ttf',
    'ar_bold':  '/workspace/amo/fonts/cairo-2.ttf',
    'ar_reg':   '/workspace/amo/fonts/cairo-1.ttf',
    'lat_black': '/workspace/amo/fonts/inter-3.ttf',
    'lat_reg':  '/workspace/amo/fonts/inter-1.ttf',
}

INK    = (11, 10, 9)
GOLD   = (230, 178, 74)
GOLD_L = (250, 222, 160)
GOLD_D = (148, 104, 36)
CREAM  = (246, 240, 228)
MUTED  = (150, 136, 112)

SC = json.load(open('/workspace/amo/ma/scenes_ma.json', encoding='utf-8'))
DUR = SC['DUR']
CUES = []

def clamp(x, a=0.0, b=1.0): return a if x < a else (b if x > b else x)
def seg(t, t0, dur): return 1.0 if dur <= 0 and t >= t0 else clamp((t - t0) / dur)
def eo_cubic(p): p = clamp(p); return 1 - (1 - p) ** 3
def eo_expo(p):
    p = clamp(p)
    return 1.0 if p >= 1 else 1 - 2 ** (-10 * p)
def back_out(p, s=1.9):
    p = clamp(p); return 1 + (s + 1) * (p - 1) ** 3 + s * (p - 1) ** 2
def lerp(a, b, p): return a + (b - a) * p

_TC = {}
_DM = ImageDraw.Draw(Image.new('RGBA', (8, 8)))

def _ink(img):
    bb = img.getbbox()
    return img.crop(bb) if bb else img

def timg(text, fkey, size, color, rtl=True, tracking=0.0):
    key = (text, fkey, size, tuple(color), rtl, round(tracking, 2))
    if key in _TC: return _TC[key]
    font = ImageFont.truetype(FONTS[fkey], int(size))
    dirn = 'rtl' if rtl else 'ltr'
    lang = 'ar' if rtl else 'en'
    w = _DM.textlength(text, font=font, direction=dirn, language=lang)
    pad = int(size)
    img = Image.new('RGBA', (int(math.ceil(w)) + 2 * pad, int(size * 2.0) + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad, pad), text, font=font, fill=color, anchor='la',
                             direction=dirn, language=lang)
    img = _ink(img)
    _TC[key] = img
    return img

def place(layer, img, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.002 or scale <= 0.01: return
    if scale != 1.0:
        img = img.resize((max(1, int(img.width * scale)), max(1, int(img.height * scale))),
                         Image.LANCZOS)
    if alpha < 0.999:
        img = img.copy()
        img.putalpha(img.getchannel('A').point(lambda v: int(v * alpha)))
    layer.alpha_composite(img, (int(round(cx - img.width / 2)), int(round(cy - img.height / 2))))

class Field:
    def __init__(self, W, H, s=3):
        self.s = s
        self.gw, self.gh = max(2, W // s), max(2, H // s)
        xs = (np.arange(self.gw, dtype=np.float32) + 0.5) * s
        ys = (np.arange(self.gh, dtype=np.float32) + 0.5) * s
        self.X = xs[None, :]; self.Y = ys[:, None]
    def ring(self, arr, cx, cy, r, wid, color, inten, rot=0.0, a0=None, a1=None, dash=None):
        if inten <= 0.002: return
        dx = self.X - cx; dy = self.Y - cy
        d = np.sqrt(dx * dx + dy * dy)
        prof = np.exp(-((d - r) / wid) ** 2).astype(np.float32)
        if a0 is not None:
            ang = np.arctan2(dy, dx)
            aa = (ang - a0 - rot) % (2 * np.pi)
            span = (a1 - a0) % (2 * np.pi)
            if span < 1e-6: span = 2 * np.pi
            prof *= (aa <= span).astype(np.float32)
        if dash is not None:
            n, duty = dash
            ang = np.arctan2(dy, dx)
            ph = ((ang - rot) / (2 * np.pi) * n) % 1.0
            prof *= (ph < duty).astype(np.float32)
        for i in range(3):
            arr[..., i] += color[i] * prof * inten
    def glow(self, arr, cx, cy, r, color, inten):
        gx, gy, gr = cx / self.s, cy / self.s, max(1.0, r / self.s)
        x0, x1 = int(max(0, gx - gr)), int(min(self.gw, gx + gr + 1))
        y0, y1 = int(max(0, gy - gr)), int(min(self.gh, gy + gr + 1))
        if x1 <= x0 or y1 <= y0: return
        xs = np.arange(x0, x1, dtype=np.float32)[None, :] - gx
        ys = np.arange(y0, y1, dtype=np.float32)[:, None] - gy
        f = np.exp(-((xs * xs + ys * ys) / (gr * gr)) * 2.4) * inten
        for i in range(3):
            arr[y0:y1, x0:x1, i] += color[i] * f

class BG:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.f = Field(W, H, 3)
        gw, gh = self.f.gw, self.f.gh
        self.gw, self.gh = gw, gh
        yy = np.linspace(0, 1, gh, dtype=np.float32)[:, None] ** 0.75
        top = np.array([16, 14, 11], np.float32); bot = np.array([3, 3, 3], np.float32)
        self.base = np.zeros((gh, gw, 3), np.float32)
        for i in range(3):
            self.base[..., i] = top[i] * (1.0 - yy) + bot[i] * yy
        X = np.linspace(-1, 1, gw, dtype=np.float32)[None, :]
        Y = np.linspace(-1, 1, gh, dtype=np.float32)[:, None]
        self.vig = np.clip(1.06 - 0.40 * (X ** 2 + Y ** 2), 0.32, 1.0).astype(np.float32)
    def frame(self, t, arc=None):
        arr = self.base.copy(); f = self.f; W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.45
        f.glow(arr, cx, cy + H * 0.02, W * 1.15, (70, 46, 16), 0.55)
        f.glow(arr, cx, cy - H * 0.10, W * 0.62, (120, 82, 28), 0.42)
        f.ring(arr, cx, cy, W * 0.455, 1.7, (206, 152, 62), 0.20, dash=(110, 0.09), rot=t * 0.09)
        f.ring(arr, cx, cy, W * 0.405, 1.2, (206, 152, 62), 0.13, dash=(10, 0.055), rot=-t * 0.15)
        f.ring(arr, cx, cy, W * 0.335, 1.0, (220, 170, 70), 0.08, rot=t * 0.05)
        if arc is not None:
            frac, fl = arc
            r0 = 310.0 * H / 1920.0
            f.ring(arr, cx, cy, r0, 3.5, (210, 160, 64), 0.20)
            if frac > 0.002:
                f.ring(arr, cx, cy, r0, 6.5, (255, 205, 110), 0.95,
                       a0=-math.pi / 2, a1=-math.pi / 2 + 2 * math.pi * frac)
            for ft in fl:
                p = seg(t, ft, 0.55)
                if 0 < p < 1:
                    f.ring(arr, cx, cy, r0 + 130 * (H / 1920.0) * eo_cubic(p), 2.6,
                           (255, 215, 130), 0.55 * (1 - p))
        arr *= self.vig[..., None]
        rng = np.random.default_rng(int(t * 1000) % 99991)
        arr += rng.normal(0, 1.9, arr.shape).astype(np.float32)
        img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), 'RGB')
        return img.resize((W, H), Image.BILINEAR)

def logo_tile(src, size):
    s = int(size)
    img = src.resize((s, s), Image.LANCZOS).convert('RGBA')
    mask = Image.new('L', (s, s), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, s - 1, s - 1], fill=255)
    out = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)
    w = max(2, int(s * 0.030))
    ImageDraw.Draw(out).ellipse([w / 2, w / 2, s - 1 - w / 2, s - 1 - w / 2],
                                outline=GOLD + (255,), width=w)
    return out

class R:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.u = H / 1920.0
        self.bg = BG(W, H)
        self.M = W * 0.055
        self.cx, self.cy = W * 0.5, H * 0.45
        _lg = Image.open('/workspace/amo/ref/ma/logo.png').convert('RGB')
        self.tile = logo_tile(_lg, 100 * self.u)
        self.tile_big = logo_tile(_lg, 236 * self.u)

    def chrome(self, layer, t):
        W, H, u, M = self.W, self.H, self.u, self.M
        gh = max(4, int(H * 0.135))
        g = Image.new('RGBA', (1, gh)); px = g.load()
        for i in range(gh):
            px[0, i] = (4, 4, 4, int(220 * (1 - i / (gh - 1)) ** 1.5))
        layer.paste(g.resize((W, gh), Image.BILINEAR), (0, 0))
        d = ImageDraw.Draw(layer)
        d.rectangle([0, 0, W, max(2, int(5 * u))], fill=(255, 255, 255, 24))
        d.rectangle([0, 0, int(W * clamp(t / DUR)), max(2, int(5 * u))], fill=GOLD + (255,))
        ls = 100 * u; lx, ly = M, 46 * u
        place(layer, self.tile, lx + ls / 2, ly + ls / 2, 1.0)
        nm = timg('مستر عبد العال', 'ar_bold', int(41 * u), CREAM)
        place(layer, nm, lx + ls + 20 * u + nm.width / 2, ly + ls * 0.33, 1.0)
        sr = timg('قصة وحكايتين', 'ar_reg', int(26 * u), GOLD)
        place(layer, sr, lx + ls + 20 * u + sr.width / 2, ly + ls * 0.72, 1.0)

    def captions(self, layer, t):
        W, H, u = self.W, self.H, self.u
        for cue in CUES:
            c0, c1, full, hl = cue[0], cue[1], cue[2], cue[3]
            wt = cue[4] if len(cue) > 4 else None
            if not (c0 - 0.01 <= t <= c1 + 0.01): continue
            fs = int(56 * u)
            gap = fs * 0.26
            hot = set(hl.split()) if hl else set()
            words = full.split()
            def wimg(w):
                col = GOLD if w.strip('\u060c.\u2026') in hot else CREAM
                return timg(w, 'ar_bold', fs, col)
            def lw(ws): return sum(wimg(w).width for w in ws) + gap * (len(ws) - 1)
            maxw = W * 0.855
            lines, cur = [], []
            for w in words:
                trial = cur + [w]
                if cur and lw(trial) > maxw: lines.append(cur); cur = [w]
                else: cur = trial
            if cur: lines.append(cur)
            lh = fs * 1.36
            bw = max(lw(l) for l in lines) + 66 * u
            bh = lh * len(lines) + 36 * u
            ab = eo_cubic(seg(t, c0 - 0.02, 0.10)) * (1 - eo_cubic(seg(t, c1 - 0.10, 0.10)))
            if ab <= 0.01: continue
            cy = H * 0.845 + (1 - eo_cubic(seg(t, c0 - 0.02, 0.12))) * 14 * u
            x0 = W / 2 - bw / 2
            d = ImageDraw.Draw(layer)
            d.rounded_rectangle([x0, cy - bh / 2, x0 + bw, cy + bh / 2], radius=int(12 * u),
                                fill=(8, 7, 6, int(234 * ab)))
            d.rounded_rectangle([x0 + bw - 7 * u, cy - bh / 2 + 11 * u, x0 + bw - 2 * u,
                                 cy + bh / 2 - 11 * u], radius=int(3 * u), fill=GOLD + (int(240 * ab),))
            y0 = cy - (len(lines) - 1) * lh / 2
            j = 0
            for li, ln in enumerate(lines):
                tw = lw(ln)
                x = W / 2 + tw / 2
                for w in ln:
                    ws = wt[j][1] if (wt and j < len(wt)) else c0
                    j += 1
                    p = seg(t, ws, 0.11)
                    if p <= 0: continue
                    a = eo_cubic(p) * ab
                    sc = 1.18 - 0.18 * eo_cubic(p)
                    im = wimg(w)
                    place(layer, im, x - im.width / 2, y0 + li * lh, alpha=a, scale=sc)
                    x -= im.width + gap

    def rich(self, layer, parts, fs, cy, alpha=1.0, scale=1.0, dx=0.0, fkey='ar_black'):
        imgs = [timg(tx, fkey, int(fs), c) for tx, c in parts]
        gap = fs * 0.22
        tw = sum(i.width for i in imgs) + gap * (len(imgs) - 1)
        x = self.W / 2 + tw / 2 + dx
        for im in imgs:
            place(layer, im, x - im.width / 2, cy, alpha=alpha, scale=scale)
            x -= im.width + gap

    def bar(self, layer, cx, cy, w, h, color, alpha=1.0):
        d = ImageDraw.Draw(layer)
        d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                            radius=h / 2, fill=color + (int(255 * alpha),))

    def scene_a(self, layer, t):
        a, b = SC['A']
        if not (a - 0.02 <= t <= b + 0.20): return
        W, H, u = self.W, self.H, self.u
        out = 1 - eo_cubic(seg(t, b - 0.14, 0.14))
        p1 = seg(t, 0.02, 0.42)
        place(layer, timg('سؤال مستفز', 'ar_black', int(150 * u), CREAM),
              W / 2, H * 0.335, alpha=eo_cubic(p1) * out, scale=lerp(1.22, 1.0, back_out(p1, 2.0)))
        p2 = seg(t, 1.95, 0.42)
        if p2 > 0:
            place(layer, timg('قدام الكل', 'ar_black', int(150 * u), GOLD),
                  W / 2, H * 0.455, alpha=eo_cubic(p2) * out, scale=lerp(1.20, 1.0, back_out(p2, 2.0)))
            pu = eo_expo(seg(t, 2.35, 0.50))
            if pu > 0:
                self.bar(layer, W / 2, H * 0.455 + 118 * u, W * 0.36 * pu, 6 * u, GOLD, 0.9 * out)
        p3 = seg(t, 4.28, 0.34)
        if p3 > 0:
            place(layer, timg('ما ردّش', 'ar_bold', int(78 * u), MUTED),
                  W / 2, H * 0.620, alpha=eo_cubic(p3) * out)
            ps = eo_expo(seg(t, 4.72, 0.40))
            if ps > 0:
                self.bar(layer, W / 2, H * 0.620, 210 * u * ps, 4 * u, GOLD, 0.85 * out)

    def scene_b(self, layer, t):
        a, b = SC['B']; cd0, cd1 = SC['cd']
        if t < a - 0.02 or t > b + 0.10: return
        W, H, u = self.W, self.H, self.u
        cx, cy = self.cx, self.cy
        ta = SC['t_aini']
        if cd0 - 0.04 <= t <= min(cd1, ta - 0.04):
            step = (cd1 - cd0) / 3.0
            k = int((t - cd0) / step)
            k = max(0, min(2, k))
            ph = ((t - cd0) - k * step) / step
            num = '٣٢١'[k]
            sc = lerp(1.42, 1.0, back_out(min(1.0, ph * 3.2), 2.4))
            place(layer, timg(num, 'ar_black', int(392 * u), GOLD), cx, cy, 1.0, sc)
            place(layer, timg('ثانية', 'ar_bold', int(56 * u), MUTED), cx, cy + 262 * u, 0.85)
        p = seg(t, ta, 0.42)
        if p > 0:
            fo = 1 - eo_cubic(seg(t, b - 0.26, 0.26))
            place(layer, timg('وبص في عينه', 'ar_black', int(98 * u), CREAM), cx, cy,
                  alpha=eo_cubic(p) * fo, scale=lerp(1.16, 1.0, back_out(p, 2.0)))
            pu = eo_expo(seg(t, ta + 0.20, 0.45))
            if pu > 0:
                self.bar(layer, cx, cy + 96 * u, W * 0.34 * pu, 6 * u, GOLD, 0.9 * fo)

    def scene_c(self, layer, t):
        a, b = SC['C']
        if not (a - 0.02 <= t <= b + 0.20): return
        W, H, u = self.W, self.H, self.u
        out = 1 - eo_cubic(seg(t, b - 0.28, 0.28))
        p1 = seg(t, 9.75, 0.40)
        if p1 > 0:
            place(layer, timg('المدير نفسه', 'ar_black', int(100 * u), CREAM),
                  W / 2, H * 0.355, alpha=eo_cubic(p1) * out,
                  scale=lerp(1.14, 1.0, back_out(p1, 2.0)))
        p2 = seg(t, 10.62, 0.30)
        if p2 > 0:
            sh = 0.0
            if 11.85 < t < 12.65:
                sh = math.sin((t - 11.85) * 46) * 9 * u * (1 - (t - 11.85) / 0.8)
            self.rich(layer, [('هو اللي', CREAM), ('اتوتر', GOLD)], int(112 * u),
                      H * 0.478, alpha=eo_cubic(p2) * out,
                      scale=lerp(1.30, 1.0, back_out(p2, 3.6)), dx=sh)
        p3 = seg(t, 13.05, 0.40)
        if p3 > 0:
            place(layer, timg('وبدأ يبرر سؤاله', 'ar_bold', int(76 * u), MUTED),
                  W / 2, H * 0.610, alpha=eo_cubic(p3) * out)

    def scene_d(self, layer, t):
        a, b = SC['D']
        if not (a - 0.02 <= t <= b + 0.20): return
        W, H, u = self.W, self.H, self.u
        out = 1 - eo_cubic(seg(t, b - 0.26, 0.26))
        p1 = seg(t, 15.40, 0.42)
        if p1 > 0:
            self.rich(layer, [('٣', GOLD), ('ثواني', GOLD_L)], int(168 * u), H * 0.330,
                      alpha=eo_cubic(p1) * out, scale=lerp(1.22, 1.0, back_out(p1, 2.2)))
        p2 = seg(t, 16.30, 0.38)
        if p2 > 0:
            place(layer, timg('بيدّوا عقلك', 'ar_black', int(98 * u), CREAM),
                  W / 2, H * 0.468, alpha=eo_cubic(p2) * out,
                  scale=lerp(1.12, 1.0, back_out(p2, 2.0)))
        p3 = seg(t, 17.85, 0.38)
        if p3 > 0:
            place(layer, timg('وقت يرتب الكلام', 'ar_black', int(98 * u), CREAM),
                  W / 2, H * 0.556, alpha=eo_cubic(p3) * out,
                  scale=lerp(1.12, 1.0, back_out(p3, 2.0)))
        bw, gap = W * 0.20, W * 0.035
        x0 = W / 2 - (bw * 1.5 + gap)
        for i in range(3):
            pf = eo_cubic(seg(t, 15.70 + i * 0.80, 0.34))
            if pf <= 0: continue
            cxx = x0 + i * (bw + gap) + bw / 2
            self.bar(layer, cxx, H * 0.662, bw, 8 * u, (70, 58, 40), 0.9 * out)
            self.bar(layer, cxx - bw * (1 - pf) / 2, H * 0.662, bw * pf, 8 * u, GOLD, out)

    def scene_e1(self, layer, t):
        a, b = SC['E1']
        if not (a - 0.02 <= t <= b + 0.20): return
        W, H, u = self.W, self.H, self.u
        out = 1 - eo_cubic(seg(t, b - 0.26, 0.26))
        p1 = seg(t, 19.78, 0.40)
        if p1 > 0:
            place(layer, timg('وبتخلي اللي قدامك', 'ar_black', int(86 * u), CREAM),
                  W / 2, H * 0.405, alpha=eo_cubic(p1) * out,
                  scale=lerp(1.13, 1.0, back_out(p1, 2.0)))
        p2 = seg(t, 21.52, 0.42)
        if p2 > 0:
            place(layer, timg('يراجع نفسه', 'ar_black', int(112 * u), GOLD),
                  W / 2, H * 0.505, alpha=eo_cubic(p2) * out,
                  scale=lerp(1.20, 1.0, back_out(p2, 2.2)))

    def scene_e2(self, layer, t):
        a, b = SC['E2']
        if not (a - 0.02 <= t <= b + 0.20): return
        W, H, u = self.W, self.H, self.u
        out = 1 - eo_cubic(seg(t, b - 0.30, 0.30))
        items = [(23.20, 'اسكت ٣ ثواني', CREAM, 104), (25.06, 'وخد نفس', CREAM, 104),
                 (25.62, 'ورد بهدوء', GOLD, 128)]
        durs = (0.34, 0.34, 0.62)
        for i, (t0, tx, col, fs) in enumerate(items):
            p = seg(t, t0, durs[i])
            if p <= 0: continue
            y = H * (0.315 + i * 0.105) + (1 - eo_expo(p)) * 22 * u
            im = timg(tx, 'ar_black', int(fs * u), col)
            place(layer, im, W / 2, y, alpha=eo_cubic(p) * out,
                  scale=lerp(1.22, 1.0, back_out(p, 2.4)))
            pd = seg(t, t0 + 0.10, 0.30)
            d = ImageDraw.Draw(layer)
            rr = 7 * u
            dxp = W / 2 + im.width / 2 + 34 * u
            d.ellipse([dxp - rr, y - rr, dxp + rr, y + rr], fill=GOLD + (int(235 * eo_cubic(pd) * out),))

    def scene_f(self, layer, t):
        a, b = SC['F']
        if t < a - 0.02: return
        W, H, u = self.W, self.H, self.u
        p0 = seg(t, a + 0.04, 0.50)
        if p0 > 0:
            place(layer, self.tile_big, W / 2, H * 0.278, alpha=eo_cubic(p0),
                  scale=lerp(0.82, 1.0, back_out(p0, 2.0)))
        p1 = seg(t, a + 0.18, 0.46)
        if p1 > 0:
            place(layer, timg('مستر عبد العال', 'ar_black', int(106 * u), CREAM),
                  W / 2, H * 0.428, alpha=eo_cubic(p1),
                  scale=lerp(0.94, 1.0, eo_expo(p1)))
        p2 = seg(t, a + 0.30, 0.44)
        if p2 > 0:
            place(layer, timg('قصة وحكايتين', 'ar_reg', int(50 * u), GOLD),
                  W / 2, H * 0.487, alpha=eo_cubic(p2))
        p3 = eo_expo(seg(t, a + 0.44, 0.50))
        if p3 > 0:
            self.bar(layer, W / 2, H * 0.536, W * 0.32 * p3, 3 * u, GOLD, 0.75)
        p4 = seg(t, a + 0.58, 0.44)
        if p4 > 0:
            ct = timg('احفظ الفيديو', 'ar_bold', int(56 * u), (10, 8, 6))
            pulse = 1 + 0.018 * math.sin((t - a) * 5.0)
            pw = (ct.width + 92 * u) * pulse; ph = (ct.height + 34 * u) * pulse
            by = H * 0.618
            d = ImageDraw.Draw(layer)
            d.rounded_rectangle([W / 2 - pw / 2, by - ph / 2, W / 2 + pw / 2, by + ph / 2],
                                radius=ph / 2, fill=GOLD + (int(252 * eo_cubic(p4)),))
            place(layer, ct, W / 2, by, alpha=eo_cubic(p4), scale=pulse)
        p5 = seg(t, a + 0.72, 0.40)
        if p5 > 0:
            place(layer, timg('اسكت ٣ ثواني… وخد نفس… ورد بهدوء', 'ar_reg', int(36 * u), MUTED),
                  W / 2, H * 0.706, alpha=eo_cubic(p5))

    def cut_flash(self, layer, t):
        for k in ('B', 'C', 'D', 'E1', 'E2', 'F'):
            s = SC[k][0]
            p = seg(t, s, 0.11)
            if 0 < p < 1:
                ImageDraw.Draw(layer).rectangle([0, 0, self.W, self.H],
                                                fill=GOLD + (int(26 * (1 - p)),))

    def mg_layer(self, t):
        mg = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0))
        self.scene_a(mg, t); self.scene_b(mg, t); self.scene_c(mg, t)
        self.scene_d(mg, t); self.scene_e1(mg, t); self.scene_e2(mg, t)
        self.scene_f(mg, t)
        self.cut_flash(mg, t)
        return mg

    TRAIL_T = [(0.02, .44), (1.95, .46), (4.28, .40), (5.99, .50), (6.83, .30), (7.50, .30),
               (7.94, .46), (9.75, .44), (10.62, .40), (13.05, .44), (15.40, .46), (16.30, .42),
               (17.85, .42), (19.78, .44), (21.52, .46), (23.20, .44), (25.06, .40), (25.62, .66),
               (27.24, .40), (27.42, .36), (27.54, .34), (27.72, .34)]

    def in_trail(self, t):
        for a, d in self.TRAIL_T:
            if a <= t <= a + d:
                return True
        return False

    def frame_base(self, t):
        arc = None
        a, b = SC['B']; cd0, cd1 = SC['cd']
        if a - 0.05 <= t <= b:
            frac = 1.0 - clamp((t - cd0) / (cd1 - cd0))
            arc = (frac, [cd0 + i * (cd1 - cd0) / 3.0 for i in range(1, 4)])
        bg = self.bg.frame(t, arc)
        mg = self.mg_layer(t)
        if self.in_trail(t):
            prev = self.mg_layer(t - 0.034)
            prev.putalpha(prev.getchannel('A').point(lambda v: int(v * 0.40)))
            mg = Image.alpha_composite(prev, mg)
        self._last_mg = mg
        out = np.asarray(bg, dtype=np.float32) / 255.0
        m = np.asarray(mg, dtype=np.float32) / 255.0
        out = m[..., :3] * m[..., 3:4] + out * (1 - m[..., 3:4])
        return out * 255.0

    def add_glow(self, acc, mg):
        W, H = self.W, self.H
        arr = np.asarray(mg, dtype=np.float32) / 255.0
        prem = arr[..., :3] * arr[..., 3:4]
        s = 3
        sm = Image.fromarray((np.clip(prem, 0, 1) * 255).astype(np.uint8), 'RGB')
        sm = sm.resize((max(2, W // s), max(2, H // s)), Image.BILINEAR)
        for radius, k in ((4.0, 0.40), (13.0, 0.24)):
            g = sm.filter(ImageFilter.GaussianBlur(radius)).resize((W, H), Image.BILINEAR)
            acc += np.asarray(g, dtype=np.float32) * k
        return acc

    def render_frame(self, i):
        t = i / FPS
        acc = np.zeros((self.H, self.W, 3), dtype=np.float32)
        for k in range(NSUB):
            off = ((k + 0.5) / NSUB - 0.5) * SHUTTER / FPS
            acc += self.frame_base(max(0.0, t + off))
        acc /= NSUB
        acc = self.add_glow(acc, getattr(self, '_last_mg', None) or self.mg_layer(t))
        acc = np.clip(acc, 0, 255) / 255.0
        ch = Image.new('RGBA', (self.W, self.H), (0, 0, 0, 0))
        self.chrome(ch, t)
        self.captions(ch, t)
        a = np.asarray(ch, dtype=np.float32) / 255.0
        out = a[..., :3] * a[..., 3:4] + acc * (1 - a[..., 3:4])
        out = np.clip(out * 255.0, 0, 255).astype(np.uint8)
        for k in ('B', 'C', 'D', 'E1', 'E2', 'F'):
            p = seg(t, SC[k][0], 0.075)
            if 0 < p < 1:
                sh = int(round(4 * (1 - p)))
                if sh > 0:
                    out[..., 0] = np.roll(out[..., 0], sh, axis=1)
                    out[..., 2] = np.roll(out[..., 2], -sh, axis=1)
        return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--stills', default='')
    ap.add_argument('--start', type=float, default=0)
    ap.add_argument('--end', type=float, default=DUR)
    ap.add_argument('--cues', default='/workspace/amo/ma/cues_ma.json')
    a = ap.parse_args()
    global CUES
    if a.cues and os.path.exists(a.cues):
        CUES = json.load(open(a.cues, encoding='utf-8'))
    r = R(1080, 1920)
    if a.stills:
        os.makedirs('/workspace/amo/ma/stills', exist_ok=True)
        for s in a.stills.split(','):
            t = float(s)
            Image.fromarray(r.render_frame(int(round(t * FPS))), 'RGB').save(
                '/workspace/amo/ma/stills/f%04d.png' % int(round(t * FPS)))
            print('f%04d.png' % int(round(t * FPS)))
        return
    i0, i1 = int(round(a.start * FPS)), int(round(a.end * FPS))
    out = sys.stdout.buffer
    for i in range(i0, i1):
        out.write(r.render_frame(i).tobytes())

if __name__ == '__main__':
    main()
