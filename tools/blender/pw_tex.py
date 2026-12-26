# Pictures for chapter 14: pw_leaf (lime, flowers, fern, grass, house plants, fallen leaves; alpha), pw_cards (paper, print, labels; alpha), pw_far (what lies beyond the ends of the street; alpha). /opt/bl/v/bin/python tools/blender/pw_tex.py [proof folder]
import numpy as np, json, os, sys, math; from PIL import Image, ImageDraw, ImageFilter, ImageFont
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures/'); r = np.random.default_rng(14); FD = '/usr/share/fonts/opentype/'
F = lambda n, s: ImageFont.truetype({'s': FD + 'inter/InterDisplay-Bold.otf', 'm': FD + 'inter/InterDisplay-Medium.otf', 'l': FD + 'inter/Inter-Light.otf', 'x': FD + 'inter/Inter-ExtraBold.otf', 'r': FD + 'urw-base35/P052-Roman.otf', 'i': FD + 'urw-base35/P052-Italic.otf', 'b': FD + 'urw-base35/P052-Bold.otf', 'z': FD + 'urw-base35/Z003-MediumItalic.otf', 'g': FD + 'urw-base35/URWGothic-Demi.otf', 'gl': FD + 'urw-base35/URWGothic-Book.otf', 'c': FD + 'urw-base35/C059-Bold.otf'}[n], int(s))
class Atlas:
    def __init__(s, S, base): s.S = S; s.im = Image.new('RGBA', (S, S), (*base, 0)); s.R = {}; s.x = s.y = s.h = 0; s.Q = []
    def put(s, n, im): s.Q.append((n, im))
    def set(s, n, im):  # shelves
        w, h = im.size
        if s.x + w > s.S: s.x = 0; s.y += s.h + 4; s.h = 0
        assert s.y + h <= s.S, (n, s.y, h); s.im.paste(im, (s.x, s.y)); s.R[n] = [round((s.x + 1.5) / s.S, 5), round(1 - (s.y + h - 1.5) / s.S, 5), round((s.x + w - 1.5) / s.S, 5), round(1 - (s.y + 1.5) / s.S, 5)]; s.x += w + 4; s.h = max(s.h, h)
    def save(s, n, q=88):
        [s.set(*e) for e in sorted(s.Q, key=lambda e: (-e[1].size[1], -e[1].size[0]))]; print(n, 'used to', s.y + s.h, 'of', s.S)
        a = np.asarray(s.im).copy(); m = a[..., 3] > 8; small = Image.fromarray((a[..., :3] * m[..., None]).astype('u1')); ms = Image.fromarray((m * 255).astype('u1')); out = a[..., :3].astype(float); need = ~m
        for k in (2, 5, 12): c = np.asarray(small.filter(ImageFilter.BoxBlur(k)), float); w = np.asarray(ms.filter(ImageFilter.BoxBlur(k)), float) / 255; g = need & (w > .02); out[g] = c[g] / w[g][:, None]; need &= ~g
        a[..., :3] = np.clip(out, 0, 255); Image.fromarray(a).save(T + n + '.webp', quality=q, exact=True); json.dump(s.R, open(T + n + '.json', 'w')); len(sys.argv) > 1 and Image.alpha_composite(Image.new('RGBA', s.im.size, (120, 130, 150, 255)), Image.fromarray(a)).convert('RGB').save(f'{sys.argv[1]}/{n}.jpg')
def lay(w, h, fn, k=2, bg=(0, 0, 0, 0)): im = Image.new('RGBA', (w * k, h * k), bg); fn(ImageDraw.Draw(im), w * k, h * k); return im.resize((w, h), 1)
def text(d, x, y, s, f, c, a='mm'): d.text((x, y), s, font=f, fill=c, anchor=a)
def fit(s, n, w, h): 
    z = h
    while F(n, z).getlength(s) > w: z *= .96
    return F(n, z)
mixc = lambda a, b, t: tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))
# ================ leaves
A = Atlas(2048, (70, 90, 40))
def leaf(im, x, y, a, L, W, col, shape='heart', vein=.75, back=.0):  # one leaf with its midrib, side veins, a lighter half
    d = ImageDraw.Draw(im); t = np.linspace(0, 1, 15); ca, sa = math.cos(a), math.sin(a); bend = r.normal(0, .12)
    if shape == 'heart': w = W * (np.sin(np.pi * np.clip(t, 0, 1) ** .62) ** .8) * (1 - .15 * t); w[0] = W * .12
    elif shape == 'lance': w = W * np.sin(np.pi * t ** .8)
    else: w = W * np.sqrt(np.clip(np.sin(np.pi * t), 0, 1))
    P = lambda u, v: (x + (u * L) * ca - (v + bend * L * u * u) * sa, y + (u * L) * sa + (v + bend * L * u * u) * ca); lit = r.uniform(.78, 1.2); c0 = tuple(int(min(255, q * lit)) for q in col); c1 = tuple(int(min(255, q * lit * 1.16)) for q in col)
    j = 1 + (.07 * (np.arange(15) % 2) if shape == 'heart' else 0); lo_, hi_ = [P(u, -v) for u, v in zip(t, w * j)], [P(u, v) for u, v in zip(t, w * j)]; mid = [P(u, 0) for u in t]
    d.polygon(lo_ + mid[::-1], fill=(*c0, 255)); d.polygon(hi_ + mid[::-1], fill=(*c1, 255)); vc = (*mixc(c1, (225, 230, 150), .42), 255); d.line(mid, fill=vc, width=max(1, int(L * .022)))
    if L > 26:
        for u in np.arange(.14, .85, .15):
            for s in (-1, 1): q = float(np.interp(min(1, u + .16), t, w)); d.line([P(u, 0), P(min(1, u + .16), s * q * .86)], fill=(*mixc(c1, vc[:3], vein * .6), 255), width=max(1, int(L * .010)))
