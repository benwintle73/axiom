# Pictures of chapter 13: painted signs and dirt (wh_cards), rooms seen through upper windows (wh_pane), the wall of names in four hands (wh_names0..3).
# FONTS=folder of @expo-google-fonts packages (OFL) NAMES=list, one a line   /opt/bl/v/bin/python tools/blender/wh_tex.py [cards|pane|names]
import os, sys, glob, json, ast; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter; from in_tex import Atlas; import sg_tex as Q
from tk_tex import noise, ss
OUT, MOB = Q.OUT, Q.MOB; FD = os.environ['FONTS']; C_ = {}
FT = dict(slab='alfa-slab-one', deco='limelight', bev='bevan/package/400Regular', fat='abril-fatface', lob='lobster', osw='oswald/package/600SemiBold', cin='cinzel/package/600SemiBold', brush='caveat-brush', pip='gochi-hand')
def font(n, px):
    if (n, px) not in C_: C_[n, px] = ImageFont.truetype(n if n[0] == '/' else sorted(glob.glob(f'{FD}/{FT[n]}/**/*.ttf', recursive=True))[0], px)
    return C_[n, px]
MONO = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Medium.ttf'; r = np.random.default_rng(13)
A_ = lambda im: np.asarray(im).astype(np.float32); I_ = lambda a: Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def worn(im, k=.5, seed=0, chips=.71):  # sun and rain on paint: paler in places, chipped to the primer
    a = A_(im.convert('RGBA')).copy(); h, w = a.shape[:2]; n, m, f = noise(w, h, 6, seed + 1), noise(w, h, 40, seed + 2), noise(w, h, 1.6, seed + 3); y = np.mgrid[:h, :w][0] / h
    a[..., :3] = a[..., :3] * (1 - k * .35 * n[..., None]) + 235 * (k * .16 * m)[..., None]; c = ss(chips, chips + .05, f * .62 + n * .38 + .05 * y) * k; a[..., :3] = a[..., :3] * (1 - c[..., None]) + np.array([150, 138, 120]) * c[..., None]; return I_(a)
def sign(s, w, h, bg, fg, f, px, rim=None, shade=None, sub=None):
    im = Image.new('RGBA', (w * 2, h * 2), bg + (255,)); d = ImageDraw.Draw(im)
    if rim: d.rounded_rectangle([14, 14, w * 2 - 15, h * 2 - 15], 18, outline=rim + (255,), width=7)
    t = font(f, px * 2); q = (w, h + 4)
    if shade: [d.text((q[0] + i, q[1] + i), s, font=t, fill=shade + (255,), anchor='mm') for i in range(2, 11, 2)]
    d.text(q, s, font=t, fill=fg + (255,), anchor='mm'); return im.resize((w, h), Image.LANCZOS)
def blot(w, h, seed, col, k=1., run=0.): # soft dirt; run: drawn downwards
    y, x = np.mgrid[:h, :w]; u, v = x / w * 2 - 1, y / h * 2 - 1; n = noise(w, h, 5, seed) * .6 + noise(w, h, 18, seed + 9) * .4; e = np.clip(1.15 - np.hypot(u, v * (1 - run * .5) + run * .2), 0, 1); a = ss(.18, .75, e * (.45 + n)) * k
    return I_(np.dstack([np.full((h, w), c, float) for c in col] + [a * 255]))
def drip(w, h, seed, col=(40, 34, 28), k=.7):
    y, x = np.mgrid[:h, :w]; n = noise(w, 1 * 64, 14, seed)[8] * .6 + noise(w, 64, 40, seed + 1)[8] * .4; L = .25 + .9 * n; v = y / h; a = np.clip((L[None] - v) / L[None], 0, 1) ** .8 * ss(.38, .7, n)[None] * ss(0, .08, np.minimum(x, w - x) / w) * (.7 + .5 * noise(w, h, 9, seed + 3)); return I_(np.dstack([np.full((h, w), c, float) for c in col] + [np.clip(a * k, 0, 1) * 255]))
