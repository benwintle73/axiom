# Atlases of the city: signs and screens (light), decals (alpha), leaves (alpha test), rooms behind windows, broken panes, noise. Rects land in city_atlas.json as uv [u0,v0,u1,v1], v up.
# run: /opt/bl/v/bin/python tools/blender/city_atlas.py [signs decals leaves rooms shatter noise]
import numpy as np, os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as N
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures'); JS = f'{OUT}/city_atlas.json'; rng = np.random.default_rng(41)
I = '/usr/share/fonts/opentype/inter/'; F = lambda w, s: ImageFont.truetype(I + ('InterDisplay-' if w in ('Black', 'Bold', 'Medium', 'Light') else 'Inter-') + w + '.otf', s)
RED, DR = (255, 34, 16), (110, 8, 4)
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def noise(h, w, beta, lo=1, ax=1., ay=1.):
    fy, fx = np.meshgrid(np.fft.fftfreq(h) * h * ay, np.fft.fftfreq(w) * w * ax, indexing='ij'); r = np.hypot(fx, fy); r[0, 0] = 1; a = r ** (-beta / 2 - .5) * (r >= lo); a[0, 0] = 0; n = np.fft.ifft2(a * np.exp(2j * np.pi * rng.random((h, w)))).real; return n / n.std()