def spray(w, h, n, cols, L=(46, 74), shape='heart', ratio=.42, twigs=5, spread=1., droop=.5, k=2):
    im = Image.new('RGBA', (w * k, h * k), (*mixc(cols[0], (0, 0, 0), .2), 0)); d = ImageDraw.Draw(im); W, H = w * k, h * k; root = (W * .5, H * .97); pts = []
    for i in range(twigs):
        a = -np.pi / 2 + (i - (twigs - 1) / 2) / max(1, twigs - 1) * 1.9 * spread + r.normal(0, .08); x, y = root; p = [(x, y)]
        for s in range(14): a += r.normal(0, .07) + droop * .035 * np.cos(a); x += np.cos(a) * H * .058; y += np.sin(a) * H * .058; p.append((x, y)); s > 1 and pts.append((x, y, a, s))
        d.line(p, fill=(74, 58, 38, 255), width=int(2.2 * k), joint='curve')
    for i_, i in enumerate(r.permutation(n)): x, y, a, s = pts[int(r.integers(len(pts)))]; l = r.uniform(*L) * k; b = a + r.choice([-1, 1]) * r.uniform(.35, 1.3); x2, y2 = x + math.cos(b) * l * .1, y + math.sin(b) * l * .1; m = l * 1.02; x2 = min(max(x2, m * .7), W - m * .7); y2 = min(max(y2, m * .7), H - m * .5); leaf(im, x2, y2, b, l, l * ratio, mixc((14, 26, 10), cols[int(r.integers(len(cols)))], .45 + .55 * min(1, i_ / n * 1.5)), shape)
    return im.resize((w, h), 1)
LIME = [(96, 124, 44), (112, 138, 50), (82, 112, 42), (132, 148, 54), (150, 156, 58), (170, 160, 60)]
for i in range(4): A.put(f'lime{i}', spray(500, 500, 330 + 40 * i, LIME, (25, 42), droop=(.4, .8, .1, .6)[i], twigs=11, spread=1.25))
def flowers(w, h, fn, stems, leafc, n, k=2):
    im = Image.new('RGBA', (w * k, h * k), (70, 90, 50, 0)); d = ImageDraw.Draw(im); W, H = w * k, h * k; heads = []
    for i in range(stems): x0 = W * (.5 + r.normal(0, .13)); x1 = W * r.uniform(.12, .88); y1 = H * r.uniform(.10, .52); q = [(x0 + (x1 - x0) * u ** 1.4, H * .98 + (y1 - H * .98) * u) for u in np.linspace(0, 1, 9)]; d.line(q, fill=(70, 96, 44, 255), width=int(2.4 * k)); heads.append((x1, y1)); [leaf(im, *q[int(r.integers(1, 8))], r.uniform(-2.9, -.2), r.uniform(28, 60) * k, r.uniform(7, 14) * k, leafc[int(r.integers(len(leafc)))], 'lance') for _ in range(n)]
    for x, y in sorted(heads, key=lambda p: p[1]): fn(im, x, y, k)
    return im.resize((w, h), 1)
