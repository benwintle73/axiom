# Inside textures of chapter 2: tiling sets, picture atlas (si_decals), glowing atlas (si_signs), plants (si_leaf). Everything is drawn here; hand lettering is a stroke alphabet of our own.
# run: /opt/bl/v/bin/python tools/blender/si_tex.py [sets signs decals leaf]   then tools/blender/si_mobile.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import in_tex as X
from in_tex import *
def save(name, alb, h, rough, k=1., sz=None, nz=None, q=74, nq=74, bare=0):
    o = np.ones((S, S)); rs = lambda im, z: im.resize((z, z), Image.LANCZOS) if z else im; rs(im8(alb), sz).save(f'{OUT}/si_{name}_a.webp', quality=q, method=6)
    if rough is not None: rs(im8(np.stack([bare * o, rough * o, 0 * o], -1)), nz or 512).save(f'{OUT}/si_{name}_o.webp', quality=60, method=6)
    if h is not None: gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); rs(im8(n * .5 + .5), nz).save(f'{OUT}/si_{name}_n.webp', quality=nq, method=6)
    print(name, np.round(np.asarray(alb).reshape(-1, alb.shape[-1]).mean(0), 3), [os.path.getsize(f'{OUT}/si_{name}_{c}.webp') // 1024 for c in 'ano' if os.path.exists(f'{OUT}/si_{name}_{c}.webp')])
class Atlas(X.Atlas):  # same rects as in_tex's, packed tighter: every card goes to the lowest place along the skyline
    K_ = dict(names=.86, moss=.7, damp=.6, streak=.8, crack=.8, draw2=.85, hallname=.8)
    def add(s, n, im): k = s.K_.get(n, 1) * (.88 if im.mode == "RGBA" and im.width > 60 else 1); s.q.append((n, im if k == 1 else im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)))
    def pack(s, pad=8):
        sky = np.zeros(s.w + 1, int)
        for n, im in sorted(s.q, key=lambda t: (-t[1].height, -t[1].width)):
            w, h = im.size; W = w + pad; best = min(((int(sky[x:x + W].max()), x) for x in range(0, s.w - W + 1, 4)), default=None); y, x = best; assert y + h <= s.h, f'atlas full at {n}'; sky[x:x + W] = y + h + pad
            if im.mode == 'RGB': s.im.paste(im.resize((w + 6, h + 6)), (x, y)); s.im.paste(im, (x + 3, y + 3))
            else: s.im.paste(im, (x, y))
            o = 3 if im.mode == 'RGB' else 0; s.r[n] = [round((x + o + .5) / s.w, 5), round(1 - (y + o + h - .5) / s.h, 5), round((x + o + w - .5) / s.w, 5), round(1 - (y + o + .5) / s.h, 5)]
        print('used', sky.max(), 'of', s.h); return s.im
def sets():
    yy, xx = np.mgrid[:S, :S]; big, mid, fine = u(spec(1.8, 1)), u(spec(1.1, 5)), u(spec(.25, 70))
    # roof: 3 m of bitumen felt, three lapped sheets, pea gravel rolled in, damp and moss along the laps
    lap = yy % 341; seam = ss(5, 1, np.minimum(lap, 341 - lap)); near = ss(60, 0, np.minimum(lap, 341 - lap)); f1, f2, ix = cells(16000); r = rng.random(16000); st = ss(.4, 2.2, f2 - f1); v = .30 + (r[ix] - .5) * .16 * st + (big - .5) * .10 + (fine - .5) * .05; a = np.stack([v * .97, v, v * 1.01], -1)
    moss = ss(.62, .9, big * .5 + mid * .35 + near * .32); a = mix(a, np.stack([v * .75 + .02, v * .92 + .03, v * .45], -1), moss * .8); a = mix(a, a * .55, seam * .8); a = mix(a, a * 1.35 + .03, ss(.72, .95, u(spec(1.5, 3))) * .35)
    save('roof', a, st * .8 - seam * 5 + moss * mid * 2.4, .92 - moss * .05, k=.75, nz=512)
    # conc: 3 m of shuttered concrete, board marks across, tie holes, water runs
    bd = xx % 128; j = ss(3, .8, np.minimum(bd, 128 - bd)); tone = rng.normal(0, .025, 8)[xx // 128]; run = u(spec(1.6, 2, ax=1, ay=12)); grain = u(spec(1., 6, ax=1, ay=20)); v = .56 + tone + (big - .5) * .12 + (grain - .5) * .06 + (fine - .5) * .04; a = np.stack([v, v * .99, v * .955], -1); a = mix(a, a * C(.60, .62, .58), ss(.62, .95, run) * .7); a = mix(a, a * C(1.18, 1.17, 1.14), ss(.75, 1, 1 - run) * .4)
    pts = [(x, y) for x in (64, 320, 576, 832) for y in (170, 512, 854)]; h = np.zeros((S, S)); 
    for x, y in pts: d = np.hypot(xx - x, yy - y); h -= ss(11, 7, d) * 4; a = mix(a, a * .45, ss(12, 8, d) * .8)
    bub = ss(1.6, .5, f1) * (r[ix] > .955); save('conc', mix(a, a * .6, np.maximum(j * .5, bub * .8)), h - j * 1.6 + grain * 1.1 - bub * 2 + fine * .35, .82 - ss(.62, .95, run) * .22, k=.9, nz=512)
    # board: 2 m of oak floor, 12 boards along u, worn, joints open a little
    n = 12; w = S / n; row = np.minimum((yy / w).astype(int), n - 1); fy = yy - row * w; cut = rng.integers(0, S, (n, 2)); jo = np.minimum(np.minimum(fy, w - fy), np.minimum(np.abs(xx - cut[row, 0]), np.abs(xx - cut[row, 1]))); half = ((xx > cut[row].min(-1)) & (xx <= cut[row].max(-1))).astype(int); tn = rng.normal(0, 1, (n, 2))[row, half]; hue = rng.normal(0, 1, (n, 2))[row, half]
    g = u(np.take_along_axis(spec(1.1, 3, ax=20, ay=1), (xx + 217 * row) % S, 1)); ring = .5 + .5 * np.sin(g * 26 + xx * .004); v = .60 + tn * .045 + (ring - .5) * .09 + (g - .5) * .12; a = np.stack([v, v * (.80 + hue * .008), v * (.58 + hue * .015)], -1); wear = ss(.45, .9, big); a = mix(a, a * .62 + C(.16, .15, .13) * .5, wear * .45); op = ss(2.6, .9, jo); a = mix(a, C(.10, .07, .05), op * .85); sc = scratch(150, 160); a = mix(a, a * 1.18, sc * .4)
    save('board', a, -op * 3 + g * 1.2 - sc * .4, .46 + wear * .28 + (g - .5) * .1 + op * .3, k=.8, nz=512, sz=1024)
    # wall: roller-painted plaster, near white, takes any tint. paper: the same wall with a printed leaf pattern, darker where printed
    pl = u(spec(.7, 24)); v = .90 + (big - .5) * .07 + (pl - .5) * .02; a = np.stack([v, v, v], -1); save('wall', a, pl * 1.5 + big * 2, None, k=.7, sz=256, nz=512)
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im)
    def leaf(x, y, a_, l, w_, f): t = np.linspace(0, 1, 14); s = np.sin(t * np.pi) ** .8 * w_; c, q = np.cos(a_), np.sin(a_); P = [(x + c * l * i - q * k, y + q * l * i + c * k) for i, k in zip(t, s)] + [(x + c * l * i + q * k, y + q * l * i - c * k) for i, k in zip(t[::-1], s[::-1])]; [d.polygon([(px + ox, py + oy) for px, py in P], fill=f) for ox in (-S, 0, S) for oy in (-S, 0, S)]
    for cx, cy in ((128, 0), (384, 256), (640, 0), (896, 256), (128, 512), (384, 768), (640, 512), (896, 768)):
        for i in range(9): y = cy + i * 52; x = cx + 34 * np.sin(i * .9); [leaf(x, y, -np.pi / 2 + s * .95, 66, 15, 210 if (i + (s > 0)) % 3 else 140) for s in (-1, 1)]; [d.line([x + ox, y + oy, cx + 34 * np.sin((i + 1) * .9) + ox, y + 52 + oy], fill=230, width=5) for ox in (-S, 0, S) for oy in (-S, 0, S)]
    p = np.asarray(im.filter(ImageFilter.GaussianBlur(1.4))) / 255.; save('paper', np.stack([v - p * .20, v - p * .13, v - p * .19], -1), None, None, sz=512)
# ---------------------------------------------------------------- hand lettering: strokes on a 4 x 6 grid, y down
G_ = {'A': '06 20 46|14 34', 'B': '00 06 36 45 44 33 03|33 42 41 30 00', 'C': '41 30 10 01 05 16 36 45', 'D': '00 06 26 45 41 20 00', 'E': '40 00 06 46|03 33', 'F': '40 00 06|03 33', 'G': '41 30 10 01 05 16 36 45 43 23', 'H': '00 06|40 46|03 43', 'I': '20 26', 'J': '30 35 26 16 05', 'K': '00 06|40 03 46', 'L': '00 06 46', 'M': '06 00 23 40 46', 'N': '06 00 46 40', 'O': '20 01 05 26 45 41 20', 'P': '06 00 30 41 42 33 03', 'Q': '20 01 05 26 45 41 20|34 46', 'R': '06 00 30 41 42 33 03|23 46', 'S': '41 30 10 01 02 13 33 44 45 36 16 05', 'T': '00 40|20 26', 'U': '00 05 16 36 45 40', 'V': '00 26 40', 'W': '00 16 22 36 40', 'X': '00 46|40 06', 'Y': '00 23 40|23 26', 'Z': '00 40 06 46',
 '0': '20 01 05 26 45 41 20', '1': '11 20 26', '2': '01 10 30 41 42 06 46', '3': '01 10 30 41 42 23 44 45 36 16 05', '4': '36 30 04 44', '5': '40 00 02 32 44 45 36 06', '6': '30 01 05 16 36 45 44 33 03', '7': '00 40 16', '8': '20 11 12 23 44 45 36 16 05 04 23 32 31 20', '9': '43 13 02 01 10 30 41 43 36', '.': '25 26', ',': '25 17', '!': '20 24|25 26', '?': '01 10 30 41 23 24|25 26', "'": '20 21', '-': '13 33', ':': '22 23|25 26', '/': '40 06', '+': '21 25|03 43', '%': '00 01|40 06|45 46', '(': '30 12 14 36', ')': '10 32 34 16', '=': '02 42|04 44'}
def hand(d, xy, s, h, fill, w=2, j=.05, slant=.08, a='l', sp=.78):  # returns the width
    k = h / 6; W = len(s) * h * sp; x0 = xy[0] - (W / 2 if a == 'm' else W if a == 'r' else 0); r = rng
    for i, c in enumerate(s.upper()):
        if c not in G_: continue
        ox, oy, z = x0 + i * h * sp + r.normal(0, h * .02), xy[1] + r.normal(0, h * .03), 1 + r.normal(0, .05)
        for st in G_[c].split('|'): P = [(int(q[0]), int(q[1])) for q in st.split()]; P = [(ox + (px * k * .88 + r.normal(0, j * k * 4)) * z + (6 - py) * k * slant, oy + (py * k + r.normal(0, j * k * 4)) * z) for px, py in P]; d.line(P, fill=fill, width=int(w), joint='curve'); [d.ellipse([px - w / 2, py - w / 2, px + w / 2, py + w / 2], fill=fill) for px, py in (P[0], P[-1])]
    return W
PAPER = (238, 232, 216); INK = (38, 44, 66); PEN = (52, 66, 120); GREY = (96, 96, 100)
def paper(w, h, c=PAPER, fold=True):  # sheet with soft creases and yellow edges
    b = np.ones((h, w, 3)) * np.array(c) / 255; n = N.gaussian_filter(rng.normal(0, 1, (h, w)), 14); n /= np.abs(n).max(); b *= 1 + n[..., None] * .035; y, x = np.mgrid[:h, :w]; e = np.minimum(np.minimum(x, w - x), np.minimum(y, h - y)); b *= (1 - .16 * ss(26, 0, e))[..., None] * np.array([1, .985, .95]) ** ss(30, 0, e)[..., None]
    if fold:
        for p, q in ((x, w / 2), (y, h / 2)): b *= 1 + (.05 * np.exp(-np.abs(p - q - 1.5)) - .07 * np.exp(-np.abs(p - q + 1)))[..., None]
    im = im8(b); return im, ImageDraw.Draw(im)
def wob(d, P, fill, w=2, j=1.2, close=False): P = [np.array(p, float) for p in P] + ([np.array(P[0], float)] if close else []); Q = [a + (b - a) * t + rng.normal(0, j, 2) for a, b in zip(P[:-1], P[1:]) for t in np.linspace(0, 1, 4)[:-1]] + [P[-1]]; d.line([tuple(q) for q in Q], fill=fill, width=w, joint='curve')
def brush(d, P, fill, w=12, j=2.5):  # poster paint
    P = [np.array(p, float) for p in P]
    for a, b in zip(P[:-1], P[1:]):
        n = max(2, int(np.linalg.norm(b - a) / 3))
        for t in np.linspace(0, 1, n): p = a + (b - a) * t + rng.normal(0, j * .3, 2); q = w * rng.uniform(.42, .56); c = tuple(int(np.clip(v + rng.normal(0, 5), 0, 255)) for v in fill); d.ellipse([p[0] - q, p[1] - q, p[0] + q, p[1] + q], fill=c)
def kid(i):  # children's paintings: a boat, my house, Button, mum, fish in the road, a lost cat, a house by a pink tree, a rainbow
    w, h = 260, 190; im, d = paper(w, h, (244, 241, 230), False); B, Y, R_, G2, P_, BK = (62, 120, 190), (246, 196, 50), (212, 66, 56), (84, 150, 78), (238, 150, 170), (40, 40, 46)
    if i in (0, 1, 4, 6): [brush(d, [(6, y), (w - 6, y + rng.normal(0, 4))], tuple(int(v * rng.uniform(.9, 1.1)) for v in B), 15) for y in range(h - 58 + (i == 4) * -20, h - 4, 13)]
    if i == 0: brush(d, [(60, 128), (90, 152), (170, 152), (200, 128), (60, 128)], (150, 90, 50), 14); brush(d, [(130, 126), (130, 40)], BK, 7); brush(d, [(136, 44), (186, 106), (136, 110), (150, 80)], R_, 16); [brush(d, [(x, 118), (x, 100)], c, 12) or d.ellipse([x - 9, 80, x + 9, 98], fill=(240, 200, 170)) for x, c in ((84, Y), (108, G2))]; brush(d, [(30, 30), (36, 34)], Y, 40)
    if i == 1: brush(d, [(50, 128), (50, 70), (120, 70), (120, 128)], (236, 236, 226), 10); brush(d, [(36, 72), (85, 30), (134, 72)], R_, 13); d.rectangle([70, 88, 100, 112], fill=Y); hand(d, (150, 26), 'MY', 30, BK, 5); hand(d, (150, 66), 'HOUSE', 24, BK, 5)
    if i == 2: brush(d, [(20, 172), (240, 172)], G2, 22); d.ellipse([92, 34, 172, 104], fill=(150, 160, 168)); d.rectangle([112, 44, 140, 62], fill=Y); d.ellipse([122, 64, 146, 88], fill=(40, 60, 70)); d.ellipse([130, 70, 138, 78], fill=(250, 200, 90)); [brush(d, [(132 + s * 38, 62), (132 + s * 84, 44)], BK, 6) for s in (-1, 1)]; hand(d, (72, 122), 'BUTTON', 26, BK, 5)
    if i == 3: [(brush(d, [(x, 108), (x, 150)], c, 30), d.ellipse([x - 17, 58, x + 17, 92], fill=(214, 160, 124) if k else (240, 200, 170)), brush(d, [(x - 14, 62), (x + 14, 60)], (60, 40, 30), 11)) for k, (x, c) in enumerate(((70, R_), (132, (120, 90, 170)), (186, Y)))]; hand(d, (74, 164), 'MUM ME SAM', 17, BK, 4)
    if i == 4: [(d.ellipse([x - 24, y - 11, x + 20, y + 11], fill=c), d.polygon([(x + 14, y), (x + 34, y - 12), (x + 34, y + 12)], fill=c), d.ellipse([x - 17, y - 5, x - 12, y], fill=BK)) for x, y, c in ((70, 130, Y), (160, 150, R_), (200, 116, (250, 140, 60)))]; brush(d, [(30, 70), (60, 60), (150, 60), (176, 74), (30, 74)], (90, 160, 160), 16)
    if i == 5: brush(d, [(90, 130), (150, 130)], (230, 140, 60), 56); d.ellipse([140, 62, 196, 112], fill=(230, 140, 60)); d.polygon([(146, 74), (150, 46), (166, 66)], fill=(230, 140, 60)); d.polygon([(174, 66), (188, 46), (192, 76)], fill=(230, 140, 60)); [d.ellipse([x, 80, x + 6, 88], fill=BK) for x in (156, 176)]; brush(d, [(66, 130), (40, 80)], (230, 140, 60), 11); hand(d, (20, 16), 'COME HOME PEAR', 17, BK, 4)
    if i == 6: brush(d, [(200, 30), (206, 34)], Y, 44); brush(d, [(80, 132), (80, 70)], (110, 74, 50), 12); [d.ellipse([80 + dx - 16, 56 + dy - 15, 80 + dx + 16, 56 + dy + 15], fill=P_) for dx, dy in rng.normal(0, 1, (16, 2)) * (26, 15)]; [d.ellipse([x, y, x + 7, y + 5], fill=P_) for x, y in rng.random((14, 2)) * (180, 40) + (20, 136)]
    if i == 7: [brush(d, [(130 + 85 * np.cos(t) * k, 150 - 110 * np.sin(t) * k) for t in np.linspace(0.1, 3.04, 14)], c, 12) for k, c in zip((1, .88, .76, .64, .52), (R_, (246, 140, 50), Y, G2, B))]; hand(d, (130, 160), 'THE SEA STOPS HERE', 13, BK, 3, a='m')
    return im
def draft(w, h, bg=(226, 226, 212)): im, d = paper(w, h, bg); d.rectangle([10, 10, w - 11, h - 11], outline=GREY, width=2); return im, d
def dim_(d, a, b, y, s, up=8): d.line([(a, y), (b, y)], fill=GREY, width=1); [d.line([(x, y - up), (x, y + up)], fill=GREY, width=1) for x in (a, b)]; hand(d, ((a + b) / 2, y - 15), s, 10, GREY, 1, a='m')
def cloth(w, h, f): y, x = np.mgrid[:h, :w]; a = f(x / w, y / h, x, y); a = a * (1 + .05 * np.sin(x * 2.1)[..., None] + .05 * np.sin(y * 2.1)[..., None] + rng.normal(0, .02, (h, w, 1))); return im8(a)
c_ = lambda h: np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)])
def rug(w, h, base, rim, pal, m=9):
    def f(u_, v_, x, y):
        a = np.ones((h, w, 3)) * c_(base); e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); q = lambda l, r, c: a.__setitem__((e >= l) & (e < r), c_(c)); q(8, 34, rim); q(12, 15, pal[2]); q(28, 31, pal[2]); z = (e >= 15) & (e < 28) & (((x + y) // 9) % 2 == 0); a[z] = c_(pal[0]); inn = e >= 40
        px, py = np.abs(((x - w / 2) / 58 + .5) % 1 - .5), np.abs(((y - h / 2) / 58 + .5) % 1 - .5); dd = np.floor((px + py) * m) ; idx = (np.floor((x - w / 2) / 58 + .5) + np.floor((y - h / 2) / 58 + .5)).astype(int) % 2
        for k in range(m): a[inn & (dd == k)] = c_([pal[0], base, pal[1], base, pal[2], base, rim, base, base][k % 9] if k < 7 else base)
        a[inn & (dd <= 1) & (idx == 1)] = c_(pal[2]); a[(e < 8) & ((x // 3) % 2 == 0)] = c_('#e8dfca'); return a * (.88 + .12 * u(N.gaussian_filter(rng.normal(0, 1, (h, w)), 20)))[..., None]
    return cloth(w, h, f)
def decals():
    A = Atlas(2048, 2048, 'RGBA'); rgba = lambda im: im.convert('RGBA'); add = lambda n, im: A.add(n, rgba(im))
    # ---- Teo: he built half this street
    im, d = draft(560, 380); y0 = 260
    d.polygon([(90, 150), (200, 66), (310, 150)], outline=INK, width=3); d.rectangle([104, 150, 296, y0], outline=INK, width=3); [d.rectangle([x, 176, x + 38, 216], outline=INK, width=2) for x in (122, 236)]; [d.line([(x + 19, 176), (x + 19, 216)], fill=INK) for x in (122, 236)]; d.rectangle([180, 184, 218, y0], outline=INK, width=2); d.line([(74, y0), (330, y0)], fill=INK, width=3); [d.line([(106, y), (294, y)], fill=(150, 150, 150)) for y in range(156, 258, 7)]; dim_(d, 104, 296, 290, '8.4 M'); hand(d, (200, 318), 'NO. 14 FRONT', 15, INK, 2, a='m')
    d.rectangle([360, 90, 520, 250], outline=INK, width=3); d.line([(430, 90), (430, 170)], fill=INK, width=3); d.line([(360, 190), (440, 190)], fill=INK, width=3); d.arc([400, 150, 440, 190], 0, 90, fill=GREY, width=1); [hand(d, (x, y), s, 11, GREY, 1, a='m') for x, y, s in ((395, 130, 'BED'), (475, 160, 'KITCHEN'), (400, 215, 'HALL'))]; hand(d, (440, 262), 'RAMP HERE FOR ANA', 12, (170, 50, 40), 2, a='m'); wob(d, [(436, 256), (420, 236)], (170, 50, 40), 2); hand(d, (30, 24), 'T. MARRIN', 15, INK, 2); hand(d, (530, 24), 'ALDER LANE', 14, INK, 2, a='r'); add('draw1', im)
    im, d = draft(700, 230); x = 34
    for i in range(7): w = [76, 90, 82, 96, 78, 88, 80][i]; hh = [70, 84, 64, 88, 74, 80, 70][i]; d.polygon([(x - 6, 170 - hh), (x + w / 2, 170 - hh - 34), (x + w + 6, 170 - hh)], outline=INK, width=2, fill=(218, 224, 226) if i == 2 else None); d.rectangle([x, 170 - hh, x + w, 170], outline=INK, width=2, fill=(170, 196, 214) if i == 2 else None); [d.rectangle([x + 10 + k * (w - 38), 182 - hh, x + 28 + k * (w - 38), 206 - hh], outline=INK) for k in (0, 1)]; d.rectangle([x + w / 2 - 8, 140, x + w / 2 + 8, 170], outline=INK); hand(d, (x + w / 2, 176), str(2 + i * 2), 11, GREY, 1, a='m'); i in (0, 1, 2, 4) and wob(d, [(x + w - 14, 196), (x + w - 8, 204), (x + w + 6, 186)], (40, 120, 60), 3, .5); x += w + 12
    d.line([(20, 170), (680, 170)], fill=INK, width=3); hand(d, (30, 22), 'MINE HAVE A TICK', 13, (40, 120, 60), 2); add('draw2', im)
    im, d = draft(300, 300, (206, 216, 222)); d.polygon([(40, 150), (70, 190), (230, 190), (262, 150)], outline=(30, 60, 110), width=3); d.line([(40, 150), (262, 150)], fill=(30, 60, 110), width=3); [d.line([(70 + i * 32, 150), (84 + i * 28, 190)], fill=(30, 60, 110)) for i in range(6)]; d.polygon([(40, 80), (90, 54), (220, 54), (262, 80), (220, 106), (90, 106)], outline=(30, 60, 110), width=2); hand(d, (150, 212), 'FLAT BOTTOM', 15, (30, 60, 110), 2, a='m'); hand(d, (150, 238), 'SHE CAN WELD IT', 14, (170, 50, 40), 2, a='m'); hand(d, (150, 22), 'BOAT FOR LENA', 15, (30, 60, 110), 2, a='m'); dim_(d, 40, 262, 136, '4.2 M', 4); add('draw3', im)
    # ---- Rana's register: rows of ticks that stop
    im, d = paper(400, 500); T(d, (24, 30), 'Class 7H', F(FB, 24), INK); T(d, (376, 30), 'R. Haddad', F(FR, 18), INK, 'rm'); nm = ['Amira', 'Benji', 'Callum', 'Dottie', 'Elif', 'Farid', 'Grace', 'Hugo', 'Imani', 'Jonah', 'Kiri', 'Leo', 'Maja', 'Noor', 'Otis', 'Priya', 'Quentin', 'Rosa', 'Samir', 'Tova', 'Uma', 'Vik']; days = [22, 21, 18, 15, 11, 7, 4, 2, 1, 1]
    for i, n in enumerate(nm): y = 66 + i * 19; T(d, (22, y), n, F(FR, 14), INK); d.line([(18, y + 9), (382, y + 9)], fill=(170, 180, 200)); [wob(d, [(150 + k * 24, y), (154 + k * 24, y + 5), (163 + k * 24, y - 7)], PEN, 2, .5) for k in range(10) if (i * 7) % 22 < days[k]]
    [d.line([(142 + k * 24, 54), (142 + k * 24, 484)], fill=(190, 196, 210)) for k in range(11)]; add('register', im)
    im, d = paper(300, 210); hand(d, (150, 26), 'IDRIS! SHOES.', 22, (180, 40, 40), 4, a='m'); hand(d, (150, 74), 'WINDOW 6 TO 8', 15, INK, 2, a='m'); hand(d, (150, 102), 'COUNT THEM', 15, INK, 2, a='m'); [wob(d, [(60 + i * 13 + (i // 5) * 14, 140), (60 + i * 13 + (i // 5) * 14, 172)], INK, 3, .8) if i % 5 < 4 else wob(d, [(60 + (i - 4.6) * 13 + (i // 5) * 14, 168), (60 + (i - .4) * 13 + (i // 5) * 14, 144)], INK, 3, .8) for i in range(13)]; add('note', im)
    im, d = new(210, 300, (22, 26, 58)); [d.point((x, y), (255, 255, 255)) for x, y in rng.random((160, 2)) * (210, 230)]; d.ellipse([40, 60, 170, 190], fill=(226, 178, 112)); d.ellipse([40, 48, 154, 176], fill=(240, 206, 150)); d.line([(10, 160), (200, 92)], fill=(200, 120, 90), width=9); T(d, (105, 246), 'GO AND SEE', F(FB, 26), (246, 240, 226), 'mm'); T(d, (105, 276), 'Orchard Observatory', F(FR, 14), (190, 196, 220), 'mm'); add('poster1', im)
    im, d = new(210, 300, (214, 74, 58)); [d.polygon([(0, 190 + i * 22), (60, 170 + i * 24), (130, 200 + i * 20), (210, 172 + i * 24), (210, 300), (0, 300)], fill=dim((60, 44, 90), 1 - i * .16)) for i in range(5)]; d.ellipse([70, 60, 140, 130], fill=(252, 214, 150)); T(d, (105, 30), 'LOW TIDE', F(FB, 34), (252, 236, 210), 'mm'); T(d, (105, 282), 'Mill Road Hall, Saturday', F(FD, 13), (252, 236, 210), 'mm'); add('poster2', im)
    # ---- Ilse's ward
    im, d = paper(320, 420); T(d, (20, 28), 'Ward 1 (my front room)', F(FB, 20), INK); hand(d, (300, 48), 'I. BRANDT', 11, PEN, 2, a='r')
    for i, (b, n, s) in enumerate((('BED 1', 'MR OYELARAN', 'CHEST. BETTER'), ('BED 2', 'ANNIE P.', 'TAKEN DAY 4'), ('SOFA', 'TOMAS', 'TAKEN DAY 6'))): y = 84 + i * 66; d.rectangle([16, y, 304, y + 56], outline=GREY, width=2); hand(d, (26, y + 9), b, 12, INK, 2); hand(d, (100, y + 9), n, 13, PEN, 2); hand(d, (100, y + 33), s, 11, PEN if i == 0 else (176, 40, 36), 2)
    T(d, (20, 300), 'Temp', F(FR, 13), INK); d.rectangle([16, 312, 304, 402], outline=GREY); [d.line([(16, y), (304, y)], fill=(190, 200, 214)) for y in range(324, 402, 13)]; wob(d, [(24 + i * 30, 345 + v) for i, v in enumerate((-20, -8, -26, -4, 6, 14, 22, 30, 33, 34))], (190, 40, 40), 3, .6); add('chart', im)
    im, d = paper(240, 300, (246, 246, 240), False); d.rectangle([0, 0, 239, 62], fill=(52, 104, 118)); T(d, (120, 32), 'MARCH', F(FB, 30), (255, 255, 255), 'mm')
    for n in range(1, 32):  # 1 March 2090 is a Wednesday
        k = n + 1; x, y = 26 + (k % 7) * 31, 92 + (k // 7) * 40; T(d, (x, y), str(n), F(FD, 15), INK, 'mm'); 4 < n < 14 and [wob(d, [(x - 10, y - 10 + s * 20), (x + 10, y + 10 - s * 20)], (190, 40, 40), 3, .8) for s in (0, 1)]
    add('calendar', im)
    im = grad(300, 200, (176, 206, 214), (232, 226, 206)); d = ImageDraw.Draw(im); d.rectangle([0, 158, 300, 200], fill=(120, 120, 116)); d.rounded_rectangle([40, 62, 262, 158], 14, fill=(196, 58, 44)); d.rectangle([40, 118, 262, 132], fill=(244, 232, 204)); [d.rounded_rectangle([54 + i * 41, 76, 86 + i * 41, 108], 4, fill=(60, 78, 88)) for i in range(5)]; [d.ellipse([x, 146, x + 24, 170], fill=(40, 40, 42)) for x in (70, 110, 180, 216)]; d.rounded_rectangle([130, 42, 174, 62], 3, fill=(30, 30, 34)); T(d, (152, 52), '6', F(FB, 18), (255, 190, 80), 'mm'); add('tram', im)
    # ---- the hall: who is here, and what the children did about it
    im, d = paper(460, 860); hand(d, (230, 24), 'WHO IS HERE', 34, (170, 44, 38), 6, a='m'); L = ['MRS. OKAFOR', 'BILL AND JEAN', 'SAM', 'ANNIE P.', 'TOMAS', 'THE LIU FAMILY (4)', 'GRANDAD FINCH', 'ELIF', 'ROSA + BABY', 'MR. DEAN', 'KIRI', 'THE TWINS', 'PIP', 'BUTTON']; gone = {3, 4, 1, 6, 9}; boat = {0, 2, 5, 7, 8, 10, 11}
    for i, n in enumerate(L): y = 92 + i * 46; h = 25 if i < 13 else 30; w = hand(d, (40, y), n, h if len(n) < 15 else 19, [INK, PEN, (60, 60, 60), (40, 90, 70)][i % 4] if i < 12 else (232, 150, 20), 4 if i < 12 else 6, .05 if i < 12 else .1); i in gone and wob(d, [(34, y + 14), (44 + w, y + 10)], (170, 44, 38), 4, 1.5); i in boat and hand(d, (436, y + 5), 'BOAT', 15, (40, 110, 70), 3, a='r')
    hand(d, (40, 92 + 14 * 46), 'TEO? LENA? RANA?', 22, GREY, 3); hand(d, (40, 92 + 15 * 46), 'IDRIS? ILSE? TRAM MAN?', 19, GREY, 3); add('names', im)
    for i in range(8): add(f'kid{i}', kid(i))
    im, d = new(560, 280, (38, 54, 48)); a = np.asarray(im) / 255. * (1 + .5 * N.gaussian_filter(rng.normal(0, 1, (280, 560)), 9)[..., None]) + .05 * u(N.gaussian_filter(rng.normal(0, 1, (280, 560)), (3, 30)))[..., None]; im = im8(a); d = ImageDraw.Draw(im); W_ = (226, 230, 222); hand(d, (280, 20), 'BOAT AT FIRST LIGHT', 30, W_, 4, a='m'); hand(d, (30, 78), 'SMALL BOAT = 3 TRIPS', 22, W_, 3); hand(d, (30, 116), '1. CAN NOT WALK', 20, (244, 200, 120), 3); hand(d, (30, 148), '2. SMALL ONES', 20, (244, 200, 120), 3); hand(d, (30, 180), '3. EVERYBODY ELSE', 20, (244, 200, 120), 3); wob(d, [(380, 210), (400, 240), (500, 240), (524, 210), (380, 210)], W_, 4); wob(d, [(450, 208), (450, 150)], W_, 4); d.ellipse([440, 130, 460, 150], outline=(250, 210, 90), width=4); wob(d, [(360, 252), (400, 246), (440, 254), (480, 246), (540, 254)], (120, 180, 210), 4); hand(d, (30, 232), 'BRING YOUR BLANKET', 16, (240, 130, 120), 3); add('board', im)
    # ---- photographs and small print
    for i in range(6):
        im = grad(120, 150, *[((196, 210, 214), (214, 200, 168)), ((236, 206, 170), (190, 130, 104)), ((180, 204, 176), (110, 140, 96)), ((206, 200, 214), (150, 140, 160)), ((170, 200, 220), (230, 226, 210)), ((226, 214, 190), (170, 150, 120))][i]); d = ImageDraw.Draw(im); F_ = [[(44, 1., (92, 116, 140), (222, 178, 146)), (78, .92, (180, 80, 70), (226, 186, 156))], [(60, .8, (240, 236, 226), (150, 104, 74))], [(36, 1, (70, 84, 70), (170, 120, 86)), (66, .9, (206, 160, 70), (176, 126, 92)), (92, .55, (180, 70, 66), (176, 126, 92))], [(60, 1.1, (40, 52, 74), (120, 80, 58))], [(46, .6, (246, 196, 60), (232, 192, 160)), (74, .95, (70, 90, 120), (226, 184, 152))], [(40, .95, (120, 70, 80), (190, 140, 106)), (80, .95, (60, 70, 66), (190, 140, 106))]][i]
        for x, s, c, k in F_: h = 78 * s; y = 150; d.rounded_rectangle([x - 19 * s, y - h, x + 19 * s, y + 9], 13, fill=c); d.ellipse([x - 12 * s, y - h - 27 * s, x + 12 * s, y - h + 3], fill=k); d.pieslice([x - 13 * s, y - h - 30 * s, x + 13 * s, y - h - 4], 180, 360, fill=dim((60, 44, 34), .8 + .3 * (i % 3)))
        add(f'photo{i}', im.filter(ImageFilter.GaussianBlur(.8)))
    im, d = new(640, 120, (30, 24, 20)); x = 2
    while x < 634: w = int(rng.integers(9, 27)); h = int(rng.integers(80, 116)); c = [(140, 52, 44), (58, 84, 100), (206, 190, 150), (74, 96, 74), (190, 140, 60), (96, 70, 96), (222, 214, 200), (40, 50, 64)][int(rng.integers(8))]; d.rectangle([x, 119 - h, x + w - 2, 119], fill=c); d.line([(x, 119 - h), (x, 119)], fill=dim(c, 1.15)); d.line([(x + w - 3, 119 - h), (x + w - 3, 119)], fill=dim(c, .6)); w > 12 and d.rectangle([x + 3, 119 - h + 12, x + w - 6, 119 - h + 17], fill=dim((230, 210, 160), .8)); w > 15 and d.rectangle([x + w // 2 - 2, 119 - h + 26, x + w // 2, 100], fill=dim((230, 220, 190), .75)); x += w
    add('books', im)
    im, d = new(128, 128, (244, 242, 234)); [d.line([(64 + 50 * np.sin(k * np.pi / 6), 64 - 50 * np.cos(k * np.pi / 6)), (64 + 58 * np.sin(k * np.pi / 6), 64 - 58 * np.cos(k * np.pi / 6))], fill=(30, 30, 34), width=4) for k in range(12)]; d.line([(64, 64), (84, 36)], fill=(30, 30, 34), width=6); d.line([(64, 64), (50, 14)], fill=(30, 30, 34), width=4); d.ellipse([58, 58, 70, 70], fill=(190, 50, 40)); add('clock', im)
    im, d = new(420, 72, (190, 170, 130)); [(d.rectangle([4 + i * 52, 4, 52 + i * 52, 68], fill=c), d.rectangle([9 + i * 52, 20, 47 + i * 52, 52], fill=(242, 236, 220)), hand(d, (28 + i * 52, 30), s, 9, INK, 2, a='m')) for i, (s, c) in enumerate((('RICE', (150, 60, 50)), ('PEAS', (80, 120, 70)), ('BEAN', (180, 120, 50)), ('SOUP', (170, 70, 50)), ('MILK', (90, 120, 150)), ('TEA', (110, 80, 60)), ('OATS', (190, 160, 90)), ('PEAR', (130, 150, 80))))]; add('tins', im)
    # ---- Kade's camp: the road so far and the nights
    im, d = paper(360, 260); wob(d, [(40, 230), (80, 190), (76, 150), (130, 126), (170, 130), (200, 90), (246, 84), (280, 46)], (180, 40, 36), 4, 1.5); [wob(d, [(x, 20), (x + rng.normal(0, 20), 240)], (150, 160, 170), 2, 3) for x in (90, 180, 290)]; [wob(d, [(16, y), (340, y + rng.normal(0, 16))], (150, 160, 170), 2, 3) for y in (70, 150, 210)]; hand(d, (24, 236), 'CITY', 13, INK, 2); hand(d, (206, 100), 'TUNNEL', 12, INK, 2); hand(d, (258, 22), 'SIGNAL?', 16, (180, 40, 36), 3); d.ellipse([266, 40, 292, 62], outline=(180, 40, 36), width=3); hand(d, (18, 18), 'SIX MONTHS', 14, INK, 2); add('kmap', im)
    im = Image.new('RGBA', (640, 150), (236, 232, 220, 0)); d = ImageDraw.Draw(im)
    for i in range(60): g, k = divmod(i, 5); x, y = 14 + (g % 6) * 104, 12 + (g // 6) * 70; wob(d, [(x + k * 17, y), (x + k * 17, y + 52)] if k < 4 else [(x - 8, y + 44), (x + 62, y + 8)], (238, 234, 222, 230), 5, 1.4)
    add('tally', im)
    # ---- signs
    for n, w, h, s, bg, fg, z in (('alder', 560, 120, 'Alder Reach  400 m', (26, 84, 70), (240, 244, 240), 46), ('sosp', 150, 150, 'SOS', (232, 110, 30), (255, 255, 255), 58), ('roofs', 260, 90, 'ROOF', (38, 70, 96), (240, 244, 244), 56), ('water', 330, 120, 'DRINKING WATER', (40, 96, 130), (244, 248, 248), 32), ('hallname', 620, 90, 'ALDER REACH SCHOOL', (0, 0, 0, 0), (40, 60, 70, 255), 50)):
        im = Image.new('RGBA', (w, h), bg if len(bg) == 4 else (*bg, 255)); d = ImageDraw.Draw(im); T(d, (w / 2, h / 2 - (12 if n == 'water' else 0)), s, F(FB, z), fg, 'mm', 1); len(bg) == 3 and d.rounded_rectangle([5, 5, w - 6, h - 6], 9, outline=fg, width=3); n == 'water' and hand(d, (w / 2, 80), 'BOIL IT FIRST', 18, (255, 220, 120), 3, a='m'); A.add(n, im)
    im = Image.new('RGBA', (300, 110), (196, 150, 98, 255)); d = ImageDraw.Draw(im); [d.line([(0, y), (300, y + 3)], fill=(170, 124, 78, 255), width=2) for y in range(8, 110, 13)]; hand(d, (150, 24), 'THE LADIES', 30, (250, 244, 226, 255), 6, a='m'); hand(d, (150, 74), 'PLEASE SHUT THE DOOR', 13, (250, 244, 226, 255), 3, a='m'); A.add('ladies', im)
    # painted on the roof for anybody who still flies
    im = Image.new('RGBA', (640, 300), (240, 236, 224, 0)); d = ImageDraw.Draw(im); hand(d, (320, 24), 'WE ARE', 116, (240, 236, 224, 255), 26, .035, a='m', sp=.86); hand(d, (320, 166), 'HERE', 116, (240, 236, 224, 255), 26, .05, a='m', sp=.98); a = np.asarray(im).astype(float); n = u(N.gaussian_filter(rng.normal(0, 1, (300, 640)), 1.6)) * .6 + u(N.gaussian_filter(rng.normal(0, 1, (300, 640)), 18)) * .5; a[..., 3] *= ss(.22, .42, n); A.add('deck', Image.fromarray(a.astype(np.uint8)))
    # cab: hands of every child in the school, going up like birds
    im = Image.new('RGBA', (620, 380), (255, 255, 255, 0)); d = ImageDraw.Draw(im); pal = [(224, 86, 66), (242, 176, 56), (76, 150, 170), (110, 160, 90), (150, 110, 170), (238, 146, 160)]
    for i in range(46): t = i / 46; x, y = 40 + 540 * t + rng.normal(0, 26), 330 - 270 * t ** 1.2 + rng.normal(0, 32); s = rng.uniform(.75, 1.05); a_ = rng.normal(-.3, .35); c = (*pal[i % 6], 235); R2 = lambda p: (x + (p[0] * np.cos(a_) - p[1] * np.sin(a_)) * s, y + (p[0] * np.sin(a_) + p[1] * np.cos(a_)) * s); q = 10 * s; cx, cy = R2((0, 6)); d.ellipse([cx - q, cy - q, cx + q, cy + q], fill=c); [d.line([R2((fx * .55, 2)), R2((fx, fy))], fill=c, width=int(6 * s)) or d.ellipse([R2((fx, fy))[0] - 3 * s, R2((fx, fy))[1] - 3 * s, R2((fx, fy))[0] + 3 * s, R2((fx, fy))[1] + 3 * s], fill=c) for fx, fy in ((-15, 0), (-9, -15), (-2, -19), (5, -17), (12, -11))]
    A.add('hands', im)
    im = Image.new('RGBA', (90, 560), (250, 236, 190, 255)); d = ImageDraw.Draw(im); [(d.line([(0, 555 - i * 34), (34 if i % 2 else 56, 555 - i * 34)], fill=(60, 60, 70, 255), width=3), i % 2 == 0 and hand(d, (60, 548 - i * 34), str(60 + i * 10), 9, (60, 60, 70, 255), 2)) for i in range(16)]; [(wob(d, [(36, y), (86, y)], c, 3, 1), hand(d, (40, y - 13), s, 10, c, 2)) for y, s, c in ((330, 'PIP', (226, 130, 20, 255)), (250, 'SAM', (50, 90, 170, 255)), (210, 'KIRI', (170, 50, 60, 255)))]; A.add('height', im)
    # ---- textiles (opaque)
    add('rug1', rug(520, 340, '#7c2f2a', '#23344a', ['#d9b36a', '#b9583a', '#e9dcc0'])); add('rug2', rug(400, 280, '#3e5a58', '#c9a45c', ['#e4d6b8', '#a94f3a', '#22363a'])); Q_ = ['#c86a58', '#e8d8b4', '#6f93a0', '#d9a54a', '#8aa07a', '#f0ece0', '#a3556a']
    qi = rng.integers(0, 7, (8, 8)); add('quilt', cloth(320, 320, lambda a, b, x, y: np.array([c_(q) for q in Q_])[np.where((x % 40) + (y % 40) < 40, qi[y // 40, x // 40], qi[(y // 40 + 3) % 8, (x // 40 + 5) % 8])] * (1 - .35 * ((x % 40 < 1) | (y % 40 < 1)))[..., None]))
    add('stripe', cloth(200, 200, lambda a, b, x, y: np.where(((y % 50) < 9)[..., None], c_('#3f6f86'), np.where((((y - 14) % 50) < 3)[..., None], c_('#3f6f86'), c_('#ece8dc'))))); add('tartan', cloth(200, 200, lambda a, b, x, y: c_('#7a2c2a') * (.55 + .45 * ((x % 50) > 16))[..., None] * (.55 + .45 * ((y % 50) > 16))[..., None] + c_('#d8b060') * (((x % 50) == 34) | ((y % 50) == 34))[..., None] * .5))
    im, d = new(300, 300, (236, 230, 214)); [([d.ellipse([x + 11 * np.cos(k * 1.257) - 8, y + 11 * np.sin(k * 1.257) - 8, x + 11 * np.cos(k * 1.257) + 8, y + 11 * np.sin(k * 1.257) + 8], fill=c) for k in range(5)], d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=(240, 196, 90)), d.line([(x, y + 18), (x + 6, y + 40)], fill=(120, 146, 104), width=4)) for (x, y), c in zip([(40, 40), (140, 70), (240, 36), (90, 150), (200, 160), (36, 230), (140, 246), (256, 250)], [(206, 98, 92), (112, 146, 170), (214, 150, 90)] * 3)]; add('floral', im)
    # ---- wear: alpha
    def al(n, w, h, rgb, a): b = np.zeros((h, w, 4)); b[..., :3] = np.array(rgb) / 255; b[..., 3] = a; A.add(n, Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8), 'RGBA'))
    nz = lambda w, h, s, sy=None: u(N.gaussian_filter(rng.normal(0, 1, (h, w)), (sy or s, s))); g = lambda w, h: np.mgrid[:h, :w] / np.array([h, w])[:, None, None]
    y, x = g(256, 256); r = np.hypot(x - .5, y - .5) * 2; al('blob', 128, 128, (6, 7, 8), (ss(1, .1, r) ** 1.4 * .8)[::2, ::2]); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); al('shade', 128, 128, (6, 7, 8), (ss(0, .26, e) * .72)[::2, ::2]); al('streak', 256, 256, (40, 42, 34), ss(.35, .9, nz(256, 256, 5, 70)) * ss(0, .06, y) * ss(1, .35, y) * ss(0, .1, x) * ss(1, .9, x) * .72); al('rust', 160, 200, (110, 58, 30), (ss(.4, .9, nz(256, 256, 4, 60)) * ss(1, .3, y) * ss(.5, .2, np.abs(x - .5)) * .8)[:200, :160]); al('moss', 256, 256, (74, 92, 40), ss(.52, .7, nz(256, 256, 5) * .5 + nz(256, 256, 24) * .5 + (1 - r) * .25) * ss(1, .6, r) * .9); al('damp', 256, 256, (26, 28, 26), ss(.3, .8, nz(256, 256, 18) + .35 - r * .6) * .62 * ss(1, .8, r))
    im = Image.new('L', (256, 256)); d = ImageDraw.Draw(im)
    for _ in range(5):
        p = np.array([128., 128.]); a_ = rng.random() * 6.28
        for k in range(16): q = p + 11 * np.array([np.cos(a_), np.sin(a_)]); d.line([*p, *q], fill=255, width=max(1, 3 - k // 6)); p = q; a_ += rng.normal(0, .5)
    al('crack', 256, 256, (20, 20, 20), np.asarray(im) / 255. * .8)
    y, x = g(512, 96); wv = .5 + .16 * (nz(512, 96, 40) - .5); al('tide', 512, 96, (52, 50, 34), (ss(wv - .06, wv + .04, y) * (.62 + .3 * nz(512, 96, 6)) + np.exp(-((y - wv) / .03) ** 2) * .3) * ss(1, .86, y))
    im = Image.new('RGBA', (256, 256), (240, 190, 200, 0)); d = ImageDraw.Draw(im); [(d.ellipse([x - 3.4, y - 2.2, x + 3.4, y + 2.2], fill=c)) for (x, y), c in zip(rng.random((150, 2)) * 246 + 5, [(248, 206, 214, 255), (240, 176, 192, 255), (252, 230, 232, 255)] * 50)]; A.add('petals', im)
    for n, c in (('w', (236, 236, 228)), ('k', (24, 26, 28)), ('y', (236, 184, 60)), ('r', (178, 52, 42))): add('c_' + n, Image.new('RGB', (24, 24), c))
    A.pack(); a = np.asarray(A.im).copy(); m = a[..., 3] > 0; idx = N.distance_transform_edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][idx[0], idx[1]]; Image.fromarray(a).save(f'{OUT}/si_decals.webp', quality=80, method=6, exact=True); print('decals', os.path.getsize(f'{OUT}/si_decals.webp') // 1024); return A.r
def signs():
    A = Atlas(1024, 512, 'RGB'); im, d = new(256, 96, (18, 10, 3)); d.rectangle([0, 0, 255, 95], fill=(255, 176, 90)); [d.line([(14 + i * 9.5, 20), (14 + i * 9.5, 44 if i % 4 else 54)], fill=(60, 26, 8), width=2) for i in range(25)]; [T(d, (14 + i * 38, 70), s, F(FD, 17), (60, 26, 8), 'mm') for i, s in enumerate(('88', '92', '96', '100', '104', '107'))]; d.rectangle([168, 6, 172, 90], fill=(210, 20, 10)); A.add('dial', im)
    im, d = new(160, 256, (10, 12, 14)); [(d.ellipse([40, y, 120, y + 80], outline=c, width=6), T(d, (80, y + 40), s, F(FB, 32), c, 'mm')) for y, s, c in ((30, 'R', (255, 190, 90)), (140, 'H', (150, 160, 160)))]; A.add('panel', im); im, d = new(300, 80, (4, 70, 40)); T(d, (150, 41), 'WAY OUT', F(FB, 46), (220, 255, 232), 'mm', 2); A.add('exit', im)
    im = grad(200, 150, (24, 40, 54), (12, 20, 30)); d = ImageDraw.Draw(im); [d.line([(14, y), (14 + int(rng.integers(60, 160)), y)], fill=(130, 190, 200), width=3) for y in range(20, 130, 12)]; A.add('laptop', im)
    for n, c in (('red', (255, 30, 20)), ('white', (250, 250, 246)), ('cool', (190, 220, 255)), ('amber', (255, 166, 50)), ('green', (70, 230, 130)), ('warm', (255, 196, 120)), ('flame', (255, 150, 50)), ('black', (0, 0, 0))): A.add('c_' + n, Image.new('RGB', (26, 26), c))
    A.pack(); A.im.save(f'{OUT}/si_signs.webp', quality=82, method=6); return A.r
def leaf():  # 4 x 2 cards of 512: lettuce, tomato, beans, house plant / cherry, magnolia, green crown, reeds
    ZZ = 1024; sheet = Image.new('RGBA', (2048, 1024), (80, 100, 60, 0)); jit = lambda c, k=14: tuple(int(np.clip(v + rng.normal(0, k), 0, 255)) for v in c)
    def lf(d, x, y, a, l, w, c, vein=True, cup=.8):
        t = np.linspace(0, 1, 12); s = np.sin(t ** cup * np.pi) * w; cs, sn = np.cos(a), np.sin(a); top = [(x + cs * l * i - sn * k, y + sn * l * i + cs * k) for i, k in zip(t, s)]; bot = [(x + cs * l * i + sn * k, y + sn * l * i - cs * k) for i, k in zip(t, s)]; mid_ = [(x + cs * l * i, y + sn * l * i) for i in t]
        d.polygon(top + mid_[::-1], fill=(*c, 255)); d.polygon(bot + mid_[::-1], fill=(*dim(c, .82), 255)); vein and d.line([mid_[0], mid_[-2]], fill=(*[min(255, v) for v in dim(c, 1.28)], 255), width=max(2, int(w * .1)))
    def branch(d, x, y, a, l, w, c, bend=.12, steps=9):
        P = [(x, y)]
        for _ in range(steps): a += rng.normal(0, bend); P.append((P[-1][0] + np.cos(a) * l / steps, P[-1][1] + np.sin(a) * l / steps))
        for i in range(steps): d.line([P[i], P[i + 1]], fill=(*c, 255), width=max(2, int(w * (1 - i / steps * .7))))
        return P
    def bloom(d, x, y, r, c, n=5): a0 = rng.random() * 6; c = jit(c, 8); [d.ellipse([x + r * .55 * np.cos(a0 + i * 6.283 / n) - r * .5, y + r * .55 * np.sin(a0 + i * 6.283 / n) - r * .5, x + r * .55 * np.cos(a0 + i * 6.283 / n) + r * .5, y + r * .55 * np.sin(a0 + i * 6.283 / n) + r * .5], fill=(*dim(c, .93 + .07 * (i % 2)), 255)) for i in range(n)]; d.ellipse([x - r * .2, y - r * .2, x + r * .2, y + r * .2], fill=(*dim(c, .72), 255))
    for i in range(8):
        im = Image.new('RGBA', (ZZ, ZZ), (0, 0, 0, 0)); d = ImageDraw.Draw(im); H = ZZ / 2
        if i == 0:
            for r, n, s, c in ((330, 12, 150, (70, 120, 46)), (230, 10, 130, (100, 152, 58)), (130, 8, 110, (140, 186, 82)), (50, 6, 80, (178, 210, 120))):
                for k in range(n): a = k * 6.283 / n + rng.normal(0, .12); lf(d, H + np.cos(a) * r * .15, H + np.sin(a) * r * .15, a, r + 110, s * .62, jit(c, 9), True, .65)
        if i in (1, 2):
            for k in range(3 if i == 1 else 4):
                P = branch(d, H + (k - 1.2) * 90, ZZ - 6, -np.pi / 2 + (k - 1.2) * .13, 930, 15, (92, 118, 52), .10, 12)
                for j, (x, y) in enumerate(P[1:]):
                    for s in (-1, 1): a = -np.pi / 2 + s * rng.uniform(.9, 1.7); q = branch(d, x, y, a, 110, 6, (92, 118, 52), .1, 3); [lf(d, *q[-1], a + e, 105 if i == 1 else 125, 26 if i == 1 else 50, jit((66, 108, 44) if i == 1 else (84, 130, 54), 12)) for e in ((-.6, 0, .6) if i == 1 else (-.5, .5))]
                    if i == 1 and j in (3, 5, 7, 8):
                        for _ in range(2): cx, cy = x + rng.normal(0, 46), y + rng.normal(10, 26); c = jit((206, 52, 34) if rng.random() < .7 else (222, 140, 44), 8); d.ellipse([cx - 27, cy - 26, cx + 27, cy + 26], fill=(*c, 255)); d.ellipse([cx - 14, cy - 17, cx - 4, cy - 8], fill=(*[min(255, v) for v in dim(c, 1.3)], 255))
        if i == 3:
            for k in range(17): a = -np.pi / 2 + (k - 8) * .19 + rng.normal(0, .08); l = 520 + 330 * np.cos((k - 8) * .19); q = branch(d, H, ZZ - 8, a, l * .55, 11, (86, 118, 60), .05, 5); lf(d, *q[-1], a + (k - 8) * .05, l * .5, 60, jit((54, 104, 56), 12), True, .75)
        if i in (4, 5, 6):
            tips = []
            for k in range(8): a = -np.pi / 2 + (k - 3.5) * .33 + rng.normal(0, .1); P = branch(d, H, ZZ * .80, a, 520 + rng.normal(0, 60), 20, (74, 58, 50), .16, 9); tips += P[3:]; [tips.extend(branch(d, *P[j], a + s * .6, 200, 9, (74, 58, 50), .2, 5)[2:]) for j, s in ((4, 1), (6, -1), (7, 1))]
            for x, y in tips:
                if i == 4: [bloom(d, x + rng.normal(0, 40), y + rng.normal(0, 36), rng.uniform(20, 32), [(246, 196, 208), (238, 168, 188), (252, 222, 226), (228, 146, 170)][int(rng.integers(4))]) for _ in range(5)]
                if i == 5:
                    if rng.random() < .62: [lf(d, x, y, a, rng.uniform(70, 96), 24, jit((248, 236, 226) if k % 2 else (232, 196, 200), 6), False, .9) for k, a in enumerate(-np.pi / 2 + np.linspace(-1.1, 1.1, 5) + rng.normal(0, .15, 5))]
                    if rng.random() < .3: lf(d, x, y, rng.random() * 6.28, 66, 20, jit((116, 138, 70)))
                if i == 6: [lf(d, x + rng.normal(0, 30), y + rng.normal(0, 30), rng.random() * 6.28, rng.uniform(64, 100), 25, jit([(84, 112, 58), (104, 130, 66), (66, 94, 54)][k % 3], 10)) for k in range(6)]
        if i == 7: [branch(d, H + rng.normal(0, 210), ZZ, -np.pi / 2 + rng.normal(0, .16), rng.uniform(420, 980), rng.uniform(8, 17), jit([(122, 128, 76), (150, 142, 92), (92, 108, 62)][k % 3], 10), .06, 9) for k in range(90)]
        sheet.paste(im.resize((512, 512), Image.LANCZOS), ((i % 4) * 512, (i // 4) * 512))
    a = np.asarray(sheet).copy(); m = a[..., 3] > 90; idx = N.distance_transform_edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][idx[0], idx[1]]; sheet = Image.fromarray(a); sheet.save(f'{OUT}/si_leaf.webp', quality=74, method=6, exact=True); print('leaf', os.path.getsize(f'{OUT}/si_leaf.webp') // 1024)
if __name__ == '__main__':
    todo = [a for a in sys.argv[1:] if not a.endswith('.json')] or ['sets', 'signs', 'decals', 'leaf']; p = f'{OUT}/si_atlas.json'; J = json.load(open(p)) if os.path.exists(p) else {}
    if 'sets' in todo: sets()
    if 'leaf' in todo: leaf()
    if 'signs' in todo: J['signs'] = signs()
    if 'decals' in todo: J['decals'] = decals()
    json.dump(J, open(p, 'w'), separators=(',', ':'))
