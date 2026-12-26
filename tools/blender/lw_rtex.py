# The one sheet of cards for the wall, the ridge and the white rooms (lw_rcards.webp + .json). /opt/bl/v/bin/python tools/blender/lw_rtex.py
import numpy as np, json, os; from PIL import Image, ImageDraw, ImageFilter
T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures/'); S = 1024; r = np.random.default_rng(12); sheet = Image.new('RGBA', (S, S), (120, 120, 120, 0)); R = {}
def noise(w, h, c, o=4):
    a = np.zeros((h, w))
    for k in range(o): n = max(2, int(c * 2 ** k)); m = max(2, int(n * h / w)); a += np.asarray(Image.fromarray(r.random((m, n)).astype('f4')).resize((w, h), 3)) * .5 ** k
    a -= a.min(); return a / a.max()
def put(n, x, y, rgb, a): h, w = a.shape; im = np.zeros((h, w, 4), 'u1'); im[..., :3] = np.clip(rgb, 0, 255); im[..., 3] = np.clip(a, 0, 1) * 255; sheet.paste(Image.fromarray(im), (x, y)); R[n] = [(x + 1) / S, 1 - (y + h - 1) / S, (x + w - 1) / S, 1 - (y + 1) / S]
sm = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); one = lambda c, w, h: np.ones((h, w, 1)) * np.array(c)
# names by hand, white house paint, a brush two fingers wide; the last letters lean
L = dict(A=[[(0, 0), (.45, 1), (.9, 0)], [(.2, .38), (.72, .38)]], B=[[(0, 0), (0, 1), (.5, .95), (.55, .62), (0, .52), (.65, .45), (.6, .05), (0, 0)]], D=[[(0, 0), (0, 1), (.55, .85), (.7, .45), (.5, .08), (0, 0)]], E=[[(.6, 1), (0, 1), (0, 0), (.62, 0)], [(0, .52), (.5, .52)]], H=[[(0, 0), (0, 1)], [(.7, 0), (.7, 1)], [(0, .5), (.7, .5)]], I=[[(.1, 0), (.1, 1)]], L=[[(0, 1), (0, 0), (.6, 0)]], N=[[(0, 0), (0, 1), (.68, 0), (.68, 1)]], O=[[(.35, 1), (.02, .7), (.05, .2), (.4, 0), (.7, .25), (.7, .75), (.35, 1)]], R=[[(0, 0), (0, 1), (.55, .92), (.55, .58), (0, .5), (.65, 0)]], S=[[(.6, .88), (.3, 1), (.02, .78), (.3, .52), (.6, .3), (.32, 0), (0, .12)]], T=[[(0, 1), (.75, 1)], [(.37, 1), (.37, 0)]], U=[[(0, 1), (.02, .2), (.35, 0), (.65, .2), (.68, 1)]], V=[[(0, 1), (.4, 0), (.8, 1)]]); L[' '] = []
W, H, k = 1024, 100, 3; im = Image.new('L', (W * k, H * k), 0); d = ImageDraw.Draw(im); x = 14.
for i, c in enumerate('HARRIS  DUNNE  LITTLE ABEL  VOSS'):
    h = 50 * r.uniform(.9, 1.1); y0 = 72 + 4 * np.sin(i * .37) + r.uniform(-2, 2); lean = r.uniform(-.06, .12)
    for st in L[c]:
        P = np.array(st, float); t = np.linspace(0, len(P) - 1, 14 * (len(P) - 1) + 1); Q = np.stack([np.interp(t, range(len(P)), P[:, j]) for j in (0, 1)], 1); Q += np.stack([np.sin(t * 2.1 + i) * .012, np.cos(t * 1.7 + i) * .012], 1); w0 = r.uniform(5.2, 6.6)
        for j, (u, v) in enumerate(Q): e = w0 * (1 - .30 * j / len(Q)); px, py = (x + (u + lean * v) * 38) * k, (y0 - v * h) * k; d.ellipse([px - e / 2 * k, py - e / 2 * k, px + e / 2 * k, py + e / 2 * k], fill=255)
    if c in 'AESU' and r.random() < .5: px = x + 18; d.line([(px * k, (y0 - 4) * k), (px * k, (y0 + r.uniform(8, 20)) * k)], fill=230, width=5)
    x += 14 if c == 'I' else 16 if c == ' ' else 36.5
a = np.asarray(im.resize((W, H), 1)) / 255.; print('names end at', x); put('names', 0, 0, one((236, 236, 228), W, H) * (.86 + .14 * noise(W, H, 60)[..., None]), a * (.80 + .2 * noise(W, H, 90)))
im = Image.new('L', (480, 480), 0); d = ImageDraw.Draw(im); q = lambda p: [(240 + 200 * u, 240 - 200 * v) for u, v in p]; d.line(q([(.42 * np.cos(t) + .02 * np.sin(5 * t), .38 * np.sin(t)) for t in np.linspace(.2, 6.6, 40)]), fill=255, width=20, joint='curve')
for i, t in enumerate(np.arange(9) * .698 + .1): l = r.uniform(.78, .98); d.line(q([(.56 * np.cos(t), .54 * np.sin(t)), (l * np.cos(t + .06), l * np.sin(t + .06))]), fill=255, width=18)
put('sun', 0, 104, one((236, 236, 228), 160, 160), np.asarray(im.filter(ImageFilter.GaussianBlur(2)).resize((160, 160), 1)) / 255.)
v, u = np.mgrid[0:1:384j, 0:1:96j]
for i in range(3): s = noise(96, 384, 9) * .5 + np.repeat(noise(96, 8, 20)[:1], 384, 0) * .5; put(f'rust{i}', 170 + 100 * i, 104, one((104, 52, 26), 96, 384) * (.6 + .6 * noise(96, 384, 12)[..., None]), sm(.30, .75, s) * (1 - v) ** 1.2 * np.sin(np.pi * u) ** .8 * .85)
for i in range(3): s = noise(96, 384, 9) * .4 + np.repeat(noise(96, 8, 14)[:1], 384, 0) * .6; put(f'drip{i}', 470 + 100 * i, 104, one((22, 25, 26), 96, 384), sm(.35, .75, s) * (1 - v) ** .8 * np.sin(np.pi * u) ** .7 * .7)
v, u = np.mgrid[-1:1:256j, -1:1:256j]; q = np.hypot(u, v)
for i, (n, c, g) in enumerate((('scorch', (14, 13, 13), 5), ('grit', (112, 114, 112), 40), ('salt', (176, 180, 180), 8))): s = noise(256, 256, g); put(n, i * 262, 500, one(c, 256, 256) * (.7 + .5 * noise(256, 256, 60)[..., None]), sm(.95, .25, q + .5 * (s - .5)) * (sm(.45, .75, s) if i else .85) * (.9, .75, .5)[i])
s = noise(230, 256, 3); put('scrape', 790, 500, one((150, 152, 150), 230, 256), (np.repeat(noise(230, 6, 60)[:1], 256, 0) > .62) * sm(.45, .7, s) * .55)
sheet.save(T + 'lw_rcards.webp', quality=92, exact=True); json.dump({k: [round(x, 5) for x in v] for k, v in R.items()}, open(T + 'lw_rcards.json', 'w')); bg = Image.new('RGBA', (S, S), (70, 74, 78, 255)); bg.alpha_composite(sheet); bg.convert('RGB').save('/tmp/claude-0/s/231039325608/scratchpad/rock12/p/cards.jpg')