def daisy(cols, eye, R, petals, wide=.24, rows=1):
    def f(im, x, y, k):
        c = cols[int(r.integers(len(cols)))]; Rr = r.uniform(.8, 1.15) * R * k; sq = r.uniform(.6, 1.)
        for q in range(rows):
            m = Rr * (1 - .24 * q); a0 = r.uniform(0, 6)
            for j in range(petals): a = a0 + j * 6.283 / petals; d = ImageDraw.Draw(im); L = m * r.uniform(.88, 1.05); e = np.array([math.cos(a), math.sin(a) * sq]); s = np.array([-math.sin(a), math.cos(a) * sq]); P = [np.array((x, y)) + e * L * u + s * m * wide * v for u, v in ((.1, -.25), (.55, -1), (.9, -.7), (1, 0), (.9, .7), (.55, 1), (.1, .25))]; cc = mixc(c, (255, 255, 255), r.uniform(0, .20)) if q == 0 else mixc(c, (30, 0, 20), .10 * q); d.polygon([tuple(p) for p in P], fill=(*cc, 255)); d.line([tuple(P[0] * .5 + P[6] * .5), tuple(P[3])], fill=(*mixc(cc, (60, 10, 20), .22), 255), width=max(1, k // 2))
        if eye: e = R * k * .27; ImageDraw.Draw(im).ellipse([x - e, y - e * sq, x + e, y + e * sq], fill=(*eye, 255)); ImageDraw.Draw(im).ellipse([x - e * .5, y - e * .7 * sq, x + e * .5, y + e * .2 * sq], fill=(*mixc(eye, (255, 220, 150), .25), 255))
    return f
def spike(cols):
    def f(im, x, y, k):
        c = cols[int(r.integers(len(cols)))]; d = ImageDraw.Draw(im)
        for j in range(26): u = j / 26; q = (9 - 5 * u) * k; px, py = x + r.normal(0, 1) * 6 * k * (1 - .7 * u), y + (1 - u) * 86 * k - 40 * k; d.ellipse([px - q * .7, py - q * .6, px + q * .7, py + q * .6], fill=(*mixc(c, (255, 255, 255), r.uniform(0, .3)), 255))
    return f
GRN = [(70, 100, 44), (88, 118, 52), (60, 92, 46)]
A.put('fl_dahlia', flowers(400, 420, daisy([(208, 62, 48), (226, 112, 56), (232, 150, 96), (196, 48, 84)], None, 40, 15, .20, 4), 9, GRN, 5)); A.put('fl_susan', flowers(400, 420, daisy([(236, 178, 40), (242, 194, 62)], (62, 36, 24), 30, 13), 15, GRN, 4)); A.put('fl_aster', flowers(400, 420, daisy([(134, 108, 196), (160, 132, 212), (112, 96, 190)], (232, 190, 70), 21, 20, .13), 26, GRN, 3)); A.put('fl_cosmos', flowers(400, 420, daisy([(240, 236, 232), (232, 158, 190), (214, 92, 146)], (236, 190, 60), 31, 8, .40), 14, GRN, 5)); A.put('fl_salvia', flowers(400, 420, spike([(92, 78, 178), (116, 96, 200)]), 15, GRN, 4))
def fern(w, h, k=2):
    im = Image.new('RGBA', (w * k, h * k), (58, 88, 40, 0)); W, H = w * k, h * k
    for i in range(9):
        a = -np.pi / 2 + (i - 4) * .30 + r.normal(0, .06); x, y = W / 2, H * .96; c = [(66, 104, 44), (82, 120, 52), (54, 90, 42)][i % 3]
        for s in range(30): a += (.018 + .03 * (s / 30)) * np.sign(i - 4 + .01) * (1 if i != 4 else .3); st = H * .030; x += np.cos(a) * st; y += np.sin(a) * st; l = H * .115 * math.sin(math.pi * min(1, (s + 3) / 33)) ** .8; [leaf(im, x, y, a + q * 1.25, l, l * .17, c, 'lance') for q in (-1, 1)]
    return im.resize((w, h), 1)
A.put('fern', fern(500, 420)); A.put('fern2', fern(500, 420))
def blades(w, h, n, cols, k=2):
    def f(d, W, H):
        for i in range(n): x = W * r.uniform(.06, .94); hh = H * r.uniform(.45, .97); b = r.normal(0, .16) * W * .5; q = r.uniform(2.2, 4.4) * k; u = np.linspace(0, 1, 8); P = [(x + b * t ** 2, H - hh * t) for t in u]; d.polygon([(p[0] - q * (1 - t), p[1]) for p, t in zip(P, u)] + [(p[0] + q * (1 - t), p[1]) for p, t in list(zip(P, u))[::-1]], fill=(*cols[int(r.integers(len(cols)))], 255))
    im = Image.new('RGBA', (w * k, h * k), (80, 100, 44, 0)); f(ImageDraw.Draw(im), w * k, h * k); return im.resize((w, h), 1)
A.put('grass0', blades(500, 230, 150, [(92, 120, 48), (110, 134, 56), (78, 106, 44), (140, 148, 72)])); A.put('grass1', blades(500, 230, 110, [(100, 126, 50), (120, 140, 60), (150, 152, 82)]))
def ivy(w, h, k=2):
    im = Image.new('RGBA', (w * k, h * k), (56, 82, 44, 0)); d = ImageDraw.Draw(im); W, H = w * k, h * k
    for i in range(9):
        x = W * (.1 + .8 * i / 8) + r.normal(0, 8); y = H * .02; a = np.pi / 2; n = int(r.integers(12, 27)); 
        for s in range(n): a += r.normal(0, .13); a = a * .9 + np.pi / 2 * .1; x2, y2 = x + math.cos(a) * H * .034, y + math.sin(a) * H * .034; d.line([(x, y), (x2, y2)], fill=(72, 66, 40, 255), width=3); x, y = x2, y2; l = r.uniform(26, 44) * k * (1 - .3 * s / n); leaf(im, x, y, a + r.choice([-1, 1]) * r.uniform(.4, 1.2), l, l * .46, [(70, 104, 50), (86, 122, 58), (112, 136, 70)][int(r.integers(3))], 'heart')
    return im.resize((w, h), 1)
A.put('ivy', ivy(400, 420))
A.put('fig', spray(360, 420, 26, [(52, 86, 40), (64, 102, 46), (78, 114, 52)], (78, 120), 'oval', .30, 4, .7, .2)); A.put('olive', spray(360, 420, 150, [(120, 134, 102), (98, 118, 84), (142, 152, 122)], (24, 44), 'lance', .13, 8, 1.1, .5)); A.put('box', spray(360, 360, 360, [(60, 88, 42), (74, 104, 48), (90, 118, 54)], (18, 30), 'oval', .30, 12, 1.5, .1)); A.put('maple', spray(500, 420, 260, [(188, 92, 40), (206, 130, 48), (170, 66, 40), (150, 120, 50)], (22, 38), 'heart', .45, 11, 1.1, .5))
def fallen(w, h, n, k=2):
    im = Image.new('RGBA', (w * k, h * k), (130, 110, 40, 0))
    for i in range(n): x, y = r.uniform(.12, .88, 2); l = r.uniform(12, 21) * k; leaf(im, x * w * k, y * h * k, r.uniform(0, 6.28), l, l * .42, [(196, 164, 58), (170, 138, 48), (142, 130, 52), (150, 98, 42), (206, 182, 84)][int(r.integers(5))])
    return im.resize((w, h), 1)
A.put('fall0', fallen(262, 262, 22, 3)); A.put('fall1', fallen(262, 262, 11, 3)); A.save('pw_leaf', 86)
# ================ print
C = Atlas(2048, (200, 190, 170)); CR, INK = (244, 236, 216), (44, 38, 34)
def sash(d, w, h): d.rectangle([0, 0, w, h], fill=(248, 247, 242)); d.line([(0, h * .06), (w, h * .06)], fill=(206, 170, 90), width=5); d.line([(0, h * .94), (w, h * .94)], fill=(206, 170, 90), width=5); text(d, w / 2, h * .5, 'HAPPY TO HELP', fit('HAPPY TO HELP', 's', w * .9, h * .66), (20, 20, 22))
C.put('sash', lay(1000, 110, sash))
def dest(d, w, h): d.rectangle([0, 0, w, h], fill=(16, 16, 15)); text(d, w * .09, h * .5, '9', F('x', h * .86), (255, 214, 120)); text(d, w * .57, h * .52, 'HARBOR GARDENS', fit('HARBOR GARDENS', 'm', w * .74, h * .6), (255, 214, 120))
C.put('dest', lay(620, 110, dest)); C.put('nine', lay(110, 110, lambda d, w, h: (d.ellipse([4, 4, w - 4, h - 4], fill=(243, 232, 204), outline=(40, 84, 66), width=12), text(d, w / 2, h * .5, '9', F('b', h * .8), (40, 84, 66))))); C.put('white', lay(40, 110, lambda d, w, h: d.rectangle([0, 0, w, h], fill=(255, 255, 255)))); C.put('black', lay(40, 110, lambda d, w, h: d.rectangle([0, 0, w, h], fill=(12, 12, 13)))) 
def lemon(d, w, h):
    d.rounded_rectangle([0, 0, w - 1, h - 1], h * .12, fill=(250, 243, 222)); d.rounded_rectangle([12, 12, w - 13, h - 13], h * .09, outline=(178, 120, 44), width=5); text(d, w / 2, h * .22, "Bibi's", F('z', h * .30), (150, 66, 44)); text(d, w / 2, h * .56, 'LEMON', fit('LEMON', 'g', w * .62, h * .30), (64, 74, 40)); text(d, w / 2, h * .80, 'BAKED THIS MORNING', fit('BAKED THIS MORNING', 'm', w * .62, h * .09), (110, 90, 70)); 
    for s in (-1, 1): x, y = w / 2 + s * w * .40, h * .56; d.ellipse([x - 26, y - 36, x + 26, y + 36], fill=(238, 200, 56)); d.polygon([(x - 8, y - 34), (x + 8, y - 34), (x, y - 50)], fill=(214, 176, 44))
C.put('lemon', lay(360, 240, lemon))
def cert(d, w, h):
    d.rectangle([0, 0, w, h], fill=(246, 240, 222)); d.rectangle([16, 16, w - 17, h - 17], outline=(70, 88, 74), width=6); d.rectangle([28, 28, w - 29, h - 29], outline=(70, 88, 74), width=2); text(d, w / 2, h * .11, 'CITY OF CARROW', F('b', h * .050), INK); text(d, w / 2, h * .17, 'Department of Lifting', F('i', h * .040), INK); text(d, w / 2, h * .27, 'CERTIFICATE OF INSPECTION', fit('CERTIFICATE OF INSPECTION', 'b', w * .84, h * .06), (60, 78, 66))
    for i, (a, b) in enumerate((('Elevator', 'No. 1, Ferrer Building'), ('Rated load', '1,150 kg, fifteen persons'), ('Floors', '1 to 7'), ('Last inspected', '11 May 2065'), ('Next due', '11 November 2065'))): y = h * (.36 + .068 * i); text(d, w * .12, y, a, F('i', h * .034), (110, 100, 86), 'lm'); text(d, w * .44, y, b, F('r', h * .036), INK, 'lm'); d.line([(w * .12, y + h * .024), (w * .88, y + h * .024)], fill=(190, 180, 156), width=2)
    text(d, w * .12, h * .78, 'Inspector', F('i', h * .034), (110, 100, 86), 'lm'); text(d, w * .60, h * .765, 'K. Mercer', F('z', h * .098), (32, 46, 98)); d.line([(w * .40, h * .81), (w * .88, h * .81)], fill=(120, 110, 90), width=2); text(d, w * .64, h * .84, 'K. MERCER', F('s', h * .026), INK); d.ellipse([w * .13, h * .83, w * .13 + h * .10, h * .93], outline=(150, 50, 40), width=7); text(d, w * .13 + h * .05, h * .88, 'CARROW', F('s', h * .017), (150, 50, 40))
C.put('cert', lay(300, 400, cert, 3))
def photo(w, h):  # she shouts, and is laughing; the wind has her hair, the lake is behind her
    k = 3; W, H = w * k, h * k; yy, xx = np.mgrid[0:H, 0:W]; v = yy / H; g = np.zeros((H, W, 3)); sky = np.array([250, 214, 160]) * (1 - v[..., None] * .9) + np.array([246, 180, 116]) * v[..., None] * .9; g[:] = sky; hill = v > .46 + .03 * np.sin(xx / W * 9) + .02 * np.sin(xx / W * 23); g[hill] = (122, 116, 112); wat = v > .54; g[wat] = (np.array([188, 164, 134]) + 26 * np.sin(yy * .22 + 5 * np.sin(xx * .03))[..., None])[wat]; im = Image.fromarray(np.clip(g, 0, 255).astype('u1')).filter(ImageFilter.GaussianBlur(5 * k)); d = ImageDraw.Draw(im); cx, cy = W * .50, H * .40; R = W * .185
    for i in range(170): a = r.uniform(-2.9, .5); x, y = cx + math.cos(a) * R * .9, cy + math.sin(a) * R * 1.0; q = [(x, y)]; b = a * .5 + r.normal(-.1, .3); [q.append((q[-1][0] + math.cos(b + .12 * s) * R * .17, q[-1][1] + math.sin(b + .16 * s) * R * .17)) for s in range(int(r.integers(4, 9)))]; d.line(q, fill=mixc((52, 34, 26), (150, 96, 56), r.uniform(0, .8)), width=int(r.integers(2, 6)))
    d.polygon([(cx - R * 1.9, H), (cx - R * 1.55, H * .74), (cx - R * .5, H * .655), (cx + R * .5, H * .655), (cx + R * 1.6, H * .74), (cx + R * 2., H)], fill=(196, 74, 52)); d.polygon([(cx - R * .34, cy + R * .8), (cx + R * .34, cy + R * .8), (cx + R * .48, H * .69), (cx, H * .74), (cx - R * .48, H * .69)], fill=(196, 140, 108))
    face = Image.new('RGBA', im.size); f = ImageDraw.Draw(face); f.ellipse([cx - R * .80, cy - R * 1.06, cx + R * .80, cy + R * 1.10], fill=(222, 166, 130, 255)); f.ellipse([cx + R * .10, cy - R * .95, cx + R * .80, cy + R * .95], fill=(240, 188, 146, 120)); 
    for s in (-1, 1): ex = cx + s * R * .34; f.arc([ex - R * .17, cy - R * .24, ex + R * .17, cy + R * .06], 190, 350, fill=(60, 36, 28, 255), width=int(R * .055)); f.arc([ex - R * .22, cy - R * .50, ex + R * .22, cy - R * .16], 200, 340, fill=(84, 54, 38, 255), width=int(R * .05)); f.ellipse([cx + s * R * .5 - R * .2, cy + R * .06, cx + s * R * .5 + R * .2, cy + R * .34], fill=(232, 130, 104, 110))
    f.ellipse([cx - R * .34, cy + R * .24, cx + R * .34, cy + R * .86], fill=(112, 34, 34, 255)); f.chord([cx - R * .31, cy + R * .24, cx + R * .31, cy + R * .62], 180, 360, fill=(250, 244, 232, 255)); f.ellipse([cx - R * .2, cy + R * .60, cx + R * .2, cy + R * .86], fill=(196, 92, 84, 255)); f.line([(cx, cy - R * .06), (cx - R * .07, cy + R * .15), (cx + R * .05, cy + R * .17)], fill=(180, 120, 92, 255), width=int(R * .035)); face = face.filter(ImageFilter.GaussianBlur(1.4 * k)); im.paste(face, (0, 0), face); d = ImageDraw.Draw(im)
    for i in range(34): x, y = cx + r.uniform(-.7, .5) * R, cy - R * r.uniform(.7, 1.0); q = [(x, y)]; b = r.uniform(.1, .7); [q.append((q[-1][0] + math.cos(b) * R * .16, q[-1][1] + math.sin(b - .12 * s) * R * .13)) for s in range(int(r.integers(4, 9)))]; d.line(q, fill=mixc((60, 38, 28), (170, 112, 64), r.uniform(0, .8)), width=int(r.integers(2, 5)))
    im = im.filter(ImageFilter.GaussianBlur(1.0 * k)).resize((w, h), 1); a = np.asarray(im, float); a *= (1 - .22 * np.hypot((np.mgrid[0:h, 0:w][1] / w - .5) * 1.3, np.mgrid[0:h, 0:w][0] / h - .5) ** 2 * 2)[..., None]; return Image.fromarray(np.clip(a + r.normal(0, 3.5, (h, w, 1)), 0, 255).astype('u1')).convert('RGBA')
C.put('emi', photo(300, 400))
def poster(bg, a, b, c, art, fg=(250, 244, 230)):
    def f(d, w, h): d.rectangle([0, 0, w, h], fill=bg); art(d, w, h); text(d, w / 2, h * .74, a, fit(a, 'g', w * .84, h * .11), fg); text(d, w / 2, h * .84, b, fit(b, 'm', w * .8, h * .05), fg); text(d, w / 2, h * .92, c, fit(c, 'l', w * .8, h * .042), fg)
    return f
def sun(c1, c2):
    def f(d, w, h):
        for i in range(6): q = w * (.40 - .055 * i); d.ellipse([w / 2 - q, h * .36 - q, w / 2 + q, h * .36 + q], fill=mixc(c1, c2, i / 5))
        for i in range(5): y = h * (.40 + .055 * i); d.rectangle([w * .08, y, w * .92, y + h * (.008 + .006 * i)], fill=c2)
    return f
def notes(c):
    def f(d, w, h):
        for i in range(5): y = h * (.18 + .07 * i); d.line([(w * .08, y), (w * .92, y)], fill=mixc(c, (255, 255, 255), .3), width=3)
        for x, y in ((.2, .40), (.36, .33), (.52, .40), (.68, .26), (.82, .33)): d.ellipse([w * x - 26, h * y - 18, w * x + 22, h * y + 18], fill=c); d.line([(w * x + 19, h * y), (w * x + 19, h * y - h * .17)], fill=c, width=8)
    return f
def boat(d, w, h): d.polygon([(w * .5, h * .10), (w * .5, h * .48), (w * .82, h * .48)], fill=(250, 240, 220)); d.polygon([(w * .47, h * .18), (w * .47, h * .48), (w * .24, h * .48)], fill=(236, 170, 90)); d.polygon([(w * .16, h * .52), (w * .86, h * .52), (w * .74, h * .61), (w * .28, h * .61)], fill=(180, 70, 50))
def fox(d, w, h):
    for i in range(7): x = w * (.12 + .125 * i); d.polygon([(x, h * .12 + 20 * (i % 3)), (x - w * .09, h * .60), (x + w * .09, h * .60)], fill=mixc((30, 70, 56), (110, 150, 96), i / 6))
for n, a in (('post0', ((38, 74, 92), 'HARBOR LIGHTS', 'Boats, lanterns, supper on the pier', 'Saturday 26 September', boat)), ('post1', ((190, 84, 50), 'EVENING BAND', 'In the gardens at seven, all welcome', 'Every Thursday until the leaves come down', notes((250, 226, 180)))), ('post2', ((226, 176, 82), 'THE LONG SUMMER', 'New paintings', 'Carrow Museum of Art', sun((250, 224, 160), (196, 84, 48)), (70, 40, 30))), ('post3', ((214, 224, 206), 'WALK THE RIDGE', 'Two hours by train, back for dinner', 'Carrow Regional', fox, (34, 60, 50)))): C.put(n, lay(290, 410, poster(*a[:4], a[4], *(a[5:]))))
def board(L, fg=(240, 236, 220)):
    def f(d, w, h):
        d.rectangle([0, 0, w, h], fill=(38, 42, 40)); 
        for i in range(60): x, y = r.uniform(0, w), r.uniform(0, h); d.line([(x, y), (x + r.uniform(20, 120), y + r.uniform(-9, 9))], fill=(46, 50, 48), width=9)
        for i, (s, z, n, c) in enumerate(L): text(d, w / 2, h * z, s, fit(s, n, w * .82, h * .17), c or fg)
    return f
C.put('menu', lay(290, 410, board([('Fern Cafe', .12, 'z', (240, 200, 110)), ('soup of the day', .28, 'i', None), ('tomato & basil', .40, 'z', None), ('plum tart', .54, 'z', (236, 160, 150)), ('coffee, properly', .68, 'z', None), ('open till nine', .87, 'i', (170, 200, 160))]))); C.put('bakes', lay(290, 410, board([("Bibi's", .13, 'z', (240, 200, 110)), ('LEMON CAKE', .31, 'g', (244, 220, 96)), ('to order', .42, 'i', None), ('rye & caraway', .56, 'z', None), ('cinnamon buns', .69, 'z', None), ('last loaves at six', .86, 'i', (236, 160, 150))])))
C.put('street0', lay(480, 110, lambda d, w, h: (d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=(28, 74, 60)), d.rounded_rectangle([9, 9, w - 10, h - 10], 16, outline=(240, 236, 220), width=4), text(d, w / 2, h * .52, 'LINDEN AVE', fit('LINDEN AVE', 's', w * .84, h * .62), (244, 240, 226))))); C.put('street1', lay(480, 110, lambda d, w, h: (d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=(28, 74, 60)), d.rounded_rectangle([9, 9, w - 10, h - 10], 16, outline=(240, 236, 220), width=4), text(d, w / 2, h * .52, 'HARBOR ST', fit('HARBOR ST', 's', w * .84, h * .62), (244, 240, 226)))))
C.put('plate0', lay(240, 110, lambda d, w, h: (d.rounded_rectangle([0, 0, w - 1, h - 1], 16, fill=(244, 240, 226)), d.rounded_rectangle([6, 6, w - 7, h - 7], 12, outline=(40, 70, 110), width=3), text(d, w / 2, h * .20, 'CARROW · EVERGREEN COAST', F('s', h * .10), (40, 70, 110)), text(d, w / 2, h * .60, 'OJ 2041', fit('OJ 2041', 's', w * .86, h * .56), (30, 44, 70))))); C.put('plate1', lay(240, 110, lambda d, w, h: (d.rounded_rectangle([0, 0, w - 1, h - 1], 16, fill=(244, 240, 226)), d.rounded_rectangle([6, 6, w - 7, h - 7], 12, outline=(40, 70, 110), width=3), text(d, w / 2, h * .20, 'CARROW · EVERGREEN COAST', F('s', h * .10), (40, 70, 110)), text(d, w / 2, h * .60, 'TLM 417', fit('TLM 417', 's', w * .86, h * .56), (30, 44, 70)))))
for i, n in enumerate(('17', '21', '25', '30', '34', '38')): C.put('no' + n, lay(110, 110, lambda d, w, h: (d.ellipse([3, 3, w - 4, h - 4], fill=(30, 48, 66), outline=(214, 180, 110), width=9), text(d, w / 2, h * .51, n, F('b', h * .5), (240, 226, 190)))))
def books(d, w, h):
    x = 0; PALB = [(150, 52, 44), (38, 76, 92), (208, 168, 84), (60, 84, 58), (228, 218, 194), (96, 62, 84), (188, 110, 58), (46, 46, 56), (120, 140, 150)]
    d.rectangle([0, 0, w, h], fill=(34, 24, 18))
    while x < w - 14:
        q = int(r.uniform(16, 46)); hh = h * r.uniform(.66, .97); c = PALB[int(r.integers(9))]; d.rectangle([x, h - hh, min(w, x + q - 2), h], fill=c); d.line([(x + 3, h - hh), (x + 3, h)], fill=mixc(c, (255, 255, 255), .25), width=3); c2 = mixc(c, (250, 230, 170), .75); [d.rectangle([x + 3, h - hh * u, x + q - 5, h - hh * u + 4], fill=c2) for u in (.86, .80, .2)]
        if q > 22: d.rectangle([x + q * .35, h - hh * .72, x + q * .60, h - hh * .34], fill=c2)
        x += q
