# What is written in the works: old boards from when people worked here, stencils, eight labels, tickets, and the signs of a street that nobody lives in. Font: Overpass (OFL).
# run: FONT=folder with o600.ttf ... /opt/bl/v/bin/python tools/blender/fo_atlas.py   -> assets/textures/fo_atlas.webp, fo_atlas.json (and the phone copy)
import os, json, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); OUT = H + '/../../assets/textures'; FD = os.environ['FONT']; rng = np.random.default_rng(6)
F = lambda w, s: ImageFont.truetype(f'{FD}/o{w}.ttf', s); W, K, Y, R, G, BL = (232, 230, 220), (22, 22, 22), (232, 168, 24), (176, 34, 24), (30, 92, 58), (28, 60, 110); Q = []; NO = (0, 0, 0, 0)
def new(w, h, c=NO, r=10, line=None, lw=6):
    im = Image.new('RGBA', (w, h), NO); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, w - 1, h - 1], r, fill=c)
    if line: d.rounded_rectangle([8, 8, w - 9, h - 9], max(2, r - 4), outline=line, width=lw)
    return im, d
def tx(d, x, y, s, w, z, c, a='mm', tr=0, fit=0):
    while fit and F(w, z).getlength(s) + tr * len(s) > fit: z -= 2
    f = F(w, z)
    if not tr: return d.text((x, y), s, font=f, fill=c, anchor=a)
    L = sum(f.getlength(q) + tr for q in s) - tr; x -= L / 2 if a[0] == 'm' else 0
    for q in s: d.text((x, y), q, font=f, fill=c, anchor='l' + a[1]); x += f.getlength(q) + tr