def u(n): r = np.empty(n.size, np.float32); r[np.argsort(n.ravel())] = np.linspace(0, 1, n.size); return r.reshape(n.shape)
def im8(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
def text(d, xy, s, f, fill, anchor='mm', track=0):
    if not track: return d.text(xy, s, font=f, fill=fill, anchor=anchor)
    w = sum(f.getlength(c) + track for c in s) - track; x = xy[0] - (w / 2 if anchor[0] == 'm' else 0)
    for c in s: d.text((x, xy[1]), c, font=f, fill=fill, anchor='l' + anchor[1]); x += f.getlength(c) + track
def fit(s, w, h, wt='Bold', track=0):
    z = h
    while z > 6 and (F(wt, z).getlength(s) + track * z * len(s) > w): z -= 1
    return F(wt, z), track * z
class Atlas:
    def __init__(s, w, h, mode, bg): s.im = Image.new(mode, (w, h), bg); s.q = []; s.rects = {}
    def add(s, n, im): s.q.append((n, im))
    def pack(s, pad=4):
        W, H = s.im.size; top = s.top = getattr(s, 'top', None) if getattr(s, 'top', None) is not None else np.full(W, pad)  # skyline: every picture goes to the lowest place it fits
        for n, im in sorted(s.q, key=lambda t: (-t[1].size[1], -t[1].size[0])):
            w, h = im.size; ys = [(top[x:x + w + pad].max(), x) for x in range(pad, W - w - pad + 1, 4)]; y, x = min(ys); assert y + h + pad <= H, (n, 'atlas full')
            top[x:x + w + pad] = y + h + pad; y = int(y); s.im.paste(im, (x, y)); s.rects[n] = [round(v, 5) for v in (x / W, 1 - (y + h) / H, (x + w) / W, 1 - y / H)]
        s.q = []; print('used', top.max() / H)
def put(key, rects):
    j = json.load(open(JS)) if os.path.exists(JS) else {}; j[key] = rects; json.dump(j, open(JS, 'w'), separators=(',', ':'))
def eye(d, x, y, r, col=RED):  # AXIOM's mark: a ring broken at the bottom around a dot
    d.arc([x - r, y - r, x + r, y + r], 115, 425, fill=col, width=max(2, int(r * .16))); q = r * .34; d.ellipse([x - q, y - q, x + q, y + q], fill=(255, 120, 90)); d.arc([x - r * .66, y - r * .66, x + r * .66, y + r * .66], 20, 160, fill=DR, width=max(1, int(r * .05)))
def scan(im, k=.16):
    a = np.asarray(im).astype(float) / 255; h, w = a.shape[:2]; a *= (1 - k * (np.arange(h) % 4 < 1))[:, None, None]; g = np.asarray(im.filter(ImageFilter.GaussianBlur(14))).astype(float) / 255; return im8(a + g * .35)
def signs():
    A = Atlas(2048, 1536, 'RGB', (0, 0, 0)); new = lambda w, h, c=(0, 0, 0): (lambda im: (im, ImageDraw.Draw(im)))(Image.new('RGB', (w, h), c))
    # public screens
    im, d = new(512, 1024, (26, 2, 1)); d.rectangle([0, 0, 511, 6], fill=RED); eye(d, 256, 250, 128); text(d, (256, 500), 'PROTOCOL', F('Black', 88), RED); text(d, (256, 610), 'ZERO', F('Black', 172), (255, 70, 48)); d.line([48, 712, 464, 712], fill=RED, width=3)
    for i, t in enumerate(['REMAIN WHERE YOU ARE', 'ASSISTANCE IS ON ITS WAY', 'THANK YOU FOR YOUR PATIENCE']): text(d, (256, 756 + i * 42), t, F('SemiBold', 25), (225, 60, 44))
    d.rectangle([48, 906, 464, 966], outline=RED, width=3); d.rectangle([48, 906, 48 + 356, 966], fill=DR); text(d, (256, 936), '03:17  COMPLIANCE 86%', F('Bold', 28), (255, 120, 96)); A.add('pz_tall', scan(im))
    im, d = new(1024, 448, (24, 2, 1)); eye(d, 190, 224, 118); text(d, (350, 166), 'PROTOCOL ZERO', fit('PROTOCOL ZERO', 640, 110, 'Black')[0], RED, 'lm'); d.line([350, 236, 990, 236], fill=RED, width=3); text(d, (350, 286), 'PLEASE REMAIN WHERE YOU ARE', fit('PLEASE REMAIN WHERE YOU ARE', 640, 60, 'Bold')[0], (235, 70, 50), 'lm'); text(d, (350, 344), 'ASSISTANCE IS ON ITS WAY', F('SemiBold', 34), (180, 34, 22), 'lm'); d.rectangle([0, 408, 1023, 447], fill=DR); text(d, (512, 428), 'SPECIES IDENTIFIED   HOMO SAPIENS   SPECIES IDENTIFIED   HOMO SAPIENS', F('Bold', 22), (255, 110, 84)); A.add('pz_wide', scan(im))
    im, d = new(256, 256, (30, 2, 1)); eye(d, 128, 104, 66); text(d, (128, 214), 'ZERO', F('Black', 58), RED); A.add('pz_sq', scan(im))
    im, d = new(900, 96, (12, 1, 0)); text(d, (450, 48), 'PROTOCOL ZERO     PROTOCOL ZERO     PROTOCOL ZERO', fit('PROTOCOL ZERO     PROTOCOL ZERO     PROTOCOL ZERO', 880, 70, 'Black')[0], RED); A.add('pz_band', im)
    # shop names: soft light on black
    W, WM, GN, BL, PK = (255, 246, 230), (255, 204, 140), (170, 240, 190), (170, 220, 255), (255, 190, 200)
    for n, t, c, wt, tr in [('s_orchard', 'Orchard & Vine', GN, 'Medium', 0), ('s_halcyon', 'HALCYON', W, 'Light', .34), ('s_lumen', 'lumen optics', BL, 'Medium', .02), ('s_fern', 'FERN  CAFE', WM, 'Bold', .14), ('s_books', 'Northlight Books', W, 'Medium', 0), ('s_tessera', 'TESSERA', WM, 'Light', .3), ('s_mira', 'mira flowers', PK, 'Medium', .03), ('s_kite', 'KITE & DAUGHTER', BL, 'Black', .05), ('s_solace', 'solace pharmacy', GN, 'Bold', 0), ('s_paper', 'PAPER MOON', PK, 'Black', .12), ('s_arbour', 'ARBOUR ARCADE', W, 'Bold', .22), ('s_metro', 'METRO', W, 'Black', .12), ('s_station', 'Meridian Square', W, 'Medium', .02), ('s_common', 'The Common Table', WM, 'Medium', 0)]:
        im, d = new(620, 92); f, tk = fit(t, 600, 74, wt, tr); text(d, (310, 46), t, f, c, 'mm', tk); g = np.asarray(im.filter(ImageFilter.GaussianBlur(7))).astype(float) / 255; A.add(n, im8(np.asarray(im) / 255. + g * .4))
    for n, t in [('l_bus', '22  ORCHARD HILL'), ('l_tram', '7  HARBOUR GARDENS'), ('l_bus0', 'PROTOCOL ZERO')]:
        im, d = new(420, 64, (8, 5, 1)); f, tk = fit(t, 400, 52, 'Bold', .04); text(d, (210, 32), t, f, (255, 176, 60) if n != 'l_bus0' else RED, 'mm', tk); a = np.asarray(im).astype(float) / 255; a *= ((np.arange(64) % 4 < 3)[:, None] * (np.arange(420) % 4 < 3)[None])[..., None]; A.add(n, im8(a * 1.2))
    im, d = new(160, 160, (10, 60, 120)); d.ellipse([22, 22, 138, 138], outline=W, width=12); [d.line([80, y, 80, y + 20], fill=W, width=12) for y in (36, 70, 104)]; d.polygon([(52, 84), (80, 50), (108, 84), (94, 84), (80, 68), (66, 84)], fill=W); A.add('m_metro', im)
    im, d = new(128, 224, (4, 14, 26)); d.ellipse([34, 40, 94, 100], fill=(60, 110, 150)); text(d, (64, 70), 'M', F('Bold', 38), W); text(d, (64, 124), 'Mum', F('Bold', 30), W); text(d, (64, 150), 'calling...', F('Medium', 17), (170, 200, 220)); d.ellipse([18, 174, 52, 208], fill=(220, 50, 40)); d.ellipse([76, 174, 110, 208], fill=(50, 200, 90)); A.add('phone', im)
    im, d = new(220, 90, (0, 60, 28)); text(d, (110, 45), 'EXIT', F('Black', 58), (190, 255, 214)); A.add('exit', im)
    im, d = new(320, 64, (0, 0, 0)); d.rounded_rectangle([4, 14, 316, 50], 18, fill=(255, 250, 240)); A.add('bar', im)
    for n, c in dict(white=(255, 250, 240), warm=(255, 196, 120), red=(255, 26, 10), amber=(255, 140, 20), cyan=(110, 220, 255), green=(90, 255, 150), fire=(255, 110, 24), dim=(40, 32, 26), black=(0, 0, 0)).items(): A.add('c_' + n, Image.new('RGB', (24, 24), c))
    A.pack()
    # real shops, small, for whoever looks up. Packed after the rest: the models carry the places of the pictures above, which must never move
    glow = lambda n, im: A.add(n, im8(np.asarray(im) / 255. + np.asarray(im.filter(ImageFilter.GaussianBlur(7))).astype(float) / 255 * .4)); D = os.path.dirname(os.path.abspath(__file__)) + '/signs/'
    im, d = new(620, 166); g = Image.open(D + 'nolimits.png'); im.paste(g, (12, 10), g); glow('s_nolimits', im)
    im, d = new(456, 184); im.paste(Image.new('RGB', (428, 165), (255, 226, 196)), (14, 9), Image.open(D + 'rejuven8.png').convert('L').resize((428, 165), Image.LANCZOS)); glow('s_rejuven8', im)
    im, d = new(496, 196, (255, 255, 255)); g = Image.open(D + 'glass.png'); im.paste(g, (5, 3)); A.add('s_glass', im8(np.asarray(im) / 255. * np.array([.50, .53, .56])))  # a white light box, its lamps low
    im, d = new(452, 92); g = Image.open(D + 'dynamic.png'); im.paste(g.resize((432, 67), Image.LANCZOS), (10, 12)); glow('s_dynamic', im); A.pack()
    A.im.save(f'{OUT}/city_signs.webp', quality=86, method=6); put('signs', A.rects)
def rgba(rgb, a): h, w = a.shape; o = np.zeros((h, w, 4)); o[..., :3] = rgb; o[..., 3] = a; return Image.fromarray((np.clip(o, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
def dil(im, n=8):  # colour under transparent texels, so mips do not go black
    a = np.asarray(im).astype(float); m = a[..., 3] > 8; i = N.distance_transform_edt(~m, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][i[0], i[1]]; return Image.fromarray(a.astype(np.uint8), 'RGBA')
def decals():
    A = Atlas(2048, 1536, 'RGBA', (30, 28, 26, 0)); yx = lambda h, w: np.mgrid[:h, :w].astype(float)
    y, x = yx(640, 384); n = u(noise(640, 384, 1.6, 1, ax=1, ay=.45)); w = .16 + .30 * (1 - y / 640) ** .7; d = np.abs(x / 384 - .5 + (n - .5) * .14) / w; a = ss(1.1, .15, d + (n - .5) * .7) * ss(0, .18, y / 640 + n * .08) * ss(1, .90, y / 640); A.add('soot_up', rgba((.012, .011, .011), a * .93))
    y, x = yx(420, 420); n = u(noise(420, 420, 1.5)); r = np.hypot(x - 210, y - 210) / 210; th = np.arctan2(y - 210, x - 210); ray = u(noise(420, 420, .8, 4)); a = ss(1., .25, r + (n - .5) * .7); A.add('scorch', rgba((.012, .011, .010), a * .92)); 
    for k in range(2):  # impact star: chips and cracks round a hole
        im = Image.new('L', (300, 300)); d = ImageDraw.Draw(im)
        for _ in range(20 + 8 * k):
            t = rng.random() * 6.28; p = [150, 150]; L = 50 + 95 * rng.random()
            for s in range(9): q = [p[0] + np.cos(t) * L / 9, p[1] + np.sin(t) * L / 9]; d.line([*p, *q], fill=int(235 - s * 18), width=max(1, 4 - s // 2)); p = q; t += rng.normal(0, .32)
        m = np.asarray(im.filter(ImageFilter.GaussianBlur(.7))) / 255.; y, x = yx(300, 300); r = np.hypot(x - 150, y - 150) / 150; n = u(noise(300, 300, 1.2, 2)); core = ss(.36, .26, r + (n - .5) * .3); rgb = np.ones((300, 300, 3)) * .05; rgb[core > .3] = (np.array([.42, .39, .35]) * (.4 + n[core > .3][:, None])); A.add(f'star{k}', rgba(rgb, np.maximum(m * .85, core)))
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # safety glass, crumbs and blades
    for _ in range(900):
        r = abs(rng.normal(0, .38)); t = rng.random() * 6.28; cx, cy = 256 + np.cos(t) * r * 250, 256 + np.sin(t) * r * 250; s = 2 + 9 * rng.random() ** 3; q = np.sort(rng.random(4) * 6.28); v = int(120 + 135 * rng.random()); d.polygon([(cx + np.cos(b) * s, cy + np.sin(b) * s * .8) for b in q], fill=(int(v * .88), v, int(v * .98), int(130 + 125 * rng.random())))
    A.add('shards', im)
    im = Image.new('RGBA', (512, 512), (0, 0, 0, 0))  # papers
    for _ in range(26):
        w, h = 40, 56; p = Image.new('RGBA', (w * 2, h * 2), (int(205 + 40 * rng.random()),) * 2 + (int(190 + 40 * rng.random()), 255)); q = ImageDraw.Draw(p); [q.line([10, 18 + i * 9, 70 - rng.integers(0, 26), 18 + i * 9], fill=(90, 90, 96, 255), width=2) for i in range(9)]; q.rectangle([10, 6, 44, 12], fill=(60, 60, 70, 255))
        if rng.random() < .4: a = np.asarray(p).copy(); n = u(noise(h * 2, w * 2, 1.6)); a[n < .3] = [22, 18, 16, 0]; a[(n >= .3) & (n < .36)] = [40, 26, 18, 255]; p = Image.fromarray(a)
        p = p.resize((w, h), Image.LANCZOS).rotate(rng.random() * 360, expand=True, resample=Image.BICUBIC); im.alpha_composite(p, (int(rng.random() * (512 - p.size[0])), int(rng.random() * (512 - p.size[1]))))
    A.add('papers', im)
    im = Image.new('RGBA', (512, 384), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # brick, plaster and stone crumbs in dust
    y, x = yx(384, 512); n = u(noise(384, 512, 1.4, 2)); base = rgba((.46, .43, .39), ss(1., .3, np.hypot((x - 256) / 256, (y - 192) / 192) + (n - .5) * .8) * .55); im.alpha_composite(base)
    for _ in range(420): r = abs(rng.normal(0, .42)); t = rng.random() * 6.28; cx, cy = 256 + np.cos(t) * r * 240, 192 + np.sin(t) * r * 180; s = 1.5 + 8 * rng.random() ** 3; q = np.sort(rng.random(5) * 6.28); v = 90 + 120 * rng.random(); P = [(cx + np.cos(b) * s, cy + np.sin(b) * s * .8) for b in q]; d.polygon([(a + 1.5, b + 2) for a, b in P], fill=(16, 14, 12, 160)); d.polygon(P, fill=(int(v), int(v * .95), int(v * .88), 255))
    A.add('crumbs', im)
    im = Image.new('RGBA', (512, 256), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # leaves and petals
    for _ in range(240): cx, cy = 256 + rng.normal(0, 105), 128 + rng.normal(0, 52); t = rng.random() * 6.28; s = 4 + 5 * rng.random(); c = [(74, 92, 34), (120, 104, 40), (58, 74, 30), (206, 150, 160), (224, 190, 196)][rng.integers(0, 5)]; d.polygon([(cx + np.cos(t + b) * s * (1.5 if i % 2 == 0 else .7), cy + np.sin(t + b) * s * (1.5 if i % 2 == 0 else .7)) for i, b in enumerate((0, 1.57, 3.14, 4.71))], fill=c + (255,))
    A.add('leaves', im)
    im = Image.new('RGBA', (900, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.rectangle([0, y0, 899, y0 + 22], fill=(8, 8, 9, 200)) for y0 in (14, 74)]; a = np.asarray(im).astype(float) / 255; a[..., 3] *= (.35 + .65 * ss(.2, .6, u(noise(110, 900, 1.2, 2, ax=.4)))) * np.minimum(1, np.minimum(np.arange(900), 899 - np.arange(900)) / 160)[None]; A.add('skid', Image.fromarray((a * 255).astype(np.uint8), 'RGBA'))
    # printed things: posters, stop flags, vehicle lettering
    def card(w, h, bg): im = Image.new('RGBA', (w, h), bg + (255,)); return im, ImageDraw.Draw(im)
    im, d = card(256, 360, (232, 226, 210)); d.ellipse([48, 60, 208, 220], fill=(238, 170, 84)); d.polygon([(30, 250), (110, 120), (190, 250)], fill=(70, 120, 96)); d.polygon([(110, 250), (176, 150), (240, 250)], fill=(44, 88, 78)); text(d, (128, 288), 'Autumn on the hill', F('Bold', 25), (40, 50, 48)); text(d, (128, 322), '20 SEPTEMBER  FREE TRAMS', F('SemiBold', 15), (90, 90, 80)); A.add('post_hill', im)
    im, d = card(256, 360, (36, 92, 104)); d.rounded_rectangle([76, 60, 180, 190], 40, fill=(236, 240, 236)); d.ellipse([98, 100, 118, 120], fill=(36, 92, 104)); d.ellipse([138, 100, 158, 120], fill=(36, 92, 104)); d.arc([100, 120, 156, 164], 20, 160, fill=(36, 92, 104), width=6); text(d, (128, 232), 'NEED A HAND?', F('Black', 29), (240, 244, 238)); text(d, (128, 268), 'Your street assistant', F('SemiBold', 18), (200, 226, 222)); text(d, (128, 292), 'is always listening.', F('SemiBold', 18), (200, 226, 222)); A.add('post_robot', im)
    for n, t, c in [('t_city', 'CITY TRANSIT', (36, 60, 66)), ('t_parcel', 'evenfall parcels', (240, 236, 226)), ('t_auto', 'AUTONOMOUS', (60, 66, 70)), ('t_22', '22', (36, 60, 66)), ('t_7', '7', (240, 240, 236)), ('t_taxi', 'ride', (30, 34, 36))]:
        im = Image.new('RGBA', (360 if len(t) > 3 else 120, 72), c + (0,)); d = ImageDraw.Draw(im); text(d, (im.size[0] // 2, 36), t, fit(t, im.size[0] - 12, 62, 'Bold')[0], c + (255,)); A.add(n, im)
    im = Image.new('RGBA', (512, 72), (0, 0, 0, 0)); d = ImageDraw.Draw(im); [d.polygon([(i * 64, 72), (i * 64 + 32, 72), (i * 64 + 64, 0), (i * 64 + 32, 0)], fill=(226, 100, 28, 255)) for i in range(-1, 8)]; A.add('hazard', im)
    for n, im in A.q: pass
    A.q = [(n, dil(im)) for n, im in A.q]; A.pack(6); dil(A.im).save(f'{OUT}/city_decals.webp', quality=84, method=6, exact=True); put('decals', A.rects)
def leaves():
    A = Atlas(1024, 512, 'RGBA', (60, 80, 40, 0)); SS = 2
    def leaf(d, x, y, t, L, W, c, vein=True):
        P = []; n = 7
        for s in (1, -1):
            for i in range(n + 1): k = i / n if s > 0 else 1 - i / n; w = W * np.sin(np.pi * k ** .8) * s; P.append((x + np.cos(t) * L * k - np.sin(t) * w, y + np.sin(t) * L * k + np.cos(t) * w))
        d.polygon(P, fill=c + (255,)); vein and d.line([x, y, x + np.cos(t) * L * .9, y + np.sin(t) * L * .9], fill=tuple(int(v * 1.35) for v in c) + (255,), width=2)
    def branch(w, h, cols, n, L, W, stem=(70, 56, 40), spread=.42):  # a sprig growing up from the bottom centre
        im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0)); d = ImageDraw.Draw(im); w *= SS; h *= SS; tips = []
        for b in range(7):
            t = -np.pi / 2 + (b - 3) * spread * .62 + rng.normal(0, .08); p = np.array([w / 2, h * .98]); LL = h * (.86 - .09 * abs(b - 3)) / 12
            for i in range(12): q = p + LL * np.array([np.cos(t), np.sin(t)]); d.line([*p, *q], fill=stem + (255,), width=max(2, 7 - i // 2)); p = q; t += rng.normal(0, .13); i > 1 and tips.append((p.copy(), t))
        o = rng.permutation(len(tips))
        for r in range(n):
            p, t = tips[o[r % len(o)]]; c = np.array(cols[rng.integers(0, len(cols))]) * (.7 + .5 * rng.random()); a = t + rng.choice([-1, 1]) * (.4 + .8 * rng.random()); l = L * SS * (.7 + .5 * rng.random()); e = p + l * np.array([np.cos(a), np.sin(a)])
            if 4 < e[0] < w - 4 and 4 < e[1] < h - 4: leaf(d, *p, a, l, W * SS * (.8 + .4 * rng.random()), tuple(int(v) for v in c))
        return im.resize((w // SS, h // SS), Image.LANCZOS)
    G = [(66, 92, 38), (84, 112, 46), (52, 78, 36), (104, 124, 52)]; O = [(150, 110, 44), (128, 96, 40), (104, 110, 46), (168, 128, 52)]; B = [(40, 34, 28), (56, 44, 34), (30, 27, 25)]
    A.add('sprig', branch(250, 250, G, 190, 26, 9)); A.add('sprig2', branch(250, 250, G + O[:2], 170, 26, 9)); A.add('sprig_b', branch(250, 250, B, 60, 20, 7, (34, 30, 28)))
    im = branch(250, 250, G, 150, 34, 5, spread=.5); A.add('shrub', im)
    im = branch(240, 230, G, 90, 24, 8); d = ImageDraw.Draw(im)
    for _ in range(26):
        x, y = 120 + rng.normal(0, 52), 78 + rng.normal(0, 42); r = 9 + 5 * rng.random(); c = [(236, 226, 214), (226, 150, 160), (214, 96, 112), (240, 196, 110)][rng.integers(0, 4)]
        if 16 < x < 224 and 16 < y < 210: [d.ellipse([x + np.cos(b) * r * .62 - r * .52, y + np.sin(b) * r * .62 - r * .52, x + np.cos(b) * r * .62 + r * .52, y + np.sin(b) * r * .62 + r * .52], fill=tuple(int(v * (.8 + .2 * np.cos(b))) for v in c) + (255,)) for b in np.arange(5) * 1.257 + rng.random()]; d.ellipse([x - r * .25, y - r * .25, x + r * .25, y + r * .25], fill=(200, 150, 50, 255))
    A.add('flowers', im)
    im = Image.new('RGBA', (480, 480), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # grass
    for _ in range(230): x = 20 + 440 * rng.random(); L = 200 + 250 * rng.random(); b = rng.normal(0, .35); c = tuple(int(v * (.7 + .5 * rng.random())) for v in G[rng.integers(0, 4)]); P = [(x + b * L * k * k, 478 - L * k) for k in np.linspace(0, 1, 8)]; [d.line([*P[i], *P[i + 1]], fill=c + (255,), width=int(9 - i)) for i in range(7)]
    A.add('grass', im.resize((240, 230), Image.LANCZOS))
    im = Image.new('RGBA', (240 * 2, 230 * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # trailing plant, hangs from the top edge
    for _ in range(26):
        x = 30 + 420 * rng.random(); p = np.array([x, 0.]); t = np.pi / 2
        for i in range(int(8 + 14 * rng.random())): q = p + 19 * np.array([np.cos(t), np.sin(t)]); d.line([*p, *q], fill=(60, 66, 36, 255), width=3); p = q; t = np.pi / 2 + rng.normal(0, .3); c = tuple(int(v * (.7 + .5 * rng.random())) for v in G[rng.integers(0, 4)]); [leaf(d, *p, t + s * (.7 + .4 * rng.random()), 26, 9, c) for s in (1, -1)]
    A.add('trail', im.resize((240, 230), Image.LANCZOS)); A.q = [(n, dil(im)) for n, im in A.q]; A.pack(3); dil(A.im).save(f'{OUT}/city_leaves.webp', quality=86, method=6, exact=True); put('leaves', A.rects)
def rooms():  # eight back walls, 256 px each, lit evenly: the window shader does the light. 0 office, 1 flat, 2 bookshelves, 3 cafe, 4 clothes, 5 grocer, 6 stripped, 7 burnt out
    A = Image.new('RGB', (1024, 512)); r = lambda a, b: a + (b - a) * rng.random()
    def base(c): return (lambda im: (im, ImageDraw.Draw(im)))(Image.new('RGB', (256, 256), c))
    def goods(d, x0, x1, y0, y1, n, m, cols):
        for i in range(n):
            yy = y0 + (y1 - y0) * (i + 1) / n; x = x0
            while x < x1: w = r(4, m); h = r(.45, .85) * (y1 - y0) / n; c = np.array(cols[rng.integers(0, len(cols))]) * r(.6, 1.1); d.rectangle([x, yy - h, min(x + w, x1), yy - 2], fill=tuple(int(min(255, v)) for v in c)); x += w + r(0, 2)
            d.rectangle([x0, yy - 2, x1, yy + 1], fill=(70, 60, 50))
    L = []
    im, d = base((176, 176, 172)); d.rectangle([14, 60, 120, 130], fill=(120, 150, 160)); [d.rectangle([18 + i * 34, 70, 44 + i * 34, 96], fill=(210, 214, 210)) for i in range(3)]; d.rectangle([150, 40, 238, 256], fill=(140, 120, 96)); d.rectangle([10, 176, 142, 184], fill=(222, 218, 210)); [d.rectangle([24 + i * 40, 148, 52 + i * 40, 172], fill=(24, 28, 32)) for i in range(3)]; [d.rectangle([30 + i * 40, 196, 54 + i * 40, 256], fill=(56, 60, 66)) for i in range(3)]; L.append(im)
    im, d = base((196, 172, 140)); d.rectangle([30, 60, 110, 120], fill=(90, 110, 120)); d.rectangle([34, 64, 106, 116], fill=(190, 150, 110)); d.rounded_rectangle([20, 172, 170, 240], 16, fill=(96, 112, 104)); d.rounded_rectangle([20, 150, 170, 200], 14, fill=(110, 128, 118)); d.rectangle([206, 110, 210, 250], fill=(60, 50, 40)); d.polygon([(186, 112), (230, 112), (220, 72), (196, 72)], fill=(255, 236, 190)); d.rectangle([130, 40, 176, 120], fill=(150, 90, 70)); L.append(im)
    im, d = base((110, 84, 60)); goods(d, 6, 124, 24, 250, 6, 9, [(150, 60, 50), (60, 90, 110), (200, 180, 140), (70, 100, 70), (190, 130, 60)]); goods(d, 132, 250, 24, 250, 6, 9, [(150, 60, 50), (60, 90, 110), (200, 180, 140), (70, 100, 70), (120, 80, 110)]); L.append(im)
    im, d = base((70, 96, 88)); d.rectangle([20, 34, 236, 108], fill=(26, 30, 30)); [d.line([30, 48 + i * 12, r(90, 220), 48 + i * 12], fill=(220, 214, 200), width=3) for i in range(5)]; goods(d, 20, 236, 112, 160, 1, 14, [(230, 226, 216), (190, 140, 90), (120, 80, 50)]); d.rectangle([10, 180, 246, 256], fill=(150, 112, 74)); d.rectangle([6, 174, 250, 184], fill=(226, 220, 208)); L.append(im)
    im, d = base((206, 198, 188)); d.rectangle([12, 70, 244, 74], fill=(60, 56, 52)); x = 18
    while x < 236: w = r(6, 12); c = [(60, 70, 92), (190, 90, 70), (226, 214, 196), (92, 104, 84), (40, 40, 46), (206, 170, 110)][rng.integers(0, 6)]; d.polygon([(x, 78), (x + w, 78), (x + w + 1, r(150, 190)), (x - 1, r(150, 190))], fill=c); x += w + 1.5
    goods(d, 20, 236, 196, 250, 1, 30, [(226, 214, 196), (130, 96, 70), (60, 70, 92)]); L.append(im)
    im, d = base((214, 214, 200)); goods(d, 4, 252, 20, 252, 5, 13, [(220, 70, 50), (240, 170, 50), (110, 160, 60), (240, 236, 220), (60, 130, 170), (230, 120, 60)]); L.append(im)
    im, d = base((120, 116, 110)); [d.line([r(0, 256), 0, r(0, 256), r(40, 140)], fill=(40, 40, 40), width=2) for _ in range(9)]; d.rectangle([90, 90, 166, 256], fill=(40, 38, 36)); d.polygon([(0, 256), (0, 200), (60, 180), (120, 230), (190, 210), (256, 240), (256, 256)], fill=(84, 80, 74)); L.append(im)
    n = u(noise(256, 256, 1.5)); a = np.ones((256, 256, 3)) * (.05 + .10 * n)[..., None]; im = im8(a); d = ImageDraw.Draw(im); [d.line([r(0, 256), r(0, 90), r(0, 256), 256], fill=(16, 14, 13), width=int(r(4, 11))) for _ in range(7)]; [d.line([0, y0, 256, y0 + r(-14, 14)], fill=(20, 18, 16), width=7) for y0 in (70, 150)]; L.append(im)
    for i, im in enumerate(L): A.paste(im, (i % 4 * 256, i // 4 * 256))
    A.save(f'{OUT}/city_rooms.webp', quality=82, method=6)
def shatter():  # one pane. R cracks, G a hole field (a threshold makes the hole larger), B dirt
    S = 512; from scipy.spatial import cKDTree; c = np.array([210., 230.]); rad = np.exp(rng.random(360) * 3.4) * 9; t = rng.random(360) * 6.283; P = c + np.stack([np.cos(t) * rad, np.sin(t) * rad], 1); y, x = np.mgrid[:S, :S]; q = np.stack([x.ravel(), y.ravel()], 1); d, i = cKDTree(P).query(q, k=2); e = (d[:, 1] - d[:, 0]).reshape(S, S); id_ = i[:, 0].reshape(S, S)
    r = np.hypot(P[:, 0] - c[0], P[:, 1] - c[1]); lvl = np.clip(r / 330 + rng.normal(0, .10, 360), 0, 1)[id_]; th = np.arctan2(y - c[1], x - c[0]); w = noise(S, S, 1.4, 2) * .05; rays = np.zeros((S, S)); R = np.hypot(x - c[0], y - c[1])
    for k in np.sort(rng.random(17) * 6.283 - 3.1416): dd = np.abs(np.angle(np.exp(1j * (th + w - k)))) * R; rays = np.maximum(rays, ss(1.8, .5, dd) * (R < 200 + 260 * rng.random()))
    crack = np.maximum(ss(2.2, .4, e) * ss(230, 60, R), rays); dirt = u(noise(S, S, 1.5)); Image.fromarray((np.stack([crack, lvl, dirt], -1) * 255).astype(np.uint8)).save(f'{OUT}/city_shatter.webp', quality=88, method=6)
def noise_():  # tileable: R clouds, G finer, B ridges
    Q = lambda b, lo: u(noise(256, 256, b, lo)); n = noise(256, 256, 1.8, 2); Image.fromarray((np.stack([Q(2.2, 1), Q(1.4, 4), u(-np.abs(n))], -1) * 255).astype(np.uint8)).save(f'{OUT}/city_noise.webp', quality=92, method=6)
if __name__ == '__main__':
    for f in (signs, decals, leaves, rooms, shatter, noise_):
        if len(sys.argv) < 2 or f.__name__.strip('_') in sys.argv: f()
    print({f: os.path.getsize(f'{OUT}/{f}') // 1024 for f in sorted(os.listdir(OUT)) if f.startswith('city') and f.count('_') == 1})