C.put('books0', lay(700, 130, books)); C.put('books1', lay(700, 130, books)); C.put('books2', lay(560, 130, books))
def cover(bg, t, s, fg=(250, 244, 226), k=0):
    def f(d, w, h): d.rectangle([0, 0, w, h], fill=bg); [d.ellipse([w * .5 - q, h * .62 - q, w * .5 + q, h * .62 + q], outline=mixc(bg, fg, .5), width=6) for q in np.linspace(.08, .34, 5) * w] if k == 0 else [d.line([(w * .1, h * (.45 + .07 * i)), (w * .9, h * (.40 + .07 * i + .04 * (i % 2)))], fill=mixc(bg, fg, .55), width=9) for i in range(6)] if k == 1 else d.polygon([(w * .1, h * .9), (w * .45, h * .42), (w * .6, h * .62), (w * .72, h * .5), (w * .92, h * .9)], fill=mixc(bg, fg, .5)); text(d, w / 2, h * .14, t, fit(t, 'g', w * .86, h * .13), fg); text(d, w / 2, h * .25, s, fit(s, 'i', w * .8, h * .07), fg)
    return f
for i, a in enumerate((((150, 52, 44), 'THE QUIET SEA', 'a novel'), ((38, 76, 92), 'TIDE TABLES', 'poems', (250, 244, 226), 1), ((214, 170, 80), 'BREAD', 'forty loaves', (60, 40, 24)), ((60, 84, 58), 'THE RIDGE', 'a walker\'s book', (250, 244, 226), 2), ((226, 216, 194), 'CLOCKS', 'and how they stop', (50, 44, 40), 0), ((96, 62, 84), 'NORTHERN LIGHT', 'stories', (250, 230, 200), 1))): C.put(f'cover{i}', lay(150, 210, cover(*a)))
def bday(d, w, h):
    d.rectangle([0, 0, w, h], fill=(250, 242, 226)); 
    for i in range(60): x, y, q = r.uniform(0, w), r.uniform(0, h), r.uniform(5, 13); d.ellipse([x - q, y - q, x + q, y + q], fill=[(226, 110, 80), (240, 190, 70), (110, 150, 170), (140, 170, 110)][i % 4])
    d.rounded_rectangle([w * .1, h * .28, w * .9, h * .72], 20, fill=(250, 242, 226)); text(d, w / 2, h * .40, 'Happy Birthday', fit('Happy Birthday', 'z', w * .74, h * .16), (170, 60, 60)); text(d, w / 2, h * .60, 'JUNO', fit('JUNO', 'g', w * .5, h * .18), (50, 80, 110))
