# Textures of the bridge half of chapter 11: scanned surfaces (CC0, Poly Haven) toned down to one another, and one sheet of signs, plates, posters, machine faces and dirt.
# PH=folder of <name>_a/_n/_o.jpg FONTS=folder of @expo-google-fonts packages (Noto Sans / Serif JP, OFL) /opt/bl/v/bin/python tools/blender/tk_tex.py [sets|cards]
import sys, os, glob, json, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter; import sg_tex as Q; from in_tex import Atlas
from scipy import ndimage as N
OUT, MOB, FD = Q.OUT, Q.MOB, os.environ.get('FONTS', ''); save_ = Image.Image.save; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def ph(src, name, **k):
    def sv(im, p, *a, **q): return save_(im, p.replace('/sg_', '/tk_') if isinstance(p, str) else p, *a, **q)
    Image.Image.save = sv
    try: Q.ph(src, name, **k)
    finally: Image.Image.save = save_
def sets():
    ph('gravel_floor_02', 'ball', gain=.17, sat=.7, nk=2.2); ph('granite_tile_04', 'plaza', gain=.21, sat=.18, nk=1.6); ph('concrete_wall_008', 'wall', gain=.36, sat=.35, nk=1.5); ph('grey_plaster_02', 'plas', gain=.36, sat=.5, nk=1.3)
    ph('green_metal_rust', 'iron', gain=.55, sat=0, nk=1.4, bare=lambda a: N.gaussian_filter(ss(.02, .16, a[..., 0] - a[..., 1] + .06), 1.)); ph('corrugated_iron_02', 'corr', gain=.5, sat=0, nk=1.5, metal=.5); ph('painted_metal_shutter', 'shut', gain=.5, sat=.1, nk=1.4, metal=.3)
    ph('rectangular_facade_tiles', 'tile', gain=.5, sat=0, nk=1.5); ph('leafy_grass', 'lawn', gain=.085, sat=1.25, nk=1.4); ph('metal_plate', 'tread', gain=.30, sat=.1, nk=1.3, metal=.6)
F = {}
def font(px, w='700Bold', serif=False):
    k = (px, w, serif)
    if k not in F: F[k] = ImageFont.truetype(sorted(glob.glob(f"{FD}/*noto-{'serif' if serif else 'sans'}-jp*/package/{w}/*.ttf"))[0], px)
    return F[k]
rnd = np.random.default_rng(11)
def board(w, h, bg): return Image.new('RGBA', (w, h), bg)
def text(im, s, xy, px, col, w='700Bold', serif=False, anchor='mm', vert=False, gap=1.06, track=0):
    d = ImageDraw.Draw(im); f = font(px, w, serif)
    if vert:  # one below the other; the long-vowel stroke stands up
        x, y = xy; n = len(s); y0 = y - (n - 1) * px * gap / 2
        for i, c in enumerate(s):
            if c == 'ー': t = Image.new('RGBA', (px * 2, px * 2), (0, 0, 0, 0)); ImageDraw.Draw(t).text((px, px), c, font=f, fill=col, anchor='mm'); t = t.rotate(-90).transpose(Image.FLIP_LEFT_RIGHT); im.alpha_composite(t, (int(x - px), int(y0 + i * px * gap - px)))
            else: d.text((x, y0 + i * px * gap), c, font=f, fill=col, anchor='mm')
    elif track:
        W = sum(d.textlength(c, font=f) for c in s) + track * (len(s) - 1); x = xy[0] - W / 2
        for c in s: d.text((x, xy[1]), c, font=f, fill=col, anchor='lm'); x += d.textlength(c, font=f) + track
    else: d.text(xy, s, font=f, fill=col, anchor=anchor)
    return im