nz = lambda w, h, a, b: np.asarray(Image.fromarray((rng.random((max(2, h // b), max(2, w // a))) * 255).astype(np.uint8)).resize((w, h), 3)).astype(float) / 255
def worn(im, k, rust=0., col=(58, 52, 46)):  # soot and years
    a = np.asarray(im).astype(float); h, w = a.shape[:2]; n, m, f = nz(w, h, 60, 60), nz(w, h, 9, h), nz(w, h, 4, 4); y = np.linspace(0, 1, h)[:, None]; g = np.clip((m - .45) * 2.2, 0, 1) * (.2 + .8 * y); s = np.clip(k * (.55 * g + .45 * n), 0, 1)[..., None]; a[..., :3] = a[..., :3] * (1 - s) + np.array(col) * s
    r = np.clip((n * .7 + f * .4 - (1 - rust)) * 7, 0, 1)[..., None]; a[..., :3] = a[..., :3] * (1 - r) + np.array([84, 42, 22]) * (.7 + .5 * f[..., None]) * r; return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
def chip(im, k=.18): a = np.asarray(im).copy(); h, w = a.shape[:2]; a[..., 3] = (a[..., 3] * np.clip((nz(w, h, 5, 5) * .6 + nz(w, h, 40, 40) * .4 - k) * 6, 0, 1)).astype(np.uint8); return Image.fromarray(a, 'RGBA')
add = lambda n, im: Q.append((n, im))
im, d = new(1500, 150); tx(d, 750, 82, 'REGIONAL MANUFACTURING', 900, 150, W, tr=4, fit=1480); add('regional', chip(im, .22))
im, d = new(760, 420, G, 14, W); tx(d, 380, 100, 'SAFETY FIRST', 900, 96, W); d.line([(60, 160), (700, 160)], fill=W, width=5); tx(d, 380, 232, 'EVERYBODY WHO COMES IN', 700, 48, W); tx(d, 380, 302, 'GOES HOME AGAIN', 800, 64, Y); tx(d, 380, 372, 'LOCAL 1289', 600, 34, W); add('safety', worn(im, .75, .28))
im, d = new(560, 420, W, 12, K); tx(d, 280, 70, 'THIS PLANT HAS WORKED', 700, 40, K); d.rectangle([70, 112, 490, 262], fill=K); tx(d, 280, 194, '0000', 800, 150, (240, 90, 50), tr=16); tx(d, 280, 306, 'DAYS WITHOUT', 700, 44, K); tx(d, 280, 358, 'AN INJURY', 700, 44, K); add('days', worn(im, .8, .24))
im, d = new(520, 360, W, 10); d.rectangle([0, 0, 519, 104], fill=R); tx(d, 260, 56, 'DANGER', 900, 88, W, tr=6); [tx(d, 260, 168 + 72 * i, t, 800, 60, K) for i, t in enumerate(['HOT METAL', 'OVERHEAD'])]; tx(d, 260, 320, 'LOOK UP', 700, 40, K); add('hot', worn(im, .7, .26))
im, d = new(520, 360, Y, 10, K); tx(d, 260, 84, 'CAUTION', 900, 88, K, tr=4); tx(d, 260, 176, 'THESE MACHINES', 700, 48, K); tx(d, 260, 236, 'START BY', 700, 48, K); tx(d, 260, 296, 'THEMSELVES', 700, 48, K); add('selves', worn(im, .7, .24))
im, d = new(560, 300, W, 10, R); tx(d, 280, 70, 'NO ENTRY', 900, 80, R); tx(d, 280, 150, 'ALL VISITORS REPORT', 700, 42, K); tx(d, 280, 200, 'TO THE GATE HOUSE', 700, 42, K); tx(d, 280, 254, 'CARROW COUNTY', 600, 30, K); add('gate', worn(im, .75, .3))
for i in '1234': im, d = new(250, 330); tx(d, 125, 180, i, 900, 360, W); add('n' + i, chip(im, .26))
im, d = new(560, 170); tx(d, 280, 92, 'BAY 2', 900, 168, W, tr=6); add('bay2', chip(im, .26))
for n, s, c in (('press', 'PRESS 1', W), ('tun', 'TUNDISH', W), ('quench', 'QUENCH TANK', Y), ('pit', 'PIT DOOR  KEEP CLEAR', Y), ('ladle', '40 TON', W), ('returns', 'RETURNS', W), ('stairs', 'STAIRS', W)): im, d = new(max(300, len(s) * 58), 100); tx(d, im.size[0] / 2, 55, s, 900, 84, c, tr=4, fit=im.size[0] - 16); add(n, chip(im, .24))
LAB = ['REGIONAL MANUFACTURING', 'CARROW NORTH', 'CARROW SOUTH', 'FERROW VALLEY, WATER', 'HARBOR HOSPITALS', 'STREET LIGHTING', 'ALDER REACH', 'NORTHERN LINE, HEATING']
for i, s in enumerate(LAB): im, d = new(620, 74, (238, 236, 226), 6, K, 3); tx(d, 310, 40, s, 700, 42, K, fit=580); add('lab%d' % i, worn(im, .22))
for i, (u, f) in enumerate((('4117', 'HESITATES'), ('2290', 'STOPPED TO LET A CHILD GO BY'), ('0836', 'SAYS GOOD MORNING'), ('5051', 'LOOKS UP'))):
    im, d = new(330, 190, (222, 196, 140), 8); d.ellipse([12, 78, 42, 108], fill=(120, 96, 60)); tx(d, 190, 36, 'RETURNED', 800, 38, R); tx(d, 60, 86, 'UNIT ' + u, 700, 34, K, 'lm'); tx(d, 60, 128, 'FAULT', 700, 24, K, 'lm'); tx(d, 60, 160, f, 700, 28, K, 'lm', fit=256); add('tag%d' % i, worn(im, .3))
im, d = new(480, 64, Y, 0); [d.polygon([(x, 64), (x + 40, 64), (x + 104, 0), (x + 64, 0)], fill=K) for x in range(-80, 480, 80)]; add('haz', worn(im, .55, .12))
im, d = new(860, 150, (40, 66, 58), 8); tx(d, 430, 80, 'CORNER STORE', 900, 112, (242, 226, 190), tr=6, fit=820); add('store', im)
im, d = new(700, 150, (168, 38, 30), 40, (250, 240, 220)); tx(d, 350, 80, 'DINER', 900, 118, (250, 240, 220), tr=26); add('diner', im)
im, d = new(860, 130, (226, 232, 236), 8); tx(d, 430, 70, 'COIN LAUNDRY', 800, 92, BL, tr=6); add('laundry', im)
im, d = new(220, 330, (236, 238, 234), 14, BL); d.ellipse([60, 34, 160, 134], fill=BL); tx(d, 110, 88, '14', 900, 66, W); tx(d, 110, 190, 'BUS', 900, 60, BL); tx(d, 110, 250, 'STOP', 900, 60, BL); tx(d, 110, 300, 'EVERY 0 MIN', 600, 24, K); add('bus', im)
im, d = new(420, 100, G, 10, W, 4); tx(d, 210, 54, 'MAPLE ST', 700, 66, W); add('maple', im)
im, d = new(330, 210, W, 6); tx(d, 165, 44, 'EXERCISE', 700, 40, K); tx(d, 165, 126, '406', 900, 116, K); tx(d, 165, 190, 'RUN 31', 600, 28, R); add('ex', im)
im, d = new(200, 130, W, 8, R); tx(d, 100, 44, 'OPEN', 900, 52, R); tx(d, 100, 94, '24 HOURS', 700, 30, K); add('open', im)
im, d = new(240, 90, (24, 26, 28), 6); tx(d, 120, 48, '1289', 700, 60, W); add('num', im)
SC = dict(n1=.55, n2=.55, n3=.55, n4=.55, safety=.8, days=.8, hot=.75, selves=.75, gate=.8); Q = [(n, im.resize((int(im.size[0] * SC[n]), int(im.size[1] * SC[n])), 3) if n in SC else im) for n, im in Q]
S = 2048; V = 2048; T = Image.new("RGBA", (S, V), NO); top = np.full(S, 6); P = {}
for n, im in sorted(Q, key=lambda q: (-q[1].size[1], -q[1].size[0])):
    w, h = im.size; y, x = min((top[x:x + w + 8].max(), x) for x in range(6, S - w - 8, 4)); y = int(y); assert y + h < V - 4, n; top[x:x + w + 8] = y + h + 8; T.paste(im, (x, y)); P[n] = [round(v, 5) for v in (x / S, 1 - (y + h) / V, (x + w) / S, 1 - y / V)]
a = np.asarray(T).astype(float); b = np.asarray(Image.fromarray((np.concatenate([a[..., :3] * a[..., 3:] / 255, a[..., 3:]], 2)).astype(np.uint8), 'RGBA').filter(ImageFilter.GaussianBlur(6))).astype(float); k = a[..., 3:] / 255; a[..., :3] = a[..., :3] * k + (1 - k) * b[..., :3] / np.maximum(b[..., 3:] / 255, .02); T = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
T.save(OUT + '/fo_atlas.webp', quality=88, method=6, exact=True); T.resize((S // 2, V // 2), 1).save(OUT + '/../mobile/textures/fo_atlas.webp', quality=82, method=6, exact=True); json.dump(P, open(OUT + '/fo_atlas.json', 'w'), separators=(',', ':')); print(top.max(), os.path.getsize(OUT + '/fo_atlas.webp')); T.convert('RGB').save(os.environ.get('SEE', '/tmp/fo.png'))