C.put('bday', lay(180, 210, bday))
def paper(d, w, h):
    d.rectangle([0, 0, w, h], fill=(238, 232, 216)); text(d, w / 2, h * .09, 'The Carrow Evening Post', fit('The Carrow Evening Post', 'c', w * .9, h * .08), INK); d.line([(w * .05, h * .15), (w * .95, h * .15)], fill=INK, width=4); text(d, w / 2, h * .21, 'FINE TOMORROW', fit('FINE TOMORROW', 'b', w * .9, h * .09), INK); d.rectangle([w * .05, h * .28, w * .60, h * .56], fill=(168, 160, 146)); d.polygon([(w * .05, h * .56), (w * .25, h * .38), (w * .40, h * .50), (w * .60, h * .40), (w * .60, h * .56)], fill=(110, 104, 96))
    for c in range(3): [d.line([(w * (.05 + .31 * c), h * y), (w * (.05 + .31 * c + .27 * (1 if q % 6 != 5 else .6)), h * y)], fill=(120, 114, 104), width=3) for q, y in enumerate(np.arange(.29 if c == 2 else .60, .95, .018))]
C.put('paper', lay(210, 290, paper))
def label(bg, a, b, fg=(250, 244, 226)): return lambda d, w, h: (d.rectangle([0, 0, w, h], fill=bg), d.rectangle([7, 7, w - 8, h - 8], outline=fg, width=3), text(d, w / 2, h * .42, a, fit(a, 'c', w * .8, h * .36), fg), text(d, w / 2, h * .76, b, fit(b, 'l', w * .74, h * .16), fg))
for i, a in enumerate((((120, 34, 40), 'Orchard', 'red'), ((226, 214, 180), 'Vine', 'white', (70, 60, 40)), ((40, 66, 56), 'PEARS', 'Wenas Valley'), ((196, 96, 40), 'APPLES', 'picked Tuesday'))): C.put(f'lab{i}', lay(160, 120, label(*a)))
C.put('tag0', lay(130, 90, lambda d, w, h: (d.rounded_rectangle([0, 0, w - 1, h - 1], 14, fill=(250, 246, 232)), text(d, w / 2, h * .5, '4.50', F('z', h * .72), INK)))); C.put('tag1', lay(130, 90, lambda d, w, h: (d.rounded_rectangle([0, 0, w - 1, h - 1], 14, fill=(250, 246, 232)), text(d, w / 2, h * .5, '7.00', F('z', h * .72), INK)))); C.put('ferrer', lay(420, 90, lambda d, w, h: text(d, w / 2, h * .5, 'FERRER BUILDING', fit('FERRER BUILDING', 'b', w * .96, h * .8), (232, 196, 116)), 2, (214, 176, 96, 0))); C.put('bibis', lay(420, 120, lambda d, w, h: text(d, w / 2, h * .5, "Bibi's Bakery", fit("Bibi's Bakery", 'z', w * .94, h * .9), (252, 232, 190)), 2, (252, 232, 190, 0)))
for a, n in ((x, i) for i, x in enumerate(('Mercer 7', 'Okafor 6', 'Lindqvist 5'))): C.put(f'name{n}', lay(150, 36, lambda d, w, h: (d.rectangle([0, 0, w, h], fill=(244, 238, 220)), text(d, w / 2, h * .5, a, F('m', h * .66), INK))))
def rug(d, w, h):
    d.rectangle([0, 0, w, h], fill=(122, 44, 38)); [d.rectangle([q, q, w - q, h - q], outline=c, width=t) for q, c, t in ((14, (222, 190, 140), 8), (36, (40, 58, 74), 26), (72, (222, 190, 140), 6), (88, (150, 62, 48), 10))]
    for i in range(9):
        for j in range(5): x, y = w * (.16 + .085 * i), h * (.22 + .14 * j); q = 20; d.polygon([(x, y - q), (x + q, y), (x, y + q), (x - q, y)], fill=[(222, 190, 140), (44, 66, 82), (196, 120, 70)][(i + j) % 3]); d.polygon([(x, y - 8), (x + 8, y), (x, y + 8), (x - 8, y)], fill=(122, 44, 38))
    [d.line([(0, y), (w, y)], fill=(100, 36, 32), width=1) for y in range(0, h, 5)]