def leaves(w, h, n, seed, pal=((150, 128, 52), (112, 118, 48), (134, 92, 42), (92, 78, 44))):
    im = Image.new('RGBA', (w * 2, h * 2)); q = np.random.default_rng(seed)
    for _ in range(n):
        s = int(q.uniform(26, 44)); t = Image.new('RGBA', (s * 2, s * 2)); d = ImageDraw.Draw(t); c = tuple(int(v * q.uniform(.75, 1.15)) for v in pal[q.integers(len(pal))]); d.ellipse([s * .45, s * .5, s * 1.55, s * 1.5], fill=c + (255,)); d.polygon([(s * .6, s * .8), (s * 1.4, s * .8), (s, s * .08)], fill=c + (255,)); d.line([(s, s * .2), (s, s * 1.9)], fill=tuple(int(v * .7) for v in c) + (255,), width=2)
        x, y = np.clip(q.normal(.5, .24, 2), .04, .96); t = t.rotate(q.uniform(0, 360)); sh = Image.new('RGBA', t.size, (10, 8, 4, 255)); sh.putalpha(t.getchannel('A').point(lambda v: v // 3)); p = (int(x * w * 2 - s), int(y * h * 2 - s)); p = tuple(max(0, min(v, m * 2 - s * 2)) for v, m in zip(p, (w, h))); im.alpha_composite(sh, (p[0], min(p[1] + 3, h * 2 - s * 2))); im.alpha_composite(t, p)
    return im.resize((w, h), Image.LANCZOS)
def chalk(w, h):  # squares to hop in, and a sun
    im = Image.new('L', (w * 2, h * 2)); d = ImageDraw.Draw(im); q = np.random.default_rng(4); ln = lambda a, b: [d.line([(a[0] + q.normal(0, 2), a[1] + q.normal(0, 2)), (b[0] + q.normal(0, 2), b[1] + q.normal(0, 2))], fill=210, width=7) for _ in range(2)]; s = w * 2 // 3; y = h * 2 - 20; k = 1
    for row in (1, 1, 2, 1, 2, 1):
        x0 = w - row * s / 2
        for i in range(row): x = x0 + i * s; [ln(a, b) for a, b in (((x, y), (x + s, y)), ((x, y - s), (x + s, y - s)), ((x, y), (x, y - s)), ((x + s, y), (x + s, y - s)))]; d.text((x + s / 2, y - s / 2), str(k), font=font('pip', int(s * .8)), fill=220, anchor='mm'); k += 1
        y -= s
    a = A_(im) / 255 * (.35 + .9 * noise(w * 2, h * 2, 1.5, 6)); return I_(np.dstack([np.full(a.shape, c, float) for c in (236, 234, 226)] + [np.clip(a, 0, 1) * 255])).resize((w, h), Image.LANCZOS)
def drawing(w, h, k):  # what a child paints: a house, the sea, a small machine with one lamp
    im = Image.new('RGBA', (w * 2, h * 2), (240, 234, 216, 255)); d = ImageDraw.Draw(im); W, H = w * 2, h * 2; q = np.random.default_rng(k); br = lambda pts, c, t=9: d.line([(x * W + q.normal(0, 2), y * H + q.normal(0, 2)) for x, y in pts], fill=c + (255,), width=t, joint='curve')
    if k == 0: d.rectangle([0, H * .62, W, H], fill=(70, 130, 170, 255)); [br([(x / 9, .7 + j * .08 + .015 * (x % 2)) for x in range(10)], (220, 236, 240), 5) for j in range(4)]; d.ellipse([W * .68, H * .08, W * .9, H * .08 + W * .22], fill=(240, 190, 50, 255)); d.polygon([(W * .2, H * .62), (W * .62, H * .62), (W * .52, H * .72), (W * .3, H * .72)], fill=(170, 60, 44, 255)); br([(.4, .62), (.4, .24), (.58, .54), (.4, .54)], (60, 50, 44))
    if k == 1: d.rectangle([0, H * .8, W, H], fill=(110, 150, 70, 255)); d.rectangle([W * .25, H * .42, W * .75, H * .8], fill=(190, 84, 60, 255)); d.polygon([(W * .18, H * .42), (W * .5, H * .18), (W * .82, H * .42)], fill=(70, 74, 88, 255)); d.rectangle([W * .44, H * .58, W * .58, H * .8], fill=(236, 200, 90, 255)); [d.rectangle([W * a, H * .5, W * (a + .1), H * .6], fill=(180, 214, 230, 255)) for a in (.30, .62)]
    if k == 2: d.ellipse([W * .3, H * .34, W * .7, H * .34 + W * .4], fill=(140, 146, 152, 255)); d.ellipse([W * .44, H * .42, W * .56, H * .42 + W * .12], fill=(240, 180, 60, 255)); [br([(.5 + s * .16, .56), (.5 + s * .34, .66), (.5 + s * .3, .84)], (90, 94, 100), 11) for s in (-1, 1)]; [br([(.5 + s * .07, .62), (.5 + s * .12, .88)], (90, 94, 100), 11) for s in (-1, 1)]; br([(.08, .88), (.92, .88)], (90, 130, 60), 14)
    return worn(im.resize((w, h), Image.LANCZOS), .25, k)
def cards():
    A = Atlas(2048, 1536, 'RGBA'); CR, BK, NV, GD, RD, GN = (242, 232, 208), (26, 24, 24), (34, 50, 76), (214, 172, 84), (150, 44, 32), (30, 70, 52)
    S = dict(bakery=('BAKERY', (232, 220, 190), RD, 'lob', 84, RD, None), hardware=('HARDWARE', GN, CR, 'slab', 66, GD, BK), shoe=('SHOE REPAIR', (52, 38, 30), GD, 'osw', 74, GD, None), pharmacy=('PHARMACY', (222, 230, 222), GN, 'deco', 78, GN, None), laundry=('LAUNDRY', (70, 112, 140), CR, 'bev', 66, CR, NV), books=('BOOKS', NV, GD, 'fat', 84, GD, None))
    for i, (k, (s, bg, fg, f, px, rim, sh)) in enumerate(S.items()): w = 640 if len(s) > 6 else 460; t = s.title() if f == 'lob' else s; A.add('p_' + k, worn(sign(s if f != 'lob' else 'Bakery', w, 128, bg, fg, f, px, rim, sh), .62, i * 7)); A.add('c_' + k, sign(s, w, 128, (244, 238, 222), (52, 56, 58), 'cin', 72, (190, 160, 96)))
    for k in 'bakery hardware pharmacy books'.split(): s = S[k][0]; im = Image.new('RGBA', (400, 100)); ImageDraw.Draw(im).text((200, 52), s, font=font('osw', 62), fill=(222, 178, 92, 235), anchor='mm'); A.add('g_' + k, im)  # gold leaf on the glass
    for i in range(3): A.add(f'drip{i}', drip(300, 300, i * 5 + 1)); A.add(f'rust{i}', drip(120, 260, i * 5 + 40, (112, 58, 26), .8)); A.add(f'pic{i}', drawing(150, 190, i))
    A.add('soot0', blot(360, 420, 3, (16, 14, 13), .95, .8)); A.add('soot1', blot(300, 300, 8, (18, 16, 15), .85, .4)); A.add('stain0', blot(256, 256, 21, (46, 40, 34), .5)); A.add('stain1', blot(256, 256, 27, (60, 50, 40), .4)); A.add('oil', blot(200, 200, 31, (14, 14, 16), .6)); [A.add(f'leaf{i}', leaves(256, 256, 60 + 30 * i, i + 3)) for i in range(2)]; A.add('leafrow', leaves(512, 90, 110, 9)); A.add('chalk', chalk(200, 400))
    c = Image.new('RGBA', (128, 128), (236, 234, 226, 255)); d = ImageDraw.Draw(c); d.rectangle([48, 18, 80, 110], fill=(176, 40, 34, 255)); d.rectangle([18, 48, 110, 80], fill=(176, 40, 34, 255)); A.add('cross', worn(c, .3, 2)); t = Image.new('RGBA', (256, 120)); d = ImageDraw.Draw(t); f = font('brush', 96); q = np.random.default_rng(5); [d.text((26 + q.normal(0, 1), 60 + q.normal(0, 1)), 'K.M.', font=f, fill=(66, 70, 72, 120), anchor='lm') for _ in range(3)]; a = A_(t); a[..., 3] *= (noise(256, 120, 1.4, 5) > .34) * .95; A.add('km', I_(a))
    # window goods as flat paint: jars, tins, spines
    for k, n, H0 in (('spines', 46, .72), ('tins', 15, .7)):
        im = Image.new('RGBA', (512, 128)); d = ImageDraw.Draw(im); x = 2; q = np.random.default_rng(n)
        while x < 500: w = int(q.uniform(8, 17) if k == 'spines' else q.uniform(26, 40)); h = 128 * q.uniform(H0, .98 if k == 'spines' else .9); c = tuple(int(v) for v in np.array([(120, 40, 34), (38, 60, 84), (60, 84, 60), (190, 160, 100), (90, 70, 56), (206, 196, 172), (150, 96, 40)][q.integers(7)]) * q.uniform(.7, 1.1)); d.rectangle([x, 128 - h, x + w - 1, 128], fill=c + (255,)); d.rectangle([x, 128 - h * .8, x + w - 1, 128 - h * (.76 if k == 'spines' else .35)], fill=(222, 206, 160, 200)); x += w + (0 if q.random() < .9 else 9)
        A.add(k, im)
    im = A.pack(); json.dump(A.r, open(f'{OUT}/wh_cards.json', 'w')); im.save(f'{OUT}/wh_cards.webp', quality=88, method=6); im.resize((1024, 768), Image.LANCZOS).save(f'{MOB}/wh_cards.webp', quality=84, method=6); Image.alpha_composite(Image.new('RGBA', im.size, (120, 120, 120, 255)), im).convert('RGB').save(os.environ.get('PV', '/tmp') + '/wh_cards.jpg')
def pane():  # eight rooms behind glass, by day
    W, H = 256, 512; B = Image.new('RGB', (W * 4, H * 2))
    for i in range(8):
        y, x = np.mgrid[:H, :W]; u, v = x / W, y / H; q = np.random.default_rng(i + 2); a = np.zeros((H, W, 3)) + np.array([20, 20, 21]) * (1 + .9 * (1 - v))[..., None]; a += np.array([30, 24, 16]) * np.exp(-((u - q.uniform(.3, .7)) ** 2 * 9 + (v - .42) ** 2 * 7))[..., None]; im = I_(a).convert('RGB'); d = ImageDraw.Draw(im)
        if i in (1, 5): d.rectangle([60, 300, 200, 512], fill=(46, 34, 26)); d.ellipse([100, 230, 150, 300], fill=(92, 78, 54)); d.rectangle([118, 290, 132, 330], fill=(60, 50, 40))
        if i == 3: [d.ellipse([px, py, px + 34, py + 44], fill=(44, 62, 36)) for px, py in zip(q.normal(112, 30, 26), q.normal(350, 40, 26))]; d.polygon([(96, 440), (166, 440), (156, 512), (106, 512)], fill=(120, 66, 44))
        if i == 6: d.rectangle([0, 380, 256, 512], fill=(58, 48, 38)); [d.rectangle([20 + k * 30, 340 + k % 3 * 12, 40 + k * 30, 380], fill=(70 + k * 8, 60, 50)) for k in range(7)]
        a = A_(im.filter(ImageFilter.GaussianBlur(3))); col = np.array([(214, 204, 182), (178, 184, 180), (206, 190, 160), (222, 216, 202), (170, 150, 128), (212, 206, 196), (190, 196, 200), (220, 206, 176)][i]) * .62
        if i != 6:  # curtains: gathered at the sides, or a net across
            g = [.26, .34, .20, .16, .46, .24, 0, .5][i] * (1 + .06 * v); f = .82 + .18 * np.sin(u * (120 if i % 2 else 90) + 1.4 * np.sin(v * 3 + i)); m = (np.minimum(u, 1 - u) < g)[..., None]; a = np.where(m, col * f[..., None] * (.75 + .35 * (1 - v))[..., None], a)
        if i in (0, 3, 6, 7): b = [.30, 0, .55, .22][(0, 3, 6, 7).index(i)]; m = (v < b)[..., None]; a = np.where(m, np.array([196, 178, 140]) * .72 * (.9 + .1 * noise(W, H, 3, i))[..., None], a); a[int(b * H):int(b * H) + 5] *= .4
        B.paste(I_(a), (i % 4 * W, i // 4 * H))
    B.save(f'{OUT}/wh_pane.webp', quality=86, method=6); B.resize((512, 512), Image.LANCZOS).save(f'{MOB}/wh_pane.webp', quality=82, method=6)
def names():  # 14 m x 3.5 m. R the names, G ruled lines and what joins the names, B the first name and what is done in a second colour
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mt_tex.py')).read(); src = src[src.index('NAMES = ') + 8:]; first = [n for n in ast.literal_eval(src[:src.index(']') + 1]) if n]; L = open(os.environ['NAMES']).read().split('\n'); L = [l.strip() for l in L]; k = [i for i, l in enumerate(L) if l.startswith('#')]; big = [l for l in L[k[0] + 1:k[1]] if l]; gap = [l for l in L[k[1] + 1:] if l]; print(len(first), len(big), len(gap)); W, H = 4096, 1024
    for v, (f, px, cap) in enumerate((('brush', 33, 0), ('cin', 23, 1), (MONO, 23, 1), ('pip', 34, 0))):
        q = np.random.default_rng(v + 40); R, G, B = (Image.new('L', (W, H)) for _ in range(3)); D = [ImageDraw.Draw(m) for m in (R, G, B)]; hand = v in (0, 3); T = lambda s: s.upper() if cap else s.title() if s.isupper() else s
        def put(ch, s, x, y, p, a='lm', wmax=999):
            t = font(f, p); w = t.getlength(s)
            while w > wmax: p -= 1; t = font(f, p); w = t.getlength(s)
            if not hand: D[ch].text((x, y), s, font=t, fill=255, anchor=a); return w
            im = Image.new('L', (int(w) + 40, p * 2)); ImageDraw.Draw(im).text((20, p), s, font=t, fill=int(q.uniform(205, 255)), anchor='lm'); im = im.rotate(q.normal(0, .5), Image.BICUBIC); x0 = x - 20 - (w / 2 if a[0] == 'm' else 0); m = [R, G, B][ch]; bx = (int(x0), int(y - p + q.normal(0, 1.2))); m.paste(255, bx, im); return w
        x0 = 60; put(2, T(first[0]), x0 + 330, 74, int(px * 2.0), 'mm'); D[1].line([(x0, 124), (x0 + 660, 124)], fill=170, width=3); rest = first[1:]
        for i, n in enumerate(rest): c, l = i // 20, i % 20; put(0, T(n), x0 + 8 + c * 340, 160 + l * 42, px + 5, wmax=310)
        if v != 1: [D[1].line([(x0, 181 + l * 42), (x0 + 660, 181 + l * 42)], fill=60, width=2) for l in range(20)]
        X0, X1, rows, cols = 830, 3290, 26, 12; cw = (X1 - X0) / cols; dy = (H - 90) / rows  # one row that goes to and fro: every second line runs back
        for l in range(rows):
            y = 60 + l * dy; D[1].line([(X0 - 20, y + dy * .44), (X1 + 10, y + dy * .44)], fill=58, width=2)
            for c in range(cols):
                i = l * cols + (c if l % 2 == 0 else cols - 1 - c)
                if i >= len(big): continue
                x = X0 + (c + .5) * cw; w = min(put(0, T(big[i]), x, y, px - 3, 'mm', cw - 34), cw - 34); nx = x + cw / 2
                if c < cols - 1: D[1].line([(x + w / 2 + 5, y + 2), (nx - 4, y + 7), (nx + 4, y + 7), (nx + 12, y + 2)], fill=235, width=4 if hand else 3, joint='curve'); D[1].ellipse([nx - 6, y + 2, nx + 6, y + 12], fill=255)
            if l < rows - 1: xe = X1 + 6 if l % 2 == 0 else X0 - 16; D[1].line([(xe, y + 2), (xe + (10 if l % 2 == 0 else -10), y + dy / 2), (xe, y + dy)], fill=235, width=4, joint='curve')
        x2 = 3440
        for i, n in enumerate(gap): c, l = i // 16, i % 16; put(0, T(n), x2 + c * 300, 150 + l * 50, px + 2, wmax=285)
        D[1].line([(x2 - 60, 70), (x2 - 60, H - 40)], fill=255, width=8 if hand else 4); D[1].line([(x2, 100), (x2 + 590, 100)], fill=200, width=6 if hand else 3)
        a = np.stack([A_(m) / 255 for m in (R, G, B)], -1)
        if hand: a *= (.62 + .62 * noise(W, H, 2.2, v)[..., None]).clip(0, 1) if v == 0 else (.78 + .4 * noise(W, H, 5, v)[..., None]).clip(0, 1)
        im = I_(a * 255); im.save(f'{OUT}/wh_names{v}.webp', quality=84, method=6); im.resize((2048, 512), Image.LANCZOS).save(f'{MOB}/wh_names{v}.webp', quality=82, method=6); im.resize((2048, 512)).save(os.environ.get('PV', '/tmp') + f'/wh_names{v}.jpg'); print('names', v, os.path.getsize(f'{OUT}/wh_names{v}.webp') // 1024)
if __name__ == '__main__': [globals()[k]() for k in (sys.argv[1:] or ['cards', 'pane', 'names'])]
