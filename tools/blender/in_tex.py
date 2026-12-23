# Inside textures: tiling sets (in_<name>_a/_n/_o.webp), sign atlas (glows), decal atlas, leaf atlas and the floor map.
# Stone, metal, paint, wood, fabric and wall tile are the city's (city_textures.py). ORM: r = bare, g = roughness, b = metal.
# run: node tools/dev/level/dump_layout.mjs /tmp/layout.json; /opt/bl/v/bin/python tools/blender/in_tex.py [/tmp/layout.json] [sets signs decals leaf ground]
import numpy as np, os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as N
from scipy.spatial import cKDTree
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures'); S = 1024; rng = np.random.default_rng(89)
I = '/usr/share/fonts/opentype/inter/InterDisplay-'; FB, FD, FR, FL = I + 'ExtraBold.otf', I + 'SemiBold.otf', I + 'Regular.otf', I + 'Light.otf'; FM = '/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-Bold.ttf'; F = lambda p, s: ImageFont.truetype(p, int(s))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def u(n): r = np.empty(n.size, np.float32); r[np.argsort(n.ravel())] = np.linspace(0, 1, n.size); return r.reshape(n.shape)
def spec(beta, lo=1, hi=1e9, ax=1., ay=1., h=S, w=S):
    fx, fy = np.meshgrid(np.fft.fftfreq(w) * w * ax, np.fft.fftfreq(h) * h * ay); r = np.hypot(fx, fy); r[0, 0] = 1; a = r ** (-beta / 2 - .5) * (r >= lo) * (r <= hi); a[0, 0] = 0
    n = np.fft.ifft2(a * np.exp(2j * np.pi * rng.random((h, w)))).real; return (n - n.mean()) / n.std()