C.put('rug', lay(600, 380, rug))
def trans(d, w, h): d.rounded_rectangle([0, 0, w - 1, h - 1], 22, fill=(243, 232, 204)); d.rectangle([0, h * .10, w, h * .30], fill=(40, 98, 78)); text(d, w / 2, h * .20, 'STREETCAR', fit('STREETCAR', 's', w * .8, h * .14), (243, 232, 204)); text(d, w / 2, h * .50, '9', F('x', h * .34), (40, 98, 78)); text(d, w / 2, h * .75, 'every 8 min', fit('every 8 min', 'm', w * .8, h * .1), INK); text(d, w / 2, h * .87, 'Linden & Harbor', fit('Linden & Harbor', 'm', w * .8, h * .08), INK)
C.put('stop', lay(210, 290, trans)); C.put('sticky', lay(110, 110, lambda d, w, h: (d.rectangle([0, 0, w, h], fill=(248, 222, 110)), text(d, w / 2, h * .38, 'eat', F('z', h * .4), INK), text(d, w / 2, h * .72, 'something', F('z', h * .26), INK)))); C.put('note', lay(210, 290, lambda d, w, h: (d.rectangle([0, 0, w, h], fill=(246, 242, 230)), [d.line([(w * .1, h * y), (w * r.uniform(.5, .9), h * y)], fill=(90, 100, 130), width=4) for y in np.arange(.12, .9, .06)])))
def aurora(w, h): yy, xx = np.mgrid[0:h, 0:w]; v = yy / h; c = .5 + .12 * np.sin(xx / w * 7) + .05 * np.sin(xx / w * 19); g = np.exp(-((v - c + .1) / .16) ** 2) * (v < c + .2); a = np.array([12, 18, 40]) + g[..., None] * np.array([60, 200, 140]) + np.exp(-((v - c + .32) / .12) ** 2)[..., None] * np.array([90, 40, 120]) * .5; a[v > .84] = (6, 10, 14); return Image.fromarray(np.clip(a, 0, 255).astype('u1')).convert('RGBA')
C.put('aurora', aurora(290, 210)); C.put('ticket', lay(150, 90, lambda d, w, h: (d.rectangle([0, 0, w, h], fill=(222, 206, 160)), text(d, w / 2, h * .5, 'ADMIT ONE', fit('ADMIT ONE', 'c', w * .84, h * .3), INK))))
C.save('pw_cards', 90)
# ================ beyond the ends of the street: hills, a city on them, the sound
w, h = 2048, 512; im = Image.new('RGBA', (w, h), (170, 150, 130, 0)); d = ImageDraw.Draw(im); n1 = lambda x, s, o=5: sum(math.sin(x * s * 2 ** k + 13.7 * k * s) / 1.8 ** k for k in range(o))
for k, (y0, amp, c, s) in enumerate(((150, 60, (176, 168, 176), .0019), (235, 38, (138, 140, 148), .0031), (300, 26, (104, 116, 112), .005))):
    P = [(x, y0 - amp * .5 * n1(x + 600 * k, s) - (110 * math.exp(-((x - 1480) / 190) ** 2) if k == 0 else 0)) for x in range(0, w + 8, 8)]; d.polygon([(0, h)] + P + [(w, h)], fill=(*c, 255))
    if k == 0: d.polygon([(1400, 78), (1480, 4), (1560, 74), (1530, 66), (1500, 84), (1470, 62), (1440, 86)], fill=(238, 224, 214, 255))
