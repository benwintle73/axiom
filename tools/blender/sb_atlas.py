# Atlases of Alder Reach: leaves (blossom, hedge, roses; alpha test), cards (doors, signs, washing, drawings, chalk; alpha), pane (curtains in front of rooms; alpha). Rects: sb_atlas.json, uv [u0,v0,u1,v1], v up.
# run: /opt/bl/v/bin/python tools/blender/sb_atlas.py [leaves cards pane]
import sys, colorsys; import city_atlas as ca
from city_atlas import *
ca.JS = f'{OUT}/sb_atlas.json'; rng = np.random.default_rng(2090); R = rng.random; TAU = 6.2832
def hsv(h, s, v): return tuple(int(255 * c) for c in colorsys.hsv_to_rgb(h % 1, min(1, max(0, s)), min(1, max(0, v))))
def new(w, h, k=2): im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0)); return im, ImageDraw.Draw(im)
def down(im, k=2): return dil(im.resize((im.size[0] // k, im.size[1] // k), Image.LANCZOS))
def blob(cx, cy, a, l, w, bulge=.55, n=9, sk=0.):  # petal or leaf outline from (cx,cy) along a
    t = np.linspace(0, 1, n); hw = w * np.sin(np.pi * t ** bulge) * .5; ca_, sa = np.cos(a), np.sin(a); P = [(cx + ca_ * l * q - sa * (e + sk * q * q), cy + sa * l * q + ca_ * (e + sk * q * q)) for q, e in zip(t, hw)] + [(cx + ca_ * l * q - sa * (-e + sk * q * q), cy + sa * l * q + ca_ * (-e + sk * q * q)) for q, e in zip(t[::-1], hw[::-1])]; return P
def flower(d, x, y, r, k, deep=False):  # five cherry petals, k 0 (deep shade) .. 1 (front)
    sq = .55 + .45 * R(); th = R() * TAU; rot = R() * 3.14; h = .955 + R() * .02
    for i in range(5):
        a = th + i * TAU / 5 + rng.normal(0, .08); P = blob(0, 0, a, r, r * .92, .8); q = lambda S: [(x + px * np.cos(rot) - py * sq * np.sin(rot), y + px * np.sin(rot) + py * sq * np.cos(rot)) for px, py in S]
        s0 = (.13 if deep else .06) + .09 * (1 - k); v = .50 + .50 * k + rng.normal(0, .02); d.polygon(q(P), fill=hsv(h, s0, v) + (255,)); d.polygon(q(blob(0, 0, a, r * .55, r * .5, .8)), fill=hsv(h - .01, s0 + .12, v * .96) + (255,))
    d.ellipse([x - r * .13, y - r * .13, x + r * .13, y + r * .13], fill=hsv(.94, .55, .35 + .4 * k) + (255,))
    for i in range(6): a = R() * TAU; m = r * (.2 + .2 * R()); px, py = x + np.cos(a) * m, y + np.sin(a) * m * sq; d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(236, 200, 120, 255))
def twig(d, P, w, c=(66, 50, 44)):
    for i in range(len(P) - 1): d.line([P[i], P[i + 1]], fill=c + (255,), width=max(2, int(w * (1 - .7 * i / len(P)))))
def leaves():
    A = Atlas(2048, 2048, 'RGBA', (200, 170, 176, 0))
    for n in range(3):  # cherry: a ball of flowers
        im, d = new(400, 400); [twig(d, [(400, 400), (400 + np.cos(a) * 180, 400 + np.sin(a) * 180), (400 + np.cos(a + .3) * 340, 400 + np.sin(a + .3) * 340)], 12) for a in R(4) * TAU]
        N_ = 420
        for i in range(N_): k = i / N_; r = 350 * np.sqrt(R()) * (1 - .25 * k) * (1 + .1 * np.sin(5 * R())); a = R() * TAU; flower(d, 400 + np.cos(a) * r, 400 + np.sin(a) * r * .92 - 20 * k, 27 + 8 * R(), np.clip(k * .8 + .3 - r / 1600 * 0 - (np.sin(a) * r) / 1300, 0, 1), n == 2)
        for i in range(9): a = R() * TAU; r = 220 + 90 * R(); d.polygon(blob(400 + np.cos(a) * r, 400 + np.sin(a) * r, a + rng.normal(0, .5), 60, 24), fill=hsv(.05 + .05 * R(), .5, .5) + (255,))
        A.add(f'cherry{n}', down(im))
    for n in range(2):  # a branch end, flowers along it
        im, d = new(620, 300); P = [(10, 330)]; [P.append((P[-1][0] + 118, P[-1][1] + rng.normal(-8, 26))) for _ in range(10)]; twig(d, P, 18)
        for i in range(230): j = min(9, int(1 + 9 * R() ** .8)); k = i / 120; q = P[j]; flower(d, np.clip(q[0] + rng.normal(0, 60), 50, 1190), np.clip(q[1] + rng.normal(10, 62), 50, 550), 24 + 8 * R(), .25 + .75 * k)
        A.add(f'spray{n}', down(im))
    for n in range(2):  # magnolia: big upright cups, white inside, wine outside
        im, d = new(400, 400); [twig(d, [(400, 780), (400 + s * 120, 500), (400 + s * 230, 260)], 16, (84, 74, 66)) for s in (-1, -.3, .5, 1)]
        for i in range(26):
            k = i / 26; x, y = np.clip([400 + rng.normal(0, 170), 420 + rng.normal(0, 165)], [135, 150], [665, 690]); t = -1.57 + (x - 400) / 420 + rng.normal(0, .2)
            for j, o in enumerate((-.75, .75, -.42, .42, 0)): v = .55 + .45 * k + rng.normal(0, .02); P = blob(x, y, t + o, 128, 62, .75); d.polygon(P, fill=hsv(.92, .10 + .05 * (j < 2), v) + (255,)); d.polygon(blob(x, y, t + o, 74, 44, .6), fill=hsv(.90, .36, v * .84) + (255,)); d.line(P[2:7], fill=hsv(.92, .2, v * .8) + (255,), width=2)
        A.add(f'magnolia{n}', down(im))
    def leafball(name, w, h, n, L, W, hue, sat, val, wild=0., extra=None, sh=1.):
        im, d = new(w, h); cx, cy = w, h
        for i in range(n):
            k = i / n; a = R() * TAU; r = np.sqrt(R()) * (1 - .15 * k); x, y = cx + np.cos(a) * r * w * .86, cy + np.sin(a) * r * h * .86; b = a + rng.normal(0, .9); l = L * (.7 + .6 * R()); v = val * (.35 + .75 * k) * (1.1 - .25 * y / (2 * h)) + rng.normal(0, .03); P = blob(x, y, b, l, W * (.8 + .4 * R()), .6); hh = hue + rng.normal(0, .014)
            d.polygon(P, fill=hsv(hh, sat, v) + (255,)); d.polygon(P[:9] + [P[0]], fill=hsv(hh, sat * .88, v * 1.18) + (255,)); 
        extra and extra(im, d); A.add(name, down(im))
    leafball('hedge0', 380, 380, 620, 62, 32, .245, .52, .40); leafball('hedge1', 380, 380, 560, 58, 30, .225, .50, .44)
    leafball('green', 380, 380, 230, 118, 52, .235, .55, .50); leafball('ivy', 380, 380, 330, 84, 74, .28, .50, .32)
    def roses(im, d):
        for i in range(30):
            x, y = 380 + rng.normal(0, 190), 380 + rng.normal(0, 190); r = 34 + 16 * R(); k = i / 30; h, s = (.965, .55) if R() < .6 else (.03, .30); x, y = np.clip(x, 60, 700), np.clip(y, 60, 700)
            for j in range(16): q = 1 - j / 16; a = j * 2.4 + i; d.polygon(blob(x + np.cos(a) * r * q * .5, y + np.sin(a) * r * q * .5, a, r * (.35 + .55 * q), r * .95, .7), fill=hsv(h, s + .25 * (1 - q), (.60 + .40 * k) * (.72 + .28 * q)) + (255,))
    leafball('rose0', 380, 380, 300, 74, 44, .27, .48, .36, extra=roses); leafball('rose1', 380, 380, 260, 74, 44, .25, .48, .40, extra=roses)
    for n in range(2):  # clipped conifer: fans of scale leaf, denser at the top
        im, d = new(360, 460)
        for i in range(520):
            k = i / 520; x = 360 + rng.normal(0, 150); y = 900 - 840 * R(); a = -1.57 + (x - 360) / 400 + rng.normal(0, .5); v = .12 + .22 * k; L = 70 + 40 * R(); q = np.clip(x, 40, 680)
            for m in range(7): b = a + (m - 3) * .22; P = (q + np.cos(b) * L, y + np.sin(b) * L); d.line([(q, y), P], fill=hsv(.29 + .02 * R(), .46, v * (.8 + .5 * R())) + (255,), width=9)
        A.add(f'conifer{n}', down(im))
    for n in range(2):  # reeds and long dead grass that stands in the water
        im, d = new(300, 420)
        for i in range(150): x = 300 + rng.normal(0, 95); l = 300 + 460 * R(); b = rng.normal(0, .16) + (x - 300) / 900; P = [(x, 838), (x + b * l * .4, 838 - l * .5), (x + b * l * 1.3, 838 - l)]; c = hsv(.14 + .1 * R(), .30 + .15 * R(), .30 + .34 * R() * (i / 150 + .4)); d.line(P[:2], fill=c + (255,), width=9); d.line(P[1:], fill=c + (255,), width=5)
        if n: [d.rounded_rectangle([x - 9, y, x + 9, y + 84], 9, fill=(92, 62, 40, 255)) for x, y in ((250, 90), (330, 40), (380, 150))]
        A.add(f'reed{n}', down(im))
    for n, m in ((0, 420), (1, 200)):  # petals lying on water
        im, d = new(420, 420); f = u(noise(840, 840, 1.6))
        for i in range(m * 9):
            x, y = R(2) * 820 + 10
            if f[int(y), int(x)] < (.45 if n == 0 else .68) or np.hypot(x - 420, y - 420) > 330 + 90 * f[int(x), int(y)]: continue
            d.polygon(blob(x, y, R() * TAU, 22 + 9 * R(), 19, .75), fill=hsv(.955, .06 + .14 * R(), .78 + .2 * R()) + (255,))
        A.add(f'raft{n}', down(im))
    A.pack(); im = A.im; a = np.asarray(im).copy(); a[..., 3] = np.where(a[..., 3] > 120, 255, a[..., 3]); dil(Image.fromarray(a, 'RGBA')).save(f'{OUT}/sb_leaves.webp', quality=78, alpha_quality=70, method=6); put('leaves', A.rects); print('leaves', os.path.getsize(f'{OUT}/sb_leaves.webp') // 1024, 'KB')
# ---- cards
def rough(im, k=.25, lo=2, beta=1.3):  # paint that did not take everywhere
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; a[..., 3] *= 1 - k * ss(.5, .9, u(noise(h, w, beta, lo))); return Image.fromarray(a.astype(np.uint8), 'RGBA')
def dirt(im, k=.35, run=True):
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; n = u(noise(h, w, 1.5)) * .6 + u(noise(h, w, 1.1, 2, ax=1, ay=.08)) * .4; m = (ss(.45, 1, n) * k)[..., None]; a[..., :3] = a[..., :3] * (1 - m) + np.array([84, 76, 58]) * m; return Image.fromarray(a.astype(np.uint8), 'RGBA')
def hand(d, xy, s, size, col, w='Bold', jit=.05, sp=.02):  # hand painted capitals, centred on xy
    f = F(w, size); T = sum(f.getlength(c) + size * sp for c in s); x = xy[0] - T / 2; im = d._image
    for c in s:
        L = f.getlength(c); q = Image.new('RGBA', (int(L + size), int(size * 1.8)), col + (0,)); ImageDraw.Draw(q).text((size * .5, size * .9), c, font=f, fill=col + (255,), anchor='lm'); q = q.rotate(rng.normal(0, 90 * jit), resample=Image.BICUBIC); im.alpha_composite(q, (max(0, int(x - size * .5)), max(0, int(xy[1] - size * .9 + rng.normal(0, size * jit))))); x += L + size * sp
def brush(d, P, w, col, a=255):
    for p, q in zip(P[:-1], P[1:]): d.line([p, q], fill=col + (a,), width=w); d.ellipse([q[0] - w / 2, q[1] - w / 2, q[0] + w / 2, q[1] + w / 2], fill=col + (a,))
def chalkify(im, k=.62):
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; g = u(noise(h, w, .5, 12)); g2 = u(noise(h, w, 1.5)); a[..., 3] *= ss(.18, .62, g * .7 + g2 * .4) * k * 1.5; a[..., 3] = np.clip(a[..., 3], 0, 235); return Image.fromarray(a.astype(np.uint8), 'RGBA')
def cards():
    A = Atlas(2048, 2048, 'RGBA', (90, 84, 74, 0)); op = lambda w, h, c: (lambda im: (im, ImageDraw.Draw(im)))(Image.new('RGBA', (w, h), c + (255,))); cl = lambda w, h: (lambda im: (im, ImageDraw.Draw(im)))(Image.new('RGBA', (w, h), (0, 0, 0, 0)))
    def bevel(d, x0, y0, x1, y1, c, w=5): s = lambda k: tuple(int(min(255, q * k)) for q in c); d.rectangle([x0, y0, x1, y1], fill=c); [d.line(l, fill=s(k), width=w) for l, k in (([x0, y0, x1, y0], .55), ([x0, y0, x0, y1], .7), ([x0, y1, x1, y1], 1.2), ([x1, y0, x1, y1], 1.1))]
    for i, (c, st) in enumerate([((206, 204, 196), 0), ((206, 204, 196), 1), ((206, 204, 196), 2)]):  # front doors, painted white here and tinted by the house
        im, d = op(200, 420, c); m = tuple(int(q * .95) for q in c)
        if st == 0: [bevel(d, x, y, x + 72, y + h, m) for x in (20, 108) for y, h in ((24, 78), (122, 130), (276, 124))]
        if st == 1: bevel(d, 24, 24, 176, 190, (46, 54, 58), 6); [d.line(l, fill=c, width=7) for l in ([100, 24, 100, 190], [24, 107, 176, 107])]; [bevel(d, x, 216, x + 68, 396, m) for x in (22, 110)]
        if st == 2: [d.line([0, y, 200, y], fill=(130, 128, 122), width=3) for y in range(0, 420, 60)]; bevel(d, 130, 40, 164, 380, (46, 54, 58), 5)
        d.ellipse([14 if st != 2 else 24, 212, 32 if st != 2 else 42, 230], fill=(150, 130, 84)); A.add(f'door{i}', dirt(im, .3))
    im, d = op(420, 340, (212, 211, 204)); [bevel(d, 10 + x * 102, 8 + y * 82, 104 + x * 102, 80 + y * 82, (202, 201, 195), 4) for x in range(4) for y in range(4)]; A.add('garage', dirt(im, .4))
    im, d = op(256, 400, (20, 28, 44)); [d.rectangle([3 + x * 63, 3 + y * 66, 62 + x * 63, 65 + y * 66], fill=(int(22 + 8 * R()), int(34 + 8 * R()), int(58 + 12 * R()))) for x in range(4) for y in range(6)]; [d.line([0, y, 256, y], fill=(96, 104, 116), width=1) for y in range(0, 400, 11)]; d.rectangle([0, 0, 255, 399], outline=(170, 174, 176), width=7); A.add('solar', dirt(im, .25))
    # signs
    im, d = op(900, 420, (44, 78, 66)); d.rectangle([14, 14, 885, 405], outline=(228, 222, 204), width=5); text(d, (450, 96), 'WELCOME TO', F('Medium', 44), (228, 222, 204), track=8); text(d, (450, 194), 'Alder Reach', F('Bold', 128), (244, 240, 226)); text(d, (450, 300), 'A GOOD PLACE TO GROW', F('Medium', 40), (228, 222, 204), track=7); text(d, (450, 360), 'Please drive slowly. We play here.', F('Medium', 32), (206, 206, 186)); A.add('welcome', dirt(im, .55))
    im, d = op(980, 130, (236, 232, 220)); text(d, (490, 66), 'ALDER REACH SCHOOL', fit('ALDER REACH SCHOOL', 900, 84, 'Bold', .06)[0], (38, 72, 62), track=5); A.add('school', dirt(im, .4))
    im, d = op(1100, 300, (226, 220, 206)); a = np.asarray(im).astype(float); fold = noise(300, 1100, 2., 1, ax=1, ay=.3); a[..., :3] *= (1 + .05 * fold)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
    hand(q, (550, 108), 'YOU ARE NOT ALONE', 90, (40, 74, 100), 'Black', .035, .03); hand(q, (550, 226), 'dry beds. soup at six. come in.', 58, (150, 62, 44), 'Bold', .03, .03); im.alpha_composite(rough(lay, .5)); A.add('banner', dirt(im, .3))
    def board(name, w, h, lines, bg=(150, 124, 90), col=(238, 234, 222)):
        im, d = op(w, h, bg); g = noise(h, w, 1.2, 2, ax=.08, ay=1); a = np.asarray(im).astype(float); a[..., :3] *= (1 + .10 * g)[..., None]; im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA'); lay = Image.new('RGBA', im.size, (0, 0, 0, 0)); q = ImageDraw.Draw(lay)
        for t, y, z in lines: hand(q, (w / 2, y), t, z, col, 'Black', .05)
        im.alpha_composite(rough(lay, .55)); A.add(name, dirt(im, .3))
    board('b_school', 420, 150, [('GONE TO SCHOOL', 50, 42), ('COME WITH US  >', 106, 42)]); board('b_dog', 300, 150, [('BISCUIT', 48, 56), ('back soon, good boy', 108, 24)], (128, 60, 48)); board('b_safe', 300, 150, [('4 SAFE', 48, 58), ('1 LOOKING', 108, 42)], (188, 180, 160), (46, 66, 80)); board('b_boat', 300, 100, [('TAKE IT. ROW.', 50, 36)], (88, 116, 122))
    im, d = op(300, 420, (232, 234, 232)); d.rectangle([0, 0, 300, 74], fill=(206, 40, 26)); text(d, (150, 38), 'NOTICE', F('Black', 46), (255, 246, 240)); [text(d, (150, 120 + i * 40), t, F('Bold', 28), (40, 42, 46)) for i, t in enumerate(['THIS STREET', 'IS IN CARE', '', 'STAY INDOORS', 'HELP WILL COME', 'TO YOU'])]; eye(d, 150, 372, 30, (206, 40, 26)); A.add('notice', dirt(im, .4))
    for i in range(20):
        im, d = op(72, 72, (36, 44, 50)); text(d, (36, 37), str(i * 2 + 1 if i < 10 else (i - 9) * 2), F('Bold', 44), (240, 236, 224)); A.add(f'n{i}', im)
    im, d = op(420, 300, (150, 116, 78)); d.rectangle([0, 0, 419, 299], outline=(96, 70, 46), width=12)  # the missing board: faces that are only shapes
    for i in range(15):
        w, h = 58, 76; p = Image.new('RGBA', (w, h), (240, 236, 226, 255)); q = ImageDraw.Draw(p); bg = hsv(R(), .18, .7); q.rectangle([5, 5, w - 5, h - 20], fill=bg); sk = hsv(.06, .3 + .3 * R(), .4 + .5 * R()); q.ellipse([w / 2 - 11, 13, w / 2 + 11, 40], fill=sk); q.pieslice([w / 2 - 20, 38, w / 2 + 20, 78], 180, 360, fill=hsv(R(), .4, .5)); q.chord([w / 2 - 13, 9, w / 2 + 13, 36], 180, 360, fill=hsv(.07, .5, .1 + .4 * R())); q.rectangle([5, h - 20, w - 5, h - 5], fill=(240, 236, 226)); q.line([11, h - 12, w - 12 - rng.integers(0, 16), h - 12], fill=(60, 60, 70), width=2); p = p.rotate(rng.normal(0, 6), expand=True, resample=Image.BICUBIC); im.alpha_composite(p, (18 + (i % 5) * 79, 18 + (i // 5) * 90))
    A.add('missing', im)
    # children's pictures
    for n in range(4):
        im, d = op(170, 220, (240, 236, 224)); C_ = lambda: hsv(R(), .7, .8)
        if n == 0: d.rectangle([40, 110, 130, 190], fill=(90, 140, 200)); d.polygon([(30, 110), (85, 60), (140, 110)], fill=(200, 80, 60)); d.rectangle([75, 145, 100, 190], fill=(120, 80, 50)); d.ellipse([120, 14, 156, 50], fill=(250, 200, 60)); [brush(d, [(10, y), (60, y - 5), (110, y + 4), (160, y - 3)], 6, (70, 130, 210)) for y in (194, 206)]
        if n == 1:
            for i, x in enumerate((36, 74, 112, 140)): s = (1, .9, .6, .45)[i]; c = C_(); d.ellipse([x - 13 * s, 110 - 60 * s, x + 13 * s, 110 - 34 * s], outline=c, width=4); brush(d, [(x, 110 - 34 * s), (x, 130)], 5, c); [brush(d, [(x, 130), (x + e * 12 * s, 130 + 40 * s)], 5, c) for e in (-1, 1)]; brush(d, [(x - 18 * s, 100), (x + 18 * s, 100)], 5, c)
            text(d, (85, 200), 'US', F('Bold', 26), (60, 60, 80))
        if n == 2: d.rounded_rectangle([50, 70, 120, 120], 14, outline=(60, 60, 60), width=6, fill=(250, 210, 60)); d.ellipse([72, 84, 98, 110], fill=(40, 150, 90)); [brush(d, [(x, 120), (x + (x - 85) * .5, 176)], 6, (60, 60, 60)) for x in (58, 78, 94, 112)]; text(d, (85, 32), 'BUTTON', F('Bold', 26), (200, 90, 40))
        if n == 3: d.ellipse([50, 50, 120, 120], fill=(110, 70, 36)); [d.polygon(blob(85 + np.cos(a) * 34, 85 + np.sin(a) * 34, a, 46, 26), fill=(246, 190, 40)) for a in np.arange(14) * TAU / 14]; brush(d, [(85, 150), (85, 214)], 8, (70, 140, 60))
        A.add(f'kid{n}', im)
    # washing, front faces
    def cloth(name, w, h, c, shape=None, draw=None):
        im, d = cl(w, h); shape(d, c) if shape else d.rectangle([4, 4, w - 5, h - 5], fill=c + (255,)); draw and draw(d); a = np.asarray(im).astype(float); a[..., :3] *= (1 + .07 * noise(h, w, 2., 1, ax=1, ay=.25))[..., None]; A.add(name, dil(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')))
    cloth('sheet', 420, 330, (232, 230, 224), draw=lambda d: [d.line([4, y, 416, y], fill=(170, 190, 206, 255), width=6) for y in (28, 44, 300)])
    cloth('towel', 190, 270, (222, 178, 96), draw=lambda d: [d.rectangle([4, y, 185, y + 14], fill=(244, 238, 222, 255)) for y in (30, 60, 220)])
    tee = lambda w, h: (lambda d, c: d.polygon([(w * .28, 4), (w * .4, h * .07), (w * .6, h * .07), (w * .72, 4), (w - 4, h * .24), (w * .86, h * .38), (w * .76, h * .32), (w * .77, h - 5), (w * .23, h - 5), (w * .24, h * .32), (w * .14, h * .38), (4, h * .24)], fill=c + (255,)))
    cloth('shirt', 230, 250, (120, 158, 180), tee(230, 250)); cloth('tiny', 130, 140, (232, 206, 96), tee(130, 140), lambda d: d.ellipse([48, 54, 82, 88], fill=(190, 80, 60, 255))); cloth('dress', 200, 320, (196, 104, 92), lambda d, c: d.polygon([(70, 4), (90, 30), (110, 30), (130, 4), (142, 90), (194, 312), (6, 312), (58, 90)], fill=c + (255,)), lambda d: [d.ellipse([x, y, x + 9, y + 9], fill=(244, 230, 214, 255)) for x, y in [(rng.integers(66, 126), rng.integers(60, 300)) for _ in range(26)]])
    cloth('jeans', 170, 330, (66, 84, 110), lambda d, c: d.polygon([(24, 4), (146, 4), (160, 324), (98, 324), (85, 110), (72, 324), (10, 324)], fill=c + (255,)))
    # chalk and stains: these lie on the ground or on walls
    im, d = cl(260, 620); W_ = (240, 236, 226); n = 1
    for i, y in enumerate(range(560, 60, -72)):
        two = i in (2, 5); xs = (70, 190) if two else (130,)
        for x in xs: x += rng.normal(0, 3); brush(d, [(x - 58, y - 33), (x + 57, y - 35), (x + 59, y + 33), (x - 57, y + 35), (x - 58, y - 33)], 7, W_); hand(d, (x, y + 4), str(n), 44, [(240, 236, 226), (240, 170, 190), (150, 200, 235), (244, 214, 110)][n % 4], 'Bold', .06); n += 1
    A.add('hop', chalkify(im))
    im, d = cl(420, 300); brush(d, [(210 + np.cos(a) * 56, 150 + np.sin(a) * 56) for a in np.linspace(0, 6.4, 24)], 8, (244, 214, 110)); [brush(d, [(210 + np.cos(a) * 74, 150 + np.sin(a) * 74), (210 + np.cos(a) * 112, 150 + np.sin(a) * 112)], 8, (244, 214, 110)) for a in np.arange(11) * TAU / 11]; brush(d, [(188, 158), (200, 172), (218, 174), (234, 158)], 6, (244, 214, 110)); hand(d, (76, 56), 'MIA', 48, (240, 170, 190)); hand(d, (356, 250), 'TOM', 48, (150, 200, 235)); A.add('sun', chalkify(im))
    im, d = cl(560, 150); hand(d, (280, 78), 'STILL HERE', 88, (234, 230, 218), 'Black', .04); A.add('still', chalkify(im, .7))
    y, x = np.mgrid[:220, :220].astype(float); r = np.hypot(x - 110, y - 110); g = (np.sin(x * .45) > 0) ^ (np.sin(y * .45) > 0); a = ss(104, 100, r) * .95; A.add('manhole', rgba(np.where(((r > 88) & (r < 94))[..., None], .05, np.where(g[..., None], .17, .11)) * np.ones(3), a))
    y, x = np.mgrid[:256, :512].astype(float); n_ = u(noise(256, 512, 1.2, 2, ax=1., ay=.10)); A.add('runs', rgba((.13, .12, .08), ss(.35, .95, n_) * ss(1, .1, y / 256) * .62))
    y, x = np.mgrid[:300, :300].astype(float); n_ = u(noise(300, 300, 1.5)); a = ss(1., .35, np.hypot(x - 150, y - 150) / 150 + (n_ - .5) * .9); g = u(noise(300, 300, .6, 10)); A.add('moss', rgba(np.stack([.17 + .12 * g, .21 + .14 * g, .06 + .05 * g], -1), a * ss(.2, .5, g * .6 + n_ * .5)))
    im, d = cl(300, 300); 
    for i in range(420): t, r = R() * TAU, abs(rng.normal(0, .42)) * 150; d.polygon(blob(150 + np.cos(t) * r, 150 + np.sin(t) * r, R() * TAU, 11, 9, .75), fill=hsv(.955, .08 + .12 * R(), .72 + .25 * R()) + (255,))
    A.add('petals', dil(im))
    # small prints: gift wrap, book, newspaper, crate, clock, tape, life ring
    im, d = op(128, 128, (92, 150, 170)); [d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(244, 220, 120)) for x in range(16, 128, 32) for y in range(16, 128, 32)]; A.add('wrap', im)
    im, d = op(200, 260, (226, 222, 208)); text(d, (100, 28), 'The Reach', F('Bold', 30), (30, 30, 34)); text(d, (100, 66), 'WHERE DID', F('Black', 27), (30, 30, 34)); text(d, (100, 94), 'THEY GO?', F('Black', 27), (30, 30, 34)); [d.line([14 + c * 60, y, 64 + c * 60 - rng.integers(0, 12), y], fill=(110, 108, 104), width=3) for c in range(3) for y in range(124, 248, 9)]; A.add('paper', dirt(im, .4))
    im, d = op(180, 180, (234, 230, 218)); d.ellipse([6, 6, 174, 174], fill=(244, 242, 234), outline=(50, 52, 54), width=8); [d.line([90 + np.cos(a) * 62, 90 + np.sin(a) * 62, 90 + np.cos(a) * 74, 90 + np.sin(a) * 74], fill=(40, 40, 44), width=6) for a in np.arange(12) * TAU / 12]; d.line([90, 90, 90 + 40 * np.cos(.10), 90 + 40 * np.sin(.10)], fill=(30, 30, 34), width=8); d.line([90, 90, 90 + 60 * np.cos(.18), 90 + 60 * np.sin(.18)], fill=(30, 30, 34), width=5); A.add('clock', im)
    for n, c in dict(red=(176, 60, 48), yellow=(226, 178, 66), blue=(84, 128, 156), white=(232, 230, 222), dark=(44, 46, 48), green=(80, 112, 84), pink=(214, 150, 160), rust=(120, 72, 46), card=(172, 134, 92), silver=(150, 154, 156)).items(): A.add('c_' + n, Image.new('RGBA', (28, 28), c + (255,)))
    A.pack(); A.im.save(f'{OUT}/sb_cards.webp', quality=80, alpha_quality=75, method=6); put('cards', A.rects); print('cards', os.path.getsize(f'{OUT}/sb_cards.webp') // 1024, 'KB')
def pane():  # 4 x 2 cells: what hangs right behind the glass. alpha = how much of the room it hides
    W, H = 1024, 512; im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); C = 256; yy, xx = np.mgrid[:C, :C].astype(float) / C
    def curtain(x0, x1, col, k=1.): 
        t = np.clip((xx - x0) / (x1 - x0), 0, 1); m = ((xx > x0) & (xx < x1)).astype(float); w = .72 + .28 * np.sin(t * 38 + np.sin(yy * 3) * .6) * (.5 + .5 * yy); o = np.zeros((C, C, 4)); o[..., :3] = np.array(col) * w[..., None]; o[..., 3] = m * k; return o
    def over(a, b): k = b[..., 3:]; o = a * (1 - k) + b * k; o[..., 3] = np.maximum(a[..., 3], b[..., 3]); return o
    z = np.zeros((C, C, 4)); cells = []
    lace = curtain(0, 1, (.62, .62, .58), .72); lace[..., 3] *= np.where(yy > .62 + .02 * np.sin(xx * 60), 0, 1)
    cells += [over(over(z, curtain(-.02, .24, (.60, .54, .46))), curtain(.78, 1.02, (.60, .54, .46))), over(z, lace), over(over(z, curtain(-.02, .52, (.42, .48, .46))), curtain(.50, 1.02, (.42, .48, .46))), z]
    bl = np.zeros((C, C, 4)); s = (yy * 22) % 1; bl[..., :3] = (.58 * (.55 + .5 * s))[..., None] * np.array([1, .98, .92]); bl[..., 3] = np.where((yy < .72) & (s > .12), 1, 0); cells.append(bl)
    bo = np.zeros((C, C, 4)); g = noise(C, C, 1.2, 2, ax=.1, ay=1)
    for y0, t in ((.02, .03), (.26, -.05), (.50, .02), (.74, -.03)): m = np.abs(yy - y0 - .1 + (xx - .5) * t) < .105; bo[m, :3] = np.array([.36, .28, .19]) * (1 + .14 * g[m])[:, None]; bo[m, 3] = 1
    cells.append(bo)
    p = Image.new('RGBA', (C * 2, C * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(p); [(d.polygon([(x - 34, 512), (x + 34, 512), (x + 42, 440), (x - 42, 440)], fill=(120, 74, 52, 255)), [d.polygon(blob(x, 444, -1.57 + rng.normal(0, .6), 70 + 90 * R(), 24), fill=hsv(.22 + .05 * R(), .45, .22 + .16 * R()) + (255,)) for _ in range(26)]) for x in (90, 250, 410)]; pl = np.asarray(p.resize((C, C), Image.LANCZOS)).astype(float) / 255; cells.append(over(over(z, curtain(-.02, .16, (.56, .42, .40))), pl))
    p = Image.new('RGBA', (C, C), (0, 0, 0, 0)); d = ImageDraw.Draw(p); [p.alpha_composite(Image.new('RGBA', (52, 66), (222, 216, 200, 255)).rotate(a, expand=True), (x, y)) for x, y, a in ((26, 130, 6), (92, 150, -5), (164, 126, 3))]; d.ellipse([40, 146, 66, 172], fill=(226, 160, 50)); d.line([98, 190, 136, 168], fill=(80, 130, 190), width=6); d.rectangle([178, 146, 202, 170], fill=(180, 70, 60)); cells.append(over(z, np.asarray(p).astype(float) / 255))
    for i, c in enumerate(cells): im.paste(Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8), 'RGBA'), (i % 4 * C, i // 4 * C))
    im.save(f'{OUT}/sb_pane.webp', quality=80, method=6, exact=True); print('pane', os.path.getsize(f'{OUT}/sb_pane.webp') // 1024, 'KB')
if __name__ == '__main__':
    for f in (leaves, cards, pane):
        if len(sys.argv) < 2 or f.__name__ in sys.argv: f()