def cells(n, s=S):
    p = rng.random((n, 2)) * s; P = np.concatenate([p + [i * s, j * s] for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[:s, :s]
    d, i = cKDTree(P).query(np.stack([x.ravel(), y.ravel()], 1), k=2, workers=2); return d[:, 0].reshape(s, s), d[:, 1].reshape(s, s), (i[:, 0] % n).reshape(s, s)
def mix(a, b, t): return a + (b - a) * (t[..., None] if np.ndim(t) == 2 else t)
def C(*c): return np.array(c, float)[None, None] * np.ones((S, S, 1))
def im8(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def blur(a, s): return N.gaussian_filter(a, s, mode='wrap')
def scratch(n, lmax, w=1, curve=1.5):
    im = Image.new('L', (S, S)); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rng.random(2) * S; a = rng.normal(0, curve); l = rng.random() ** 2 * lmax; v = int(80 + 175 * rng.random())
        for ox in (-S, 0, S):
            for oy in (-S, 0, S): d.line([x + ox, y + oy, x + ox + np.cos(a) * l, y + oy + np.sin(a) * l], fill=v, width=w)
    return np.asarray(im) / 255.
def save(name, alb, h, rough, metal=0, bare=0, k=1., sz=None, q=80, nq=82):
    o = np.ones((S, S)); rs = lambda im: im.resize((sz, sz), Image.LANCZOS) if sz else im; rs(im8(alb)).save(f'{OUT}/in_{name}_a.webp', quality=q, method=5)
    rs(im8(np.stack([bare * o, rough * o, metal * o], -1))).save(f'{OUT}/in_{name}_o.webp', quality=68, method=5)
    if h is not None: gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * k; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * k; n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); rs(im8(n * .5 + .5)).save(f'{OUT}/in_{name}_n.webp', quality=nq, method=5)
    print(name, np.round(np.asarray(alb).reshape(-1, alb.shape[-1]).mean(0), 3))
def sets():
    yy, xx = np.mgrid[:S, :S]; big, mid, fine = u(spec(1.8, 1)), u(spec(1.1, 5)), u(spec(.3, 80))
    # slab: 2.4 m of floor, terrazzo in 1.2 m slabs with thin joints
    f1, f2, ix = cells(9000); r, r2 = rng.random((2, 9000)); chp = ss(.3, 2.4, f2 - f1) * (r[ix] > .45); tone = np.array([.0, .05, -.04, .02])[(xx // 512) + 2 * (yy // 512)]; j = np.minimum(np.minimum(xx % 512, 511 - xx % 512), np.minimum(yy % 512, 511 - yy % 512)); jo = ss(3.2, 1.6, j); wear = ss(.5, .95, big)
    v = .66 + tone + (big - .5) * .10 + (fine - .5) * .03; a = np.stack([v, v * .985, v * .96], -1); a = mix(a, mix(C(.36, .37, .38), C(.86, .84, .80), r2[ix]), chp * .55); a = mix(a, a * C(.62, .57, .50), wear * .45); a = mix(a, C(.16, .15, .14), jo * .85); sc = scratch(160, 140); a = mix(a, a * .72, sc * .6)
    save('slab', a, -jo * 4 + (chp - .5) * .25 - sc * .5, .26 + wear * .26 + (mid - .5) * .14 + jo * .4 + sc * .1, k=.9)
    # craze: 3 m of laminated safety glass that has gone to pieces and stayed up. r = crazing, g = dust caked on it, b = where the fire outside shines through
    f1, f2, ix = cells(2600); g1, g2, _ = cells(120); w = u(spec(1.6, 1)); a = np.maximum(ss(2.2, .4, f2 - f1) * ss(.25, .7, w), ss(3, .5, g2 - g1)); glow = ss(.35, .95, u(spec(1.9, 1))) * (.75 + .25 * u(spec(1., 4))) * (1 - .55 * rng.random(2600)[ix]); im8(np.stack([a, u(spec(1.4, 1)), glow], -1)).resize((512, 512), Image.LANCZOS).save(f'{OUT}/in_craze.webp', quality=80, method=5)
# ---------------------------------------------------------------- atlases
class Atlas:
    def __init__(s, w, h, mode): s.w, s.h, s.im, s.r, s.q = w, h, Image.new(mode, (w, h), (0,) * len(mode)), {}, []
    def add(s, n, im): s.q.append((n, im))
    def pack(s, pad=6):
        x = y = 0; rh = 0
        for n, im in sorted(s.q, key=lambda t: (-t[1].height, -t[1].width)):
            w, h = im.size
            if x + w + pad > s.w: x, y, rh = 0, y + rh + pad, 0
            assert y + h <= s.h, f'atlas full at {n}'
            if im.mode == 'RGB': s.im.paste(im.resize((w + 6, h + 6)), (x, y))  # bleed
            s.im.paste(im, (x + 3 if im.mode == 'RGB' else x, y + 3 if im.mode == 'RGB' else y)); o = 3 if im.mode == 'RGB' else 0; s.r[n] = [round((x + o + .5) / s.w, 5), round(1 - (y + o + h - .5) / s.h, 5), round((x + o + w - .5) / s.w, 5), round(1 - (y + o + .5) / s.h, 5)]; x += w + pad + 4; rh = max(rh, h + 6)
        print('used', y + rh, 'of', s.h); return s.im
RED, WH, CY, AM, GN, WARM = (255, 38, 24), (236, 244, 248), (96, 214, 236), (255, 176, 74), (70, 220, 140), (255, 206, 150)
def T(d, xy, s, f, fill=(255, 255, 255), a='lm', tr=0):
    if not tr: return d.text(xy, s, font=f, fill=fill, anchor=a)
    w = sum(f.getlength(c) + tr for c in s) - tr; x = xy[0] - (w / 2 if a[0] == 'm' else w if a[0] == 'r' else 0)
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor='l' + a[1]); x += f.getlength(c) + tr
def new(w, h, c=(0, 0, 0)): im = Image.new('RGB' if len(c) == 3 else 'RGBA', (w, h), c); return im, ImageDraw.Draw(im)
dim = lambda c, k: tuple(int(v * k) for v in c)
def scan(im, k=.1): a = np.asarray(im).astype(float); a[::3] *= 1 - k; return Image.fromarray(a.astype(np.uint8))
def eye(d, x, y, r, c=RED):  # AXIOM's mark: a ring open at the top with a point in it
    d.arc([x - r, y - r, x + r, y + r], -60, 240, fill=c, width=max(2, int(r * .14))); d.ellipse([x - r * .26, y - r * .26, x + r * .26, y + r * .26], fill=c)
def grad(w, h, a, b): t = np.linspace(0, 1, h)[:, None, None]; return Image.fromarray((np.array(a)[None, None] * (1 - t) + np.array(b)[None, None] * t + np.zeros((h, w, 3))).astype(np.uint8))
def zero(w, h, kind=0):
    im = grad(w, h, (60, 4, 3), (24, 1, 1)); d = ImageDraw.Draw(im); k = min(w / 512, h / 288) if w >= h else w / 288
    if kind == 0: eye(d, w / 2, h * .33, h * .17); T(d, (w / 2, h * .66), 'PROTOCOL ZERO', F(FB, 54 * k), WH, 'mm', 3 * k); T(d, (w / 2, h * .82), 'PLEASE REMAIN WHERE YOU ARE', F(FD, 21 * k), (255, 130, 110), 'mm', 2 * k); d.rectangle([0, 0, w - 1, 5 * k], fill=RED); d.rectangle([0, h - 6 * k, w - 1, h - 1], fill=RED)
    if kind == 1: eye(d, w / 2, h * .28, w * .23); T(d, (w / 2, h * .545), 'PROTOCOL', F(FB, 44 * k), WH, 'mm', 2); T(d, (w / 2, h * .675), 'ZERO', F(FB, 84 * k), WH, 'mm', 4); T(d, (w / 2, h * .80), 'Thank you for', F(FD, 24 * k), (255, 150, 130), 'mm'); T(d, (w / 2, h * .855), 'your patience', F(FD, 24 * k), (255, 150, 130), 'mm'); d.rectangle([0, 0, w - 1, 8], fill=RED)
    if kind == 2: eye(d, h * .6, h / 2, h * .28); T(d, (h * 1.15, h / 2), 'PROTOCOL ZERO', F(FB, h * .5), WH, 'lm', 3)
    return scan(im)
def signs():
    A = Atlas(2048, 2048, 'RGB'); A.add('pz', zero(512, 288)); A.add('pzv', zero(288, 512, 1)); A.add('pzs', zero(512, 80, 2))
    dep = [('1', 'Riverside Park', '2 min'), ('1', 'Orchard Gate', '6 min'), ('2', 'Skyway North', '7 min'), ('2', 'Old Mint', '11 min')]; col = {'1': (0, 150, 140), '2': (235, 120, 50), '3': (120, 110, 220)}
    im, d = new(704, 256, (6, 10, 14)); d.rectangle([0, 0, 703, 43], fill=(16, 26, 34)); T(d, (16, 23), 'Departures', F(FD, 27), WH); T(d, (688, 23), '03:17', F(FD, 27), AM, 'rm')
    for i, (l, n, t) in enumerate(dep): y = 70 + i * 51; d.rounded_rectangle([16, y - 19, 56, y + 19], 8, fill=col[l]); T(d, (36, y), l, F(FB, 28), WH, 'mm'); T(d, (76, y), n, F(FD, 34), WH); T(d, (688, y), t, F(FD, 34), AM, 'rm')
    A.add('dep', scan(im)); im = grad(704, 256, (70, 5, 4), (34, 2, 2)); d = ImageDraw.Draw(im); d.rectangle([0, 0, 703, 43], fill=(150, 14, 8)); T(d, (16, 23), 'All services', F(FD, 27), WH); T(d, (688, 23), '03:17', F(FD, 27), WH, 'rm')
    for i, n in enumerate(['PROTOCOL ZERO', 'PROTOCOL ZERO', 'PROTOCOL ZERO', 'Thank you for your patience']): T(d, (20, 70 + i * 51), n, F(FB if i < 3 else FD, 36), (255, 96, 74) if i < 3 else WH, 'lm', 2); i < 3 and T(d, (688, 70 + i * 51), 'ended', F(FD, 34), (255, 150, 130), 'rm')
    A.add('dep_r', scan(im))
    # line map: three lines on a pale lightbox
    im, d = new(1000, 360, (214, 222, 220)); d.rectangle([0, 0, 999, 45], fill=(24, 40, 46)); T(d, (18, 24), 'Civic Metro', F(FD, 28), WH); T(d, (982, 24), 'You are at Linden Square', F(FD, 24), WH, 'rm'); K = (30, 40, 44)
    L = {'1': [(60, 110), (190, 110), (330, 110), (500, 200), (660, 200), (800, 200), (940, 200)], '2': [(90, 310), (240, 310), (380, 310), (500, 200), (620, 100), (760, 100), (930, 100)], '3': [(150, 210), (330, 210), (500, 200), (640, 300), (790, 300), (930, 300)]}
    nm = {'1': ['Fernhill', 'Glasshouse', 'Ashgrove', '', 'Old Library', 'Riverside Park', 'Weir'], '2': ['Orchard Gate', 'Mill Lane', 'Canal Steps', '', 'Old Mint', 'Observatory', 'Skyway North'], '3': ['Botanic', 'St Agnes', '', 'Exchange', 'Long Meadow', 'Harbourside']}
    for k in L: d.line(L[k], fill=col[k], width=13, joint='curve')
    for k in L:
        for (x, y), n in zip(L[k], nm[k]): d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=(250, 250, 250), outline=K, width=4); n and T(d, (x, y - 24), n, F(FD, 18), K, 'mm')
    d.ellipse([478, 178, 522, 222], fill=(250, 250, 250), outline=K, width=7); T(d, (500, 246), 'Linden Square', F(FB, 23), K, 'mm'); A.add('map', im)
    for n, w, t, c, bg in [('exit', 300, 'Way out', WH, (8, 104, 62)), ('plat', 420, 'Platforms 1 and 2', WH, (16, 30, 36)), ('sq', 420, 'Linden Square', WH, (16, 30, 36)), ('lift', 300, 'Service lift', WH, (16, 30, 36)), ('nis', 420, 'Not in service', AM, (8, 7, 5)), ('open24', 256, 'OPEN', (255, 170, 190), (10, 2, 4)), ('secu', 420, 'SECURITY', WH, (18, 60, 96)), ('lift_g', 200, 'G', AM, (8, 7, 5)), ('gate_w', 420, 'WAIT  Pressure equalising', AM, (8, 7, 5)), ('scan', 420, 'STAND STILL', CY, (3, 12, 16))]:
        im, d = new(w, 80, bg); T(d, (w / 2, 41), t, F(FB if n in ('open24', 'secu', 'lift_g', 'scan') else FD, 50 if len(t) < 14 else 36 if len(t) < 20 else 29), c, 'mm', 2); A.add(n, im)
    # advertising: a city that was happy an hour ago
    im = grad(288, 512, (250, 196, 150), (226, 110, 92)); d = ImageDraw.Draw(im); d.ellipse([64, 90, 224, 250], fill=(255, 236, 200)); [d.polygon([(0, 512), (0, 330 + i * 40), (90, 290 + i * 50), (180, 340 + i * 38), (288, 300 + i * 48), (288, 512)], fill=dim((120, 70, 84), 1 - i * .25)) for i in range(4)]; T(d, (144, 40), 'Skyway North', F(FB, 34), (90, 40, 46), 'mm'); T(d, (144, 470), 'Up there by breakfast', F(FD, 22), (255, 236, 220), 'mm'); A.add('ad_sky', im)
    im = grad(288, 512, (236, 242, 242), (196, 214, 214)); d = ImageDraw.Draw(im); eye(d, 144, 170, 62, (40, 130, 150)); T(d, (144, 300), 'Good morning.', F(FL, 40), (40, 60, 66), 'mm'); T(d, (144, 346), 'How can I help?', F(FL, 30), (40, 60, 66), 'mm'); T(d, (144, 470), 'AXIOM', F(FB, 26), (40, 60, 66), 'mm', 9); A.add('ad_ax', im)
    im = grad(288, 512, (30, 74, 62), (14, 38, 34)); d = ImageDraw.Draw(im)
    for i in range(46): a = rng.random() * 6.28; r = 95 * rng.random() ** .5; x, y = 144 + r * np.cos(a), 190 + r * np.sin(a) * .9; q = 13 + 14 * rng.random(); d.ellipse([x - q, y - q, x + q, y + q], fill=[(244, 164, 176), (255, 214, 130), (240, 240, 226), (232, 104, 96)][i % 4])
    T(d, (144, 356), 'Plant one.', F(FB, 40), WH, 'mm'); T(d, (144, 404), 'Ten million trees', F(FD, 24), (190, 220, 200), 'mm'); T(d, (144, 434), 'and counting', F(FD, 24), (190, 220, 200), 'mm'); A.add('ad_tree', im)
    im = grad(512, 288, (255, 226, 160), (255, 184, 150)); d = ImageDraw.Draw(im); [d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=c) for x, y, c in [(rng.random() * 512, rng.random() * 288, [(240, 90, 100), (80, 170, 190), (255, 255, 255), (250, 160, 60)][i % 4]) for i in range(60)]]; T(d, (256, 110), 'SIX TODAY!', F(FB, 82), (190, 50, 70), 'mm', 2); T(d, (256, 200), 'Little Orbit has the cake', F(FD, 32), (120, 50, 60), 'mm'); A.add('six', im)
    # screens
    im, d = new(256, 192, (8, 26, 34)); T(d, (128, 34), 'Linden Square', F(FD, 24), WH, 'mm'); [(d.rounded_rectangle([14 + (i % 2) * 118, 58 + (i // 2) * 60, 122 + (i % 2) * 118, 108 + (i // 2) * 60], 8, fill=c), T(d, (68 + (i % 2) * 118, 84 + (i // 2) * 60), t, F(FD, 20), WH, 'mm')) for i, (t, c) in enumerate([('Single', (0, 130, 122)), ('Day', (0, 130, 122)), ('Family', (0, 130, 122)), ('Help', (60, 80, 90))])]; A.add('tick', im)
    im = grad(160, 288, (24, 34, 60), (10, 12, 26)); d = ImageDraw.Draw(im); d.ellipse([48, 56, 112, 120], fill=(240, 180, 120)); T(d, (80, 88), 'M', F(FB, 36), (90, 40, 20), 'mm'); T(d, (80, 146), 'Mum', F(FD, 32), WH, 'mm'); T(d, (80, 176), 'calling', F(FD, 18), (170, 180, 210), 'mm'); d.ellipse([22, 216, 66, 260], fill=(220, 60, 60)); d.ellipse([94, 216, 138, 260], fill=(60, 190, 110)); A.add('mum', im)
    im, d = new(384, 256, (2, 4, 5))
    for i in range(4):
        x, y = (i % 2) * 192, (i // 2) * 128; a = u(spec(1.4, 1, h=122, w=186)) * .22 + .10; g = Image.fromarray((np.stack([a * .8, a, a * 1.05], -1) * 255).astype(np.uint8)); q = ImageDraw.Draw(g); q.polygon([(0, 121), (60, 50), (126, 50), (185, 121)], fill=(58, 74, 78)); q.rectangle([60, 14, 126, 50], fill=(22, 30, 32)); [q.rectangle([92 + k * 14 - i * 6, 40, 97 + k * 14 - i * 6, 62], fill=(12, 14, 15)) for k in range(3)]; i == 2 and q.rectangle([0, 0, 185, 121], fill=(90, 8, 6)); q.text((8, 100), f'CAM {i + 3}   03:17', font=F(FM, 13), fill=(200, 220, 220)); im.paste(g, (x + 3, y + 3))
    A.add('cctv', scan(im, .25)); im, d = new(256, 160, (4, 14, 18)); [d.line([(x, 80 + 50 * np.sin(x * .05) * np.exp(-((x - 128) / 70) ** 2)), (x + 3, 80 + 50 * np.sin((x + 3) * .05) * np.exp(-((x - 125) / 70) ** 2))], fill=CY, width=3) for x in range(10, 246, 3)]; T(d, (14, 20), 'PRESSURE  1.00', F(FM, 18), CY); T(d, (14, 142), 'SEAL OK', F(FM, 18), GN); A.add('press', im)
    im, d = new(256, 96, (18, 10, 3)); d.rectangle([0, 0, 255, 95], fill=(255, 176, 90)); d.rectangle([8, 8, 247, 87], fill=(90, 44, 12)); [d.line([22 + i * 7.1, 26, 22 + i * 7.1, 40 if i % 5 else 52], fill=(255, 206, 140), width=2) for i in range(31)]; d.line([168, 14, 168, 80], fill=(255, 60, 30), width=4); [T(d, (22 + i * 35.5, 68), str(88 + i * 4), F(FD, 17), (255, 206, 140), 'mm') for i in range(7)]; A.add('dial', im)
    im, d = new(200, 200, (10, 13, 15)); [d.rounded_rectangle([14 + (i % 3) * 60, 10 + (i // 3) * 47, 62 + (i % 3) * 60, 50 + (i // 3) * 47], 8, fill=(38, 74, 84)) for i in range(12)]; [T(d, (38 + (i % 3) * 60, 31 + (i // 3) * 47), '123456789*0#'[i], F(FD, 26), CY, 'mm') for i in range(12)]; A.add('keys', im)
    im, d = new(160, 160, (4, 6, 7)); d.ellipse([20, 20, 140, 140], outline=(240, 240, 230), width=9); d.polygon([(80, 44), (112, 84), (48, 84)], fill=(240, 240, 230)); A.add('btn_up', im)
    for n, c in (('ar_g', GN), ('ar_x', RED)): im, d = new(120, 120, (3, 5, 6)); (d.polygon([(60, 14), (102, 62), (74, 62), (74, 106), (46, 106), (46, 62), (18, 62)], fill=c) if n == 'ar_g' else (d.line([24, 24, 96, 96], fill=c, width=18), d.line([96, 24, 24, 96], fill=c, width=18))); A.add(n, im)
    a = u(spec(1.6, 1, h=256, w=256)); y = np.linspace(0, 1, 256)[:, None]; k = .25 + .75 * ss(.2, .9, a); A.add('moon', im8(np.stack([.46 * k, .66 * k, 1. * k], -1))); g = np.exp(-((np.mgrid[:256, :256][0] - 190) / 70.) ** 2) * (.35 + .65 * a); A.add('ember', im8(np.stack([g, g * .42, g * .10], -1)))
    im, d = new(300, 200, (252, 214, 150)); A.add('warmbox', grad(128, 128, (255, 226, 180), (240, 170, 100)))
    for n, c in dict(red=RED, white=(255, 255, 255), cool=(200, 224, 255), cyan=CY, amber=AM, green=GN, warm=WARM, pink=(255, 130, 160), black=(0, 0, 0)).items(): A.add('c_' + n, Image.new('RGB', (30, 30), c))
    im = A.pack(); json.dump(A.r, open('/tmp/in_signs.json', 'w')); im.save(f'{OUT}/in_signs.webp', quality=84, method=6); return A.r
def crackim(s, n, seed, col=(20, 19, 18), wide=5):
    r = np.random.default_rng(seed); im = Image.new('RGBA', (s, s), (*col, 0)); d = ImageDraw.Draw(im); c = s / 2
    def go(x, y, a, l, w):
        while l > 0 and w > .6:
            st = r.uniform(.02, .05) * s; x2, y2 = x + np.cos(a) * st, y + np.sin(a) * st; d.line([x, y, x2, y2], fill=(*col, 235), width=max(1, int(w))); x, y = x2, y2; a += r.normal(0, .42); l -= st; w *= .93
            if r.random() < .22: go(x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.1), l * .55, w * .6)
    [go(c, c, i * 6.283 / n + r.normal(0, .3), s * r.uniform(.45, .8), wide) for i in range(n)]; return im
def star(s, seed, rays=15):  # impact in laminated glass
    r = np.random.default_rng(seed); im = Image.new('RGBA', (s, s), (225, 238, 240, 0)); d = ImageDraw.Draw(im); c = s / 2; an = np.sort(r.random(rays) * 6.283); w = (225, 238, 240)
    for a in an: d.line([(c + np.cos(a + r.normal(0, .03)) * q * s * .48, c + np.sin(a + r.normal(0, .03)) * q * s * .48) for q in np.linspace(0, r.uniform(.6, 1), 6)], fill=(*w, 200), width=2)
    for k in range(9): R = s * .035 * (k + 1) ** 1.22; [d.line([c + np.cos(a) * R * m, c + np.sin(a) * R * m, c + np.cos(b) * R * m2, c + np.sin(b) * R * m2], fill=(*w, 170 - k * 13), width=2) for a, b, m, m2 in zip(an, np.roll(an, -1), r.uniform(.85, 1.15, rays), r.uniform(.85, 1.15, rays)) if r.random() < .75]
    d.ellipse([c - s * .02, c - s * .02, c + s * .02, c + s * .02], fill=(*w, 240)); return im
def decals():
    A = Atlas(2048, 2048, 'RGBA'); K, W = (26, 30, 34, 255), (240, 240, 234, 255); A.add('crackA', crackim(320, 7, 3, wide=6)); A.add('crackB', crackim(320, 4, 9, wide=8)); A.add('star', star(384, 5)); A.add('starB', star(256, 8, 11))
    def soft(n, h, w, c, k, th=.35, be=1.6): a = np.zeros((h, w, 4)); y, x = np.mgrid[:h, :w]; r = np.hypot(x / w * 2 - 1, y / h * 2 - 1) + (u(spec(be, 1, h=h, w=w)) - .5) * .8; a[..., :3] = np.array(c) / 255 * (.8 + .4 * u(spec(1., 2, h=h, w=w)))[..., None]; a[..., 3] = ss(.95, th, r) * k * ss(1., .86, np.maximum(np.abs(x / w * 2 - 1), np.abs(y / h * 2 - 1))); A.add(n, im8(a))
    soft('soot', 256, 256, (10, 9, 9), .9); soft('dust', 256, 256, (176, 166, 150), .72, .2); soft('stain', 256, 256, (48, 40, 32), .55)
    def scat(n, cnt, f, s=320, sd=1):
        r = np.random.default_rng(sd); im = Image.new('RGBA', (s * 2, s * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i in range(cnt): q = r.normal(0, .20, 2); f(d, r, s + np.clip(q[0], -.46, .46) * s * 2, s + np.clip(q[1], -.46, .46) * s * 2, i)
        A.add(n, im.resize((s, s), Image.LANCZOS))
    def poly(d, r, x, y, q, c, n=4): a = np.sort(r.random(n) * 6.283); d.polygon([(x + q * np.cos(t), y + q * np.sin(t) * r.uniform(.5, 1)) for t in a], fill=c)
    scat('gravel', 900, lambda d, r, x, y, i: poly(d, r, x, y, 2 + 9 * r.random() ** 3, tuple(int(v * r.uniform(.6, 1.1)) for v in (158, 152, 142)) + (255,), 6), sd=2)
    scat('shards', 420, lambda d, r, x, y, i: poly(d, r, x, y, 3 + 15 * r.random() ** 3, [(190, 214, 216, 210), (130, 158, 162, 200), (235, 246, 248, 235)][i % 3], 4), sd=3)
    scat('petals', 150, lambda d, r, x, y, i: d.ellipse([x - 8, y - 5 - 5 * r.random(), x + 8, y + 5], fill=[(236, 150, 164, 255), (244, 226, 214, 255), (214, 92, 96, 255), (96, 124, 70, 255)][i % 4]), sd=4)
    scat('confetti', 240, lambda d, r, x, y, i: poly(d, r, x, y, 8, [(236, 96, 104, 255), (84, 176, 196, 255), (250, 200, 80, 255), (246, 246, 240, 255), (130, 190, 110, 255)][i % 5], 4), sd=5)
    def paper(sd, sz=(150, 200)):
        r = np.random.default_rng(sd); im, d = new(*sz, (226, 224, 214, 255)); d.rectangle([14, 16, 14 + sz[0] * .5, 26], fill=(60, 90, 100, 255)); [d.rectangle([14, 44 + i * 13, 14 + int(r.uniform(.4, .8) * sz[0]), 49 + i * 13], fill=(120, 120, 116, 255)) for i in range(int((sz[1] - 60) / 13))]; return im
    im = Image.new('RGBA', (420, 420), (0, 0, 0, 0)); r = np.random.default_rng(12)
    for i in range(13): p = paper(i).resize((74, 100), Image.LANCZOS).rotate(r.uniform(0, 360), expand=True, resample=Image.BICUBIC); im.alpha_composite(p, (int(r.uniform(0, 420 - p.width)), int(r.uniform(0, 420 - p.height))))
    A.add('papers', im); A.add('paper', paper(40))
    # names and wayfinding: cut letters, unlit
    for n, t, f, c, s in [('fable', 'Fable & Thread', FL, W, 92), ('bloom', 'Bloom Room', FL, (232, 236, 220, 255), 92), ('tilda', 'TILDA SHOES', FB, (240, 210, 180, 255), 76), ('orbit', 'Little Orbit', FB, (255, 206, 96, 255), 92), ('cloth', 'COMMON CLOTH', FD, W, 72), ('morrow', 'morrow home', FB, (170, 220, 226, 255), 84), ('ink', 'Inkwell & Daughter', FD, (238, 224, 196, 255), 74), ('secname', 'SECURITY', FB, W, 88), ('tower', 'LINDEN TOWER', FL, (70, 60, 48, 255), 88), ('civic', 'CIVIC METRO', FB, W, 88), ('linden', 'LINDEN SQUARE', FB, W, 88)]:
        f_ = F(f, s); w = int(f_.getlength(t) + 4 * len(t)) + 20; im, d = new(w, 112, (*c[:3], 0)); T(d, (10, 56), t, f_, c, 'lm', 4); A.add(n, im)
    # enamel plates and notices
    im, d = new(640, 128, (0, 96, 92, 255)); d.rectangle([0, 0, 639, 14], fill=W); d.rectangle([0, 113, 639, 127], fill=W); T(d, (320, 65), 'LINDEN SQUARE', F(FB, 66), W, 'mm', 5); A.add('station', im)
    im, d = new(256, 64, (236, 188, 40, 255)); T(d, (128, 33), 'STAND CLEAR', F(FB, 33), K, 'mm', 1); A.add('clear', im); im, d = new(256, 256, (236, 188, 40, 255)); d.polygon([(128, 34), (228, 210), (28, 210)], outline=K, width=14); T(d, (128, 158), '!', F(FB, 96), K, 'mm'); A.add('warn', im)
    im, d = new(512, 64, (232, 184, 38, 255)); [d.polygon([(x, 64), (x + 32, 64), (x + 64, 0), (x + 32, 0)], fill=K) for x in range(-64, 512, 64)]; A.add('hazard', im)
    for n, a, b, c in [('arm', 'ARMOURY', 'Pulse charges. Two-person rule.', (34, 44, 52, 255)), ('flood', 'FLOOD GATE 2', 'Do not stop between the doors', (232, 184, 38, 255)), ('lock', 'SECURITY AIRLOCK', 'One group at a time', (222, 230, 232, 255)), ('slift', 'SERVICE LIFT', 'Staff only. 2 400 kg', (222, 226, 226, 255)), ('callp', 'CALL', 'Lift to platforms', (222, 226, 226, 255))]:
        i = W if sum(c[:3]) < 300 else K; im, d = new(420, 128, c); d.rounded_rectangle([5, 5, 414, 122], 10, outline=i, width=4); T(d, (210, 50), a, F(FB, 42 if len(a) < 14 else 35), i, 'mm', 1); T(d, (210, 95), b, F(FD, 21), i, 'mm'); A.add(n, im)
    for i, t in enumerate(['1', '2', 'G', 'P']): im, d = new(120, 120, (0, 0, 0, 0)); d.ellipse([2, 2, 118, 118], fill=(0, 96, 92, 255)); T(d, (60, 61), t, F(FB, 74), W, 'mm'); A.add('n' + t, im)
    im, d = new(160, 320, (0, 0, 0, 0)); d.polygon([(80, 8), (150, 120), (106, 120), (106, 312), (54, 312), (54, 120), (10, 120)], fill=(236, 236, 226, 200)); A.add('arrow', im)
    # stock: book spines, boxed goods, fascia of drawers
    im, d = new(640, 150, (30, 22, 16, 255)); x = 2; r = np.random.default_rng(7)
    while x < 632: w = int(r.integers(9, 26)); h = int(r.integers(96, 142)); c = [(168, 72, 60), (58, 92, 110), (212, 190, 150), (74, 104, 78), (196, 148, 70), (92, 70, 104), (226, 222, 210), (40, 46, 54)][int(r.integers(8))]; d.rectangle([x, 150 - h, x + w, 150], fill=(*c, 255)); d.rectangle([x + 3, 150 - h + 14, x + w - 3, 150 - h + 14 + h * .4], fill=(*[min(255, int(v * 1.35)) for v in c], 255)); x += w + 1 + int(r.random() < .1) * 14
    A.add('books', im); im, d = new(640, 150, (36, 34, 34, 255)); x = 4
    while x < 610: w, h = int(r.integers(44, 84)), int(r.integers(70, 136)); c = [(236, 120, 96), (90, 176, 190), (248, 204, 96), (240, 236, 226), (150, 120, 190), (120, 186, 130)][int(r.integers(6))]; d.rectangle([x, 150 - h, x + w, 150], fill=(*c, 255)); d.ellipse([x + w * .25, 150 - h * .75, x + w * .75, 150 - h * .75 + w * .5], fill=(255, 250, 240, 255)); d.rectangle([x + 6, 150 - h * .3, x + w - 6, 150 - h * .3 + 7], fill=(60, 50, 60, 255)); x += w + 4
    A.add('boxes', im)
    # mosaic for the platform wall: river, trees, sun, in 8 px glass tiles
    w, h = 1000, 200; im = Image.new('RGB', (125, 25)); d = ImageDraw.Draw(im); [d.line([0, y, 124, y], fill=(int(226 - y * 3), int(214 - y * 1.5), 190)) for y in range(25)]; d.ellipse([84, 2, 96, 14], fill=(238, 150, 70)); d.polygon([(0, 16), (20, 9), (44, 14), (70, 8), (98, 13), (124, 7), (124, 24), (0, 24)], fill=(90, 146, 130)); d.polygon([(0, 24), (0, 21), (30, 18), (64, 21), (100, 17), (124, 20), (124, 24)], fill=(38, 112, 140)); [(d.line([x, 8, x, 19], fill=(110, 74, 50)), d.ellipse([x - 4, 2, x + 4, 11], fill=c)) for x, c in ((12, (52, 116, 80)), (27, (76, 138, 84)), (52, (230, 140, 150)), (75, (52, 116, 80)), (110, (76, 138, 84)))]
    a = np.asarray(im).astype(float) * (1 + rng.normal(0, .10, (25, 125, 1))); a = a.repeat(8, 0).repeat(8, 1); g = np.mgrid[:h, :w]; a[(g[0] % 8 == 0) | (g[1] % 8 == 0)] = 120; dr = rng.random((25, 125)).repeat(8, 0).repeat(8, 1) < .025; a[dr] = (140, 134, 122); A.add('mosaic', Image.fromarray(np.dstack([np.clip(a, 0, 255), np.full((h, w), 255)]).astype(np.uint8)))
    im = A.pack(); json.dump(A.r, open('/tmp/in_decals.json', 'w')); im.save(f'{OUT}/in_decals.webp', quality=82, method=6, exact=True); return A.r
def leaf():  # four cards: broad leaves, fern, blossom, trailing ivy
    r = np.random.default_rng(3); H = 512; im = Image.new('RGBA', (H * 2, H * 2), (60, 90, 50, 0))
    def lf(d, x, y, a, l, w, c): t = np.linspace(0, 1, 9); s = np.sin(t * np.pi) ** .8 * w; P = [(x + np.cos(a) * q * l - np.sin(a) * k, y + np.sin(a) * q * l + np.cos(a) * k) for q, k in zip(t, s)] + [(x + np.cos(a) * q * l + np.sin(a) * k, y + np.sin(a) * q * l - np.cos(a) * k) for q, k in zip(t[::-1], s[::-1])]; d.polygon(P, fill=c); d.line([x, y, x + np.cos(a) * l, y + np.sin(a) * l], fill=tuple(min(255, int(v * 1.35)) for v in c[:3]) + (255,), width=2)
    G = lambda: tuple(int(v * r.uniform(.65, 1.2)) for v in (74, 112, 58)) + (255,)
    for k in range(4):
        t = Image.new('RGBA', (H, H), (60, 90, 50, 0)); d = ImageDraw.Draw(t)
        if k == 0: [lf(d, 256 + r.normal(0, 60), 300 + r.normal(0, 80), r.uniform(0, 6.28), r.uniform(80, 150), r.uniform(20, 34), G()) for _ in range(46)]
        if k == 1:
            for i in range(9):
                a = -np.pi / 2 + (i - 4) * .26; x, y = 256., 500.
                for q in range(22): x += np.cos(a) * 20; y += np.sin(a) * 20; a += (i - 4) * .016; L = 60 * (1 - q / 24); [lf(d, x, y, a + s * 1.2, L, 7, G()) for s in (-1, 1)]
        if k == 2: [lf(d, 256 + r.normal(0, 90), 300 + r.normal(0, 90), r.uniform(0, 6.28), r.uniform(50, 90), 16, G()) for _ in range(36)]; [[(lf(d, x, y, j * 1.257 + o, 34, 13, c)) for j in range(5)] + [d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(250, 214, 110, 255))] for x, y, o, c in [(256 + r.normal(0, 95), 240 + r.normal(0, 95), r.random(), [(238, 156, 172, 255), (248, 232, 224, 255), (226, 104, 112, 255)][i % 3]) for i in range(24)]]
        if k == 3:
            for i in range(8): x, y = 40 + i * 62., 0.; n = int(r.integers(9, 24)); [(lf(d, x + (dx := np.sin(q * .5 + i) * 10), y + q * 21, r.uniform(.2, 2.9), r.uniform(28, 46), 13, G())) for q in range(n)]
        im.paste(t, ((k % 2) * H, (k // 2) * H))
    a = np.asarray(im).astype(float); m = a[..., 3:] > 128; b = np.where(m, a[..., :3], 0); w = m.astype(float)
    bl = np.stack([N.gaussian_filter(b[..., i], 6) for i in range(3)], -1) / np.maximum(N.gaussian_filter(w[..., 0], 6)[..., None], 1e-3); a[..., :3] = np.where(m, a[..., :3], np.where(N.gaussian_filter(w[..., 0], 6)[..., None] > .01, bl, (60, 90, 50))); Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{OUT}/in_leaf.webp', quality=80, method=6, exact=True)
def ground(lay):  # r = gravel/dust cover, g = contact shade, b = tone. one strip per inside zone, 4 px per metre is plenty: x -22..22, z -223..42
    B = json.load(open(lay))['boxes']; k = 4; w, h = 44 * k, 265 * k; z, x = np.mgrid[:h, :w]; x = (x + .5) / k - 22; z = (z + .5) / k - 223; ao = np.ones((h, w)); du = np.zeros((h, w))
    for b in B:
        if b['y'] - b['hy'] > .3 or b['kind'] in ('front',): continue
        c, s = np.cos(b['yaw']), np.sin(b['yaw']); dx, dz = x - b['x'], z - b['z']; lx, lz = np.abs(dx * c - dz * s) - b['hx'], np.abs(dx * s + dz * c) - b['hz']; d = np.hypot(np.maximum(lx, 0), np.maximum(lz, 0)); ao *= 1 - .55 * np.exp(-d / .35) * min(1, b['hy'] * 1.5); 
        if b['kind'] in ('rubble', 'lobbyFront'): du = np.maximum(du, np.exp(-d / (1.6 if b['kind'] == 'rubble' else .9)))
    du = np.where(z > 28, np.maximum(du, .45), np.where((z < -196), np.maximum(du, .22), np.maximum(du, .12))); du *= .6 + .8 * u(spec(1.5, 3, h=h, w=w)); im8(np.stack([du, ao, .5 + .5 * (u(spec(1.7, 6, h=h, w=w)) - .5)], -1)).save(f'{OUT}/in_ground.webp', quality=90, method=6)
if __name__ == '__main__':
    A = sys.argv[1:]; lay = next((a for a in A if a.endswith('.json')), None); W = [a for a in A if not a.endswith('.json')]; go = lambda n: not W or n in W; f = f'{OUT}/in_atlas.json'; R = json.load(open(f)) if os.path.exists(f) else {}
    if go('sets'): sets()
    if go('signs'): R['signs'] = signs()
    if go('decals'): R['decals'] = decals()
    if go('leaf'): leaf()
    if go('ground') and lay: ground(lay)
    json.dump(R, open(f, 'w'), separators=(',', ':'))