for i in range(900): x, u = r.uniform(0, w), r.random(); y = 310 + 90 * u; q = 5 + 9 * u; d.polygon([(x, y - q * 2.6), (x - q, y + 6), (x + q, y + 6)], fill=(*mixc((92, 104, 98), (54, 72, 60), u), 255))
for i in range(420):
    x, u = r.uniform(0, w), r.random() ** .7; y = 345 + 150 * u; W_, H_ = r.uniform(10, 30) * (1 + u), r.uniform(12, 34) * (1 + u); c = mixc((150, 134, 122), [(170, 108, 82), (206, 186, 156), (188, 158, 120), (120, 112, 108)][i % 4], u); d.rectangle([x, y - H_, x + W_, y + 30], fill=(*c, 255)); d.rectangle([x + W_ * .7, y - H_, x + W_, y + 30], fill=(*mixc(c, (60, 50, 60), .3), 255)); i % 2 and d.polygon([(x - 2, y - H_), (x + W_ / 2, y - H_ - 10 * (1 + u)), (x + W_ + 2, y - H_)], fill=(*mixc(c, (80, 60, 54), .5), 255))
    [d.rectangle([x + 4 + 7 * a, y - H_ + 5 + 9 * b, x + 6 + 7 * a, y - H_ + 9 + 9 * b], fill=(*((250, 214, 140) if r.random() < .4 else mixc(c, (50, 50, 60), .5)), 255)) for a in range(int(W_ / 8)) for b in range(int(H_ / 10))]
im = im.filter(ImageFilter.GaussianBlur(.8)); im.save(T + 'pw_far.webp', quality=86); len(sys.argv) > 1 and im.convert('RGB').save(sys.argv[1] + '/pw_far.jpg')