def lightbox(im, k=.25, edge=.6):  # tubes behind acrylic: brighter in two bands, dirt along the edge
    a = np.asarray(im).astype(np.float32); h, w = a.shape[:2]; y, x = np.mgrid[:h, :w]; u, v = x / w, y / h; t = u if h > w else v; g = 1 - k + k * (np.exp(-((t - .28) / .14) ** 2) + np.exp(-((t - .72) / .14) ** 2)); e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); g *= edge + (1 - edge) * ss(0, min(w, h) * .12, e); n = N.gaussian_filter(rnd.random((h, w)), 9); n = (n - n.min()) / np.ptp(n); a[..., :3] *= (g * (.86 + .2 * n))[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def neon(w, h, draw, col, r=9):  # glass tubes on a dark tin back: white core, coloured glow
    t = Image.new('L', (w, h), 0); draw(ImageDraw.Draw(t)); a = np.asarray(t).astype(np.float32) / 255; g = N.gaussian_filter(a, r); g2 = N.gaussian_filter(a, r * 3); c = np.array(col) / 255.; core = N.gaussian_filter(a, 1.) ; o = c * (g * 1.7 + g2 * .8)[..., None] + (core ** 2)[..., None] * (.55 + .45 * c) + np.array([.012, .012, .016]); return Image.fromarray((np.clip(np.dstack([o, np.ones((h, w))]), 0, 1) * 255).astype(np.uint8))
def outline(s, px, w, h, vert=False, width=5, serif=False):
    def f(d):
        im = d._image; big = Image.new('RGBA', (w, h), (0, 0, 0, 0)); text(big, s, (w / 2, h / 2), px, (255, 255, 255, 255), '900Black', serif, vert=vert); a = np.asarray(big)[..., 3] > 128; i = N.binary_erosion(a, iterations=2); j = N.binary_erosion(a, iterations=2 + width); im.paste(255, (0, 0), Image.fromarray(((i & ~j) * 255).astype(np.uint8)))
    return f
def plate(s, w, h, bg, fg, px, border=None, vert=False, sub=None, wt='700Bold', r=10, serif=False, wear=.5, track=0):  # enamel or acrylic plate, chipped and washed out by rain
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([1, 1, w - 2, h - 2], r, fill=bg)
    if border: d.rounded_rectangle([7, 7, w - 8, h - 8], max(1, r - 4), outline=border, width=max(2, h // 40))
    text(im, s, (w / 2, h / 2 if not sub else h * .40), px, fg, wt, serif, vert=vert, track=track)
    if sub: text(im, sub, (w / 2, h * .78), int(px * .42), fg, '500Medium')
    a = np.asarray(im).astype(np.float32).copy(); y, x = np.mgrid[:h, :w]; n = N.gaussian_filter(rnd.random((h, w)), (14, 2.)); n = (n - n.min()) / np.ptp(n); m = N.gaussian_filter(rnd.random((h, w)), 6); m = (m - m.min()) / np.ptp(m); k = 1 - wear * .55 * ss(.55, .9, n) * (y / h) - wear * .3 * ss(.6, .95, m); a[..., :3] *= k[..., None]; rust = ss(.80, .90, m) * wear; a[..., :3] = a[..., :3] * (1 - rust[..., None]) + np.array([70, 38, 22]) * rust[..., None]; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def led(s, w, h, col, px):  # dot matrix
    t = Image.new('L', (w // 6, h // 6), 0); ImageDraw.Draw(t).text((w // 12, h // 12), s, font=font(px // 6, '700Bold'), fill=255, anchor='mm'); a = np.asarray(t) / 255.; a = (a > .42) * 1.; A = np.kron(a, np.ones((6, 6)))[:h, :w]; y, x = np.mgrid[:A.shape[0], :A.shape[1]]; d = np.hypot(x % 6 - 2.5, y % 6 - 2.5); q = ss(3.0, 1.6, d); o = np.array(col) / 255 * (A * q + .02 * q)[..., None] + .008; o = np.pad(o, ((0, h - A.shape[0]), (0, w - A.shape[1]), (0, 0)), constant_values=.01); return Image.fromarray((np.clip(np.dstack([o, np.ones((h, w))]), 0, 1) * 255).astype(np.uint8))
def noise(w, h, s, seed=0): n = N.gaussian_filter(np.random.default_rng(seed).random((h, w)), s, mode='wrap'); return (n - n.min()) / np.ptp(n)
def rgba(c, a): h, w = a.shape; o = np.zeros((h, w, 4)); o[..., :3] = c; o[..., 3] = a; return Image.fromarray((np.clip(o, 0, 1) * 255).astype(np.uint8))
def pinball(w, h, seed):  # one machine: glass field with a picture, pins, rails and lamps, tray and knob below
    r = np.random.default_rng(seed); K = 3; im = Image.new('RGB', (w * K, h * K), (16, 14, 20)); d = ImageDraw.Draw(im, 'RGBA'); W, H = w * K, h * K; hue = [(236, 40, 96), (40, 150, 240), (250, 170, 30), (160, 60, 230), (30, 200, 130), (240, 80, 30)][seed % 6]; h2 = [(250, 210, 60), (240, 240, 255), (250, 60, 60), (60, 230, 240)][seed % 4]
    fh = int(H * .70); d.rectangle([0, 0, W, fh], fill=tuple(int(c * .55) for c in hue))
    for i in range(26): a = i / 26 * 6.283; d.pieslice([W / 2 - W, fh * .45 - W, W / 2 + W, fh * .45 + W], math.degrees(a), math.degrees(a) + 6.9, fill=(*[int(c * .85) for c in (hue if i % 2 else h2)], 255))
    R = W * .455; cy = fh * .5; d.ellipse([W / 2 - R, cy - R * 1.04, W / 2 + R, cy + R * 1.04], fill=(30, 22, 50), outline=(240, 220, 150), width=K * 2)
    for i in range(5): q = R * (.94 - i * .16); d.ellipse([W / 2 - q, cy - q, W / 2 + q, cy + q], fill=tuple(int(a * (1 - i / 5) + b * i / 5) // (3 if i < 2 else 2) for a, b in zip(hue, h2)))
    s = R * .50; d.rounded_rectangle([W / 2 - s, cy - s * .8, W / 2 + s, cy + s * .55], 8, fill=(8, 14, 40), outline=(250, 240, 200), width=K)
    for i, c in enumerate('777' if seed % 5 == 0 else ''.join(str(int(r.integers(1, 9))) for _ in range(3))): d.text((W / 2 + (i - 1) * s * .62, cy - s * .12), c, font=font(int(s * .8), '900Black'), fill=((250, 60, 60), (255, 220, 70), (90, 220, 255))[(i + seed) % 3], anchor='mm')
    for i in range(170):  # pins
        a, q = r.uniform(0, 6.283), R * math.sqrt(r.uniform(.42, .92)); x, y = W / 2 + q * math.cos(a), cy + q * math.sin(a); d.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(250, 240, 210))
    for i in range(22): a = i / 22 * 6.283; x, y = W / 2 + R * 1.0 * math.cos(a), cy + R * 1.04 * math.sin(a); d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(255, 250, 220))
    for x, y in ((.08, .06), (.92, .06), (.08, .94), (.92, .94)): d.ellipse([W * x - 14, fh * y - 14, W * x + 14, fh * y + 14], fill=h2)
    d.rectangle([0, fh, W, H], fill=(46, 44, 52)); d.rounded_rectangle([W * .06, fh + H * .02, W * .94, fh + H * .11], 10, fill=(90, 88, 96)); d.rounded_rectangle([W * .10, fh + H * .03, W * .78, fh + H * .085], 8, fill=(20, 19, 22)); [d.ellipse([W * (.12 + .02 * (i % 30)) - 5, fh + H * (.052 + .012 * (i // 30)) - 5, W * (.12 + .02 * (i % 30)) + 5, fh + H * (.052 + .012 * (i // 30)) + 5], fill=(200, 204, 210)) for i in range(74)]
    d.rounded_rectangle([W * .10, fh + H * .15, W * .66, H * .97], 12, fill=(24, 23, 27)); d.ellipse([W * .72, fh + H * .14, W * .96, fh + H * .14 + W * .24], fill=(180, 184, 190), outline=(60, 60, 66), width=4); d.ellipse([W * .78, fh + H * .14 + W * .06, W * .90, fh + H * .14 + W * .18], fill=hue); return im.resize((w, h), Image.LANCZOS).convert('RGBA')
def ticket(w, h):  # face of a ticket machine
    im = board(w, h, (188, 192, 194, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w, h * .10], fill=(28, 66, 124)); text(im, '展望台入口', (w / 2, h * .05), int(h * .055), 'white'); d.rounded_rectangle([w * .08, h * .15, w * .70, h * .42], 6, fill=(12, 34, 58)); [d.rounded_rectangle([w * (.11 + .19 * (i % 3)), h * (.18 + .075 * (i // 3)), w * (.28 + .19 * (i % 3)), h * (.24 + .075 * (i // 3))], 3, fill=((70, 150, 210), (90, 180, 150), (200, 160, 70))[i // 3]) for i in range(9)]
    d.rounded_rectangle([w * .76, h * .17, w * .93, h * .30], 5, fill=(36, 38, 42)); d.rectangle([w * .79, h * .22, w * .90, h * .235], fill=(90, 220, 120)); d.rounded_rectangle([w * .14, h * .50, w * .54, h * .56], 4, fill=(20, 21, 24)); d.rounded_rectangle([w * .62, h * .49, w * .90, h * .58], 5, fill=(26, 27, 30)); d.rounded_rectangle([w * .10, h * .66, w * .90, h * .78], 8, fill=(44, 46, 50)); d.rounded_rectangle([w * .16, h * .69, w * .84, h * .755], 6, fill=(16, 17, 19)); return im
def poster(w, h, kind):
    y, x = np.mgrid[:h, :w] / float(w); r = np.random.default_rng(7 + kind)
    if kind == 0:  # jellyfish in deep water
        o = np.stack([.01 + .03 * (1 - y / (h / w)), .10 + .20 * (1 - y * w / h), .26 + .42 * (1 - y * w / h)], -1)
        for _ in range(9):
            cx, cy, s = r.uniform(.1, .9), r.uniform(.15, .85) * h / w, r.uniform(.06, .20); dx, dy = (x - cx) / s, (y - cy) / s; bell = ss(1.05, .80, np.hypot(dx, dy * 1.25)) * ss(.36, .26, dy); rim = np.exp(-((np.hypot(dx, dy * 1.25) - .9) / .07) ** 2) * ss(.36, .26, dy); ten = sum(np.exp(-((dx - q - .10 * np.sin(dy * 3.1 + q * 9)) / .035) ** 2) for q in np.linspace(-.7, .7, 8)) * ss(.2, .4, dy) * ss(3.4, .6, dy); o += (bell * .20 + rim * .5 + ten * .20)[..., None] * np.array([.75, .85, 1.])
        im = Image.fromarray((np.clip(np.dstack([o, np.ones((h, w))]), 0, 1) * 255).astype(np.uint8)); text(im, '水族館', (w * .5, h * .90), int(w * .17), (240, 250, 255, 255), '500Medium', True, track=int(w * .03))
    else:  # star trails over a dome
        cx, cy = .5, .62 * h / w; q = np.hypot(x - cx, y - cy); a = np.arctan2(y - cy, x - cx); o = np.stack([.02 + .05 * y, .02 + .03 * y, .08 + .10 * y], -1)
        for k in range(120): R_, a0, l, b = r.uniform(.03, 1.3), r.uniform(-3.14, 3.14), r.uniform(.3, .6), r.uniform(.2, 1.); m = np.exp(-((q - R_) / .0022) ** 2) * (((a - a0) % 6.283) < l); o += (m * b)[..., None] * np.array([1, .92 + .08 * r.random(), .75 + .25 * r.random()])
        dome = ss(.301, .297, np.hypot(x - .5, (y - .84 * h / w) * 1.1)) * (y < .84 * h / w); o = o * (1 - dome[..., None]) + dome[..., None] * np.array([.02, .02, .05]); im = Image.fromarray((np.clip(np.dstack([o, np.ones((h, w))]), 0, 1) * 255).astype(np.uint8)); text(im, 'プラネタリウム', (w * .5, h * .91), int(w * .105), (246, 240, 255, 255), '500Medium', True)
    return im
def mesh_(w, h, kind):  # expanded metal, open lattice
    y, x = np.mgrid[:h, :w]; a = np.minimum(np.abs(((x / 32 + y / 32) % 1) - .5), np.abs(((x / 32 - y / 32) % 1) - .5)); return rgba((.42, .43, .42), ss(.40, .44, .5 - a + .0) if kind else ss(.09, .05, a))
def cards():
    A = Atlas(2048, 2048, 'RGBA'); add = A.add; W_, K_ = (255, 255, 255, 255), (18, 18, 20, 255)
    B = lambda s, w, h, bg, fg, px, **k: lightbox(text(board(w, h, bg), s, (w / 2, h / 2), px, fg, k.pop('wt', '900Black'), **k))
    add('chubo', B('厨房用品', 150, 560, (246, 240, 222, 255), (168, 24, 20, 255), 122, vert=True)); add('shoku', B('食品サンプル', 150, 700, (250, 214, 50, 255), (30, 26, 24, 255), 108, vert=True)); add('hocho', B('包丁', 160, 330, (24, 40, 84, 255), W_, 128, vert=True, serif=True)); add('gyomu', B('業務用', 420, 130, (176, 28, 24, 255), W_, 104)); add('chubo2', B('厨房用品', 620, 130, (22, 92, 64, 255), (252, 246, 220, 255), 106, track=24)); add('shoku2', B('食品サンプル', 620, 110, (240, 236, 226, 255), (190, 40, 30, 255), 88)); add('eigyo', B('営業中', 130, 330, (252, 248, 236, 255), (196, 30, 26, 255), 92, vert=True))
    add('pachi', neon(1000, 210, outline('パチンコ', 190, 1000, 210, width=6), (255, 60, 110))); add('pachiv', neon(180, 700, outline('パチンコ', 158, 180, 700, True, 5), (80, 200, 255))); add('shin', B('新台入替', 560, 120, (236, 60, 40, 255), (255, 236, 70, 255), 104)); add('glyph', neon(260, 260, lambda d: [d.ellipse([16 + i * 34, 16 + i * 34, 244 - i * 34, 244 - i * 34], outline=255, width=7) for i in range(3)], (255, 170, 50)))
    add('nishi', plate('西浅草', 330, 96, (24, 60, 128, 255), W_, 66, W_)); add('bunden', plate('分電盤', 200, 64, (236, 234, 224, 255), K_, 44)); add('sumida', plate('隅田川', 520, 150, (232, 232, 224, 255), (20, 50, 110, 255), 104, (20, 50, 110, 255), track=22)); add('hand', plate('手ブレーキ', 260, 64, (240, 238, 230, 255), (180, 24, 20, 255), 42, r=5, wear=.2)); add('kaiso', led('回送', 330, 108, (255, 190, 70), 92)); add('kaisoc', led('回送', 330, 108, (255, 255, 255), 92)); add('joko', plate('乗降口', 180, 56, (30, 34, 38, 255), W_, 36, r=4, wear=.15))
    add('ashi', plate('足元注意', 300, 84, (244, 200, 30, 255), K_, 58, K_)); add('wind', plate('強風注意', 300, 84, (244, 200, 30, 255), K_, 58, K_)); add('tachi', plate('関係者以外立入禁止', 470, 84, (240, 240, 236, 255), (196, 26, 22, 255), 46, (196, 26, 22, 255))); add('volt', plate('高電圧危険', 330, 100, (244, 200, 30, 255), (180, 20, 16, 255), 58, K_)); add('tenken', plate('点検口', 220, 72, (210, 212, 210, 255), K_, 50)); add('soshin', plate('送信所', 330, 100, (236, 236, 230, 255), (24, 40, 70, 255), 72, track=10)); add('teiin', plate('定員四十名', 300, 76, (200, 202, 200, 255), K_, 48, r=4, wear=.2)); add('elev', B('エレベーター', 560, 100, (238, 242, 246, 255), (30, 36, 46, 255), 70, wt='500Medium')); add('hijo', B('非常口', 330, 100, (20, 130, 70, 255), W_, 74, wt='700Bold'))
    add('oshi', plate('押上', 260, 96, (24, 60, 128, 255), W_, 70, W_, track=14)); add('suizo', B('水族館', 560, 130, (14, 70, 120, 255), (225, 246, 255, 255), 96, wt='500Medium', track=26)); add('plane', B('プラネタリウム', 640, 130, (44, 30, 96, 255), (238, 232, 255, 255), 80, wt='500Medium')); add('tenbo', B('展望台入口', 760, 130, (236, 240, 244, 255), (24, 34, 56, 255), 100, wt='500Medium', track=20)); add('closed', plate('本日の営業は終了しました', 560, 90, (244, 244, 240, 255), (40, 44, 52, 255), 42, (150, 154, 160, 255), wt='500Medium', wear=.2)); add('ticket', ticket(300, 420)); add('fishp', poster(260, 370, 0)); add('starp', poster(260, 370, 1))
    [add(f'pin{i}', pinball(150, 250, i)) for i in range(6)]
    # dirt and small things
    n1, n2 = noise(256, 512, (60, 3), 1), noise(256, 512, (30, 8), 2); y, x = np.mgrid[:512, :256]; add('drip', rgba((.05, .045, .04), ss(.45, .9, n1 * .7 + n2 * .35) * ss(1., .1, y / 512) * ss(0, .1, y / 512) * ss(0, .15, x / 256) * ss(1, .85, x / 256) * .75)); add('rustd', rgba((.23, .10, .045), ss(.5, .95, n1 * .75 + n2 * .3)[:, ::-1] * ss(1., .05, y / 512) * ss(0, .15, x / 256) * ss(1, .85, x / 256) * .8))
    y, x = np.mgrid[:256, :256]; q = np.hypot(x - 128, y - 128) / 128; n = noise(256, 256, 12, 5); add('stain', rgba((.03, .03, .03), ss(1., .35, q + n * .6) * .6)); add('mesh', mesh_(256, 256, 0)); c = Image.new('RGBA', (32, 32), W_); add('white', c); add('black', Image.new('RGBA', (32, 32), K_)); add('hazard', (lambda h, w: Image.fromarray(np.where((((np.mgrid[:h, :w][1] + np.mgrid[:h, :w][0]) // 24) % 2)[..., None] > 0, np.array([232, 186, 24, 255]), np.array([22, 22, 22, 255])).astype(np.uint8)))(48, 384)); g = np.mgrid[:128, :128] / 64. - 1; add('soft', rgba((1, 1, 1), ss(1., 0., np.hypot(*g)) ** 2))
    f = Image.new('RGBA', (300, 300), (0, 0, 0, 0)); d = ImageDraw.Draw(f); d.polygon([(150, 12), (290, 266), (10, 266)], fill=(244, 200, 30, 255), outline=(20, 20, 20, 255), width=12); d.polygon([(165, 70), (120, 170), (150, 170), (132, 240), (186, 144), (154, 144), (180, 70)], fill=(20, 20, 20, 255)); add('bolt', f.resize((150, 150), Image.LANCZOS))
    A.pack(6); im = A.im; a = np.asarray(im).copy(); m = a[..., 3] == 0; i = N.distance_transform_edt(m, return_distances=False, return_indices=True); a[..., :3] = a[..., :3][i[0], i[1]]; im = Image.fromarray(a); im.save(f'{OUT}/tk_cards.webp', quality=90, method=6, exact=True); im.resize((1024, 1024), Image.LANCZOS).save(f'{MOB}/tk_cards.webp', quality=86, method=6, exact=True); json.dump(A.r, open(f'{OUT}/tk_cards.json', 'w'), separators=(',', ':')); im.convert('RGB').save(os.environ.get('SHEET', '/dev/null'), 'JPEG') if os.environ.get('SHEET') else None
if __name__ == '__main__': w = sys.argv[1:] or ['sets', 'cards']; 'sets' in w and sets(); 'cards' in w and cards()
